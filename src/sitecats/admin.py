from django.contrib import admin
from django.contrib.contenttypes.admin import GenericStackedInline, GenericTabularInline
from django.contrib.contenttypes.forms import BaseGenericInlineFormSet
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db.models import Count, Model, QuerySet
from django.http import HttpRequest
from django.utils.translation import gettext_lazy as _

from .utils import get_category_model, get_tie_model


try:
    from admirarchy.toolbox import HierarchicalModelAdmin
    MODEL_ADMIN = HierarchicalModelAdmin

except ImportError:
    MODEL_ADMIN = admin.ModelAdmin


@admin.register(get_category_model())
class CategoryAdmin(MODEL_ADMIN):

    list_display = ('title', 'alias', 'is_locked', 'status', 'is_locked')
    search_fields = ('title', 'alias', 'note', 'slug')
    list_filter = ('time_created', 'status', 'is_locked')
    ordering = ('sort_order', 'title')
    date_hierarchy = 'time_created'
    hierarchy = True

    def has_delete_permission(self, request, obj=None):

        if obj is not None and obj.is_locked:
            return False

        return super().has_delete_permission(request, obj=obj)

    def get_form(self, request, obj=None, **kwargs):

        if obj is not None:
            if obj.is_locked:
                self.readonly_fields = ('is_locked', 'alias')

            else:
                self.readonly_fields = ()

        return super().get_form(request, obj=obj, **kwargs)


@admin.register(get_tie_model())
class TieAdmin(admin.ModelAdmin):

    list_display = ('category', 'content_type', 'object_id', 'status')
    list_select_related = ('category', 'content_type')
    search_fields = ('object_id',)
    list_filter = ('time_created', 'status', 'content_type')
    ordering = ('-time_created',)
    date_hierarchy = 'time_created'


class CategoryCounter:
    """Mixin for model admin classes. Allows showing (and sorting by)
    a number of categories associated with an object.

    Put it before `ModelAdmin` in the list of base classes
    and add `category_counter` to `list_display`.

    """
    def get_queryset(self, request: HttpRequest) -> QuerySet:
        """Overridden to add a number of categories to every object.

        :param request:

        """
        return super().get_queryset(request).annotate(
            category_counter=Count('categories__category', distinct=True),
        )

    @admin.display(description=_('# of categories'), ordering='category_counter')
    def category_counter(self, obj: Model) -> int:
        """Returns a number of categories associated with the object.

        :param obj:

        """
        return obj.category_counter


class CategoryListFilter(admin.SimpleListFilter):
    """Filters objects by category. Only categories having
    associated objects available in the model admin are shown.

    Add it to `list_filter` of a model admin class.

    """
    title = _('category')
    parameter_name = 'category'

    def lookups(self, request: HttpRequest, model_admin: admin.ModelAdmin) -> list[tuple[int, str]]:
        """Returns categories to choose from.

        :param request:
        :param model_admin:

        """
        return list(
            get_tie_model().objects.filter(
                content_type=ContentType.objects.get_for_model(model_admin.model),
                object_id__in=model_admin.get_queryset(request).values('pk'),
            ).order_by('category__title').values_list('category_id', 'category__title').distinct()
        )

    def queryset(self, request: HttpRequest, queryset: QuerySet) -> QuerySet:
        """Returns objects associated with the chosen category.

        :param request:
        :param queryset:

        """
        value = self.value()

        if value is None:
            return queryset

        try:
            return queryset.filter(categories__category__id=value).distinct()

        except (ValueError, ValidationError):
            # The value comes from URL and may be an invalid category ID.
            return queryset


class CategoryInlineFormSet(BaseGenericInlineFormSet):
    """Formset for category inlines. Doesn't allow choosing the same category twice."""

    def clean(self) -> None:
        """Overridden to check for duplicate categories."""
        super().clean()

        seen = set()

        for form in self.forms:
            cleaned = form.cleaned_data
            category = cleaned.get('category')

            if category is None or cleaned.get('DELETE'):
                continue

            if category.pk in seen:
                form.add_error('category', _('This category is already selected.'))

            seen.add(category.pk)


class CategoryInlineBase:
    """Base class for inlines to edit object categories."""

    model = get_tie_model()
    formset = CategoryInlineFormSet
    verbose_name = _('category')
    verbose_name_plural = _('categories')
    ordering = ('category__title',)


class CategoryStackedInline(CategoryInlineBase, GenericStackedInline):
    """Stacked inline to edit object categories.

    Add it to `inlines` of a model admin class.

    """


class CategoryTabularInline(CategoryInlineBase, GenericTabularInline):
    """Tabular inline to edit object categories.

    Add it to `inlines` of a model admin class.

    """
