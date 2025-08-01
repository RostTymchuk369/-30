from django.urls import path
from . import views

urlpatterns = [
    path('', views.PostListView.as_view(), name='post_list'),
    path('<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),
    path('search/', views.PostSearchView.as_view(), name='post_search'),
    path('create/', views.NewsCreateView.as_view(), name='news_create'),
    path('<int:pk>/edit/', views.PostUpdateView.as_view(), name='post_edit'),
    path('<int:pk>/delete/', views.PostDeleteView.as_view(), name='post_delete'),
    path('articles/create/', views.ArticleCreateView.as_view(), name='article_create'),
    path('articles/<int:pk>/edit/', views.PostUpdateView.as_view(), name='article_edit'),
    path('articles/<int:pk>/delete/', views.PostDeleteView.as_view(), name='article_delete'),
    path('subscriptions/', views.subscriptions_view, name='subscriptions'),
    path('subscribe/<int:pk>/', views.subscribe_to_category, name='subscribe'),
    path('unsubscribe/<int:pk>/', views.unsubscribe_from_category, name='unsubscribe'),
    path('become_author/', views.become_author, name='become_author'),
]
