# Admin helpers

**sitecats** bundles helpers for Django Admin contrib. They make it easier to work with admin pages
of models inherited from `ModelWithCategory`.

```python
# Somewhere in admin.py
from django.contrib import admin
from sitecats.admin import CategoryCounter, CategoryListFilter, CategoryTabularInline

# `Article` model has sitecats.models.ModelWithCategory class mixed in.
from .models import Article


@admin.register(Article)
class ArticleAdmin(CategoryCounter, admin.ModelAdmin):  # Note that `CategoryCounter` goes before `ModelAdmin`.

    list_display = ('title', 'category_counter')
    list_filter = (CategoryListFilter,)
    inlines = (CategoryTabularInline,)
```

You can use all the helpers at once, as shown above, or only those you need.

## Number of categories

`CategoryCounter` allows showing a number of categories associated with an object.
Add `category_counter` to `list_display`. Objects can be sorted by this column.

## Filter by category

`CategoryListFilter` filters objects by category. Only categories having associated objects
of the current model are available.

## Edit categories

`CategoryStackedInline` and `CategoryTabularInline` allow editing object categories right on the object page.
They differ in appearance only.

## Moving from django-sitecats-helpers

These helpers were previously available as a separate `django-sitecats-helpers` package. To switch to the bundled ones:

1. Replace `sitecats_helpers.admin` with `sitecats.admin` in your imports.
2. Remove `sitecats_helpers` from `INSTALLED_APPS`.
3. Uninstall `django-sitecats-helpers`.
