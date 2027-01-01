import pytest
from django.contrib import admin as django_admin

from sitecats.models import Category
from tests.testapp.models import Article, Comment


class TestAdmin:

    def test_changelists(self, admin_client, user, create_article, create_category):
        cat = create_category()

        article = create_article()
        article.add_to_category(cat, user)

        admin_client.configure(app='sitecats', model='category')
        assert admin_client.call_listing().ok

        admin_client.configure(app='sitecats', model='tie')
        assert admin_client.call_listing().ok

    def test_category_admin_locks(self, user_create, create_category, request_get):
        cat_locked = create_category(is_locked=True)
        cat_normal = create_category()

        model_admin = django_admin.site._registry[Category]
        request = request_get('/', user=user_create(superuser=True))

        assert not model_admin.has_delete_permission(request, obj=cat_locked)
        assert model_admin.has_delete_permission(request, obj=cat_normal)

        model_admin.get_form(request, obj=cat_locked)
        assert model_admin.readonly_fields == ('is_locked', 'alias')

        model_admin.get_form(request, obj=cat_normal)
        assert model_admin.readonly_fields == ()


class TestCategoryCounter:

    def test_counter(self, user, request_get, create_article, create_category):
        cat1 = create_category()
        cat2 = create_category()

        tied_twice = create_article()
        tied_twice.add_to_category(cat1, user)
        tied_twice.add_to_category(cat2, user)

        untied = create_article()

        tied_once = create_article()
        tied_once.add_to_category(cat1, user)

        model_admin = django_admin.site._registry[Article]
        ordering = model_admin.category_counter.admin_order_field
        articles = model_admin.get_queryset(request_get('/')).order_by(ordering)

        assert [(article, model_admin.category_counter(article)) for article in articles] == [
            (untied, 0),
            (tied_once, 1),
            (tied_twice, 2),
        ]


class TestCategoryListFilter:

    @pytest.fixture
    def get_listing(self, admin_client):
        """Returns a changelist object for articles listing requested with the given params."""

        def get_listing_(**params):
            admin_client.configure(app='testapp', model=Article)
            response = admin_client.call_listing(data=params)
            assert response.ok
            return response.context_data['cl']

        return get_listing_

    def test_lookups(self, user, get_listing, create_article, create_comment, create_category):
        cat = create_category('articles only')
        cat_other = create_category('articles too')
        create_article().add_to_category(cat, user)
        create_article().add_to_category(cat, user)
        create_article().add_to_category(cat_other, user)
        create_comment().add_to_category(create_category('comments only'), user)

        category_filter = get_listing().filter_specs[0]

        assert sorted(category_filter.lookup_choices) == [
            (cat.id, 'articles only'),
            (cat_other.id, 'articles too'),
        ]

    def test_queryset(self, user, get_listing, create_article, create_category):
        cat = create_category()
        create_article().add_to_category(create_category(), user)

        article = create_article()
        article.add_to_category(cat, user)

        assert list(get_listing(category=cat.id).queryset) == [article]

    @pytest.mark.parametrize('params', [
        pytest.param({}, id='no value'),
        pytest.param({'category': ''}, id='empty'),
        pytest.param({'category': 'abc'}, id='not a number'),
    ])
    def test_queryset_not_filtered(self, params, user, get_listing, create_article, create_category):
        article_untied = create_article()
        article_tied = create_article()
        article_tied.add_to_category(create_category(), user)

        assert set(get_listing(**params).queryset) == {article_tied, article_untied}


class TestCategoryInlines:

    @pytest.mark.parametrize(('model', 'template'), [
        pytest.param(Article, 'admin/edit_inline/stacked.html', id='stacked'),
        pytest.param(Comment, 'admin/edit_inline/tabular.html', id='tabular'),
    ])
    def test_edit(self, model, template, admin_client, user, create_category):
        obj = model.objects.create(title='some')
        obj.add_to_category(create_category('b'), user)
        obj.add_to_category(create_category('a'), user)
        cat_new = create_category('c')

        admin_client.configure(app='testapp', model=model)
        response = admin_client.call_change(obj)

        assert response.ok

        inline = response.context_data['inline_admin_formsets'][0]
        assert inline.opts.template == template

        formset = inline.formset
        ties = [form.instance for form in formset.initial_forms]
        assert [tie.category.title for tie in ties] == ['a', 'b']

        prefix = formset.prefix
        data = {
            'title': obj.title,
            f'{prefix}-TOTAL_FORMS': 3,
            f'{prefix}-INITIAL_FORMS': 2,
            f'{prefix}-0-id': ties[0].id,
            f'{prefix}-0-category': ties[0].category_id,
            f'{prefix}-0-creator': user.id,
            f'{prefix}-0-DELETE': 'on',
            f'{prefix}-1-id': ties[1].id,
            f'{prefix}-1-category': ties[1].category_id,
            f'{prefix}-1-creator': user.id,
            f'{prefix}-2-category': cat_new.id,
            f'{prefix}-2-creator': user.id,
        }

        data_duplicate = {**data, f'{prefix}-2-category': ties[1].category_id}
        response = admin_client.call_change(obj, data=data_duplicate)
        errors = response.context_data['inline_admin_formsets'][0].formset.errors
        assert errors[-1] == {'category': ['This category is already selected.']}

        assert admin_client.call_change(obj, data=data).ok
        assert set(obj.categories.values_list('category__title', flat=True)) == {'b', 'c'}
