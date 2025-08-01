from django.contrib import admin
from .models import Author, Category, Post, Comment, PostCategory, Subscription


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('user', 'rating')
    list_filter = ('rating',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    filter_horizontal = ('subscribers',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'categoryType', 'dateCreation', 'rating')
    list_filter = ('categoryType', 'dateCreation', 'author')
    search_fields = ('title', 'text')
    filter_horizontal = ('postCategory',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('commentUser', 'commentPost', 'dateCreation', 'rating')
    list_filter = ('dateCreation', 'rating')
    search_fields = ('text',)


admin.site.register(PostCategory)
admin.site.register(Subscription)
