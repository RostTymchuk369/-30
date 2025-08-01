import django_filters
from django import forms
from .models import Post, Author


class PostFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(
        field_name='title',
        lookup_expr='icontains',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по названию'})
    )
    
    author = django_filters.ModelChoiceFilter(
        field_name='author',
        queryset=Author.objects.all(),
        empty_label='Все авторы',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    dateCreation = django_filters.DateFilter(
        field_name='dateCreation',
        lookup_expr='gt',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    class Meta:
        model = Post
        fields = ['title', 'author', 'dateCreation']
