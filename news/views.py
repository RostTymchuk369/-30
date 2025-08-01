from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.core.paginator import Paginator
from django.core.cache import cache
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse_lazy
from django_filters.views import FilterView
from .models import Post, Category, Author, Subscription
from .forms import PostForm
from .filters import PostFilter
import logging

logger = logging.getLogger(__name__)


class PostListView(ListView):
    model = Post
    template_name = 'news/news_list.html'
    context_object_name = 'posts'
    paginate_by = 10
    ordering = ['-dateCreation']

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.select_related('author__user').prefetch_related('postCategory')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_not_author'] = not self.request.user.groups.filter(name='authors').exists()
        return context


class PostDetailView(DetailView):
    model = Post
    template_name = 'news/news_detail.html'
    context_object_name = 'post'

    def get_object(self, **kwargs):
        obj = cache.get(f'post-{self.kwargs["pk"]}', None)
        if not obj:
            obj = super().get_object(queryset=self.queryset)
            cache.set(f'post-{self.kwargs["pk"]}', obj, 60 * 5)
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = self.object.comment_set.all().select_related('commentUser')
        return context


class PostSearchView(FilterView):
    model = Post
    template_name = 'news/search.html'
    context_object_name = 'posts'
    paginate_by = 10
    filterset_class = PostFilter

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.select_related('author__user').prefetch_related('postCategory')


class NewsCreateView(PermissionRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'news/news_create.html'
    permission_required = 'news.add_post'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.categoryType = 'NW'
        post.author = self.request.user.author
        return super().form_valid(form)


class ArticleCreateView(PermissionRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'news/articles_create.html'
    permission_required = 'news.add_post'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.categoryType = 'AR'
        post.author = self.request.user.author
        return super().form_valid(form)


class PostUpdateView(PermissionRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'news/news_edit.html'
    permission_required = 'news.change_post'

    def get_queryset(self):
        return Post.objects.filter(author=self.request.user.author)


class PostDeleteView(PermissionRequiredMixin, DeleteView):
    model = Post
    template_name = 'news/news_delete.html'
    success_url = reverse_lazy('post_list')
    permission_required = 'news.delete_post'

    def get_queryset(self):
        return Post.objects.filter(author=self.request.user.author)


@login_required
def subscribe_to_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    subscription, created = Subscription.objects.get_or_create(user=request.user, category=category)
    
    if created:
        messages.success(request, f'Вы подписались на категорию "{category.name}"')
        logger.info(f'User {request.user.username} subscribed to category {category.name}')
    else:
        messages.info(request, f'Вы уже подписаны на категорию "{category.name}"')
    
    return redirect('post_list')


@login_required
def unsubscribe_from_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    subscription = Subscription.objects.filter(user=request.user, category=category)
    
    if subscription.exists():
        subscription.delete()
        messages.success(request, f'Вы отписались от категории "{category.name}"')
        logger.info(f'User {request.user.username} unsubscribed from category {category.name}')
    else:
        messages.warning(request, f'Вы не подписаны на категорию "{category.name}"')
    
    return redirect('post_list')


@login_required
def subscriptions_view(request):
    subscriptions = Subscription.objects.filter(user=request.user).select_related('category')
    categories = Category.objects.all()
    
    context = {
        'subscriptions': subscriptions,
        'categories': categories
    }
    return render(request, 'news/subscriptions.html', context)


def become_author(request):
    if not request.user.is_authenticated:
        messages.error(request, 'Для становления автором необходимо войти в систему')
        return redirect('account_login')
    
    try:
        author = Author.objects.get(user=request.user)
        messages.info(request, 'Вы уже являетесь автором')
    except Author.DoesNotExist:
        Author.objects.create(user=request.user)
        messages.success(request, 'Поздравляем! Теперь вы автор')
        logger.info(f'User {request.user.username} became an author')
    
    return redirect('post_list')
