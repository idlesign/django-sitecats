from django.contrib import admin

from sitecats.admin import CategoryCounter, CategoryListFilter, CategoryStackedInline, CategoryTabularInline

from .models import Article, Comment


@admin.register(Article)
class ArticleAdmin(CategoryCounter, admin.ModelAdmin):

    list_display = ('title', 'category_counter')
    list_filter = (CategoryListFilter,)
    inlines = (CategoryStackedInline,)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):

    inlines = (CategoryTabularInline,)
