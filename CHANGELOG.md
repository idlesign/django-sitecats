# django-sitecats changelog

### v1.4.0 [2027-01-01]
* ++ Add admin helpers (merged from django-sitecats-helpers): CategoryCounter, CategoryListFilter, CategoryStackedInline, CategoryTabularInline.

### v1.3.0 [2026-11-19]
* !! Custom tie models (SITECATS_MODEL_TIE) get the new unique constraint without deduplication: remove duplicate ties before migrating.
* !! Single remove form per category list: category_id comes from the clicked button; custom JS must take it from data-catid.
* ++ CategoryList now accepts custom template; get_category_lists() accepts list_cls to spawn lists of a custom type.
* ++ Client side JS is now dependency-free.
* ++ Ties are unique per (category, content_type, object_id); add_to_category() no longer creates duplicates.
* ** Add composite (content_type, object_id) index on Tie; created concurrently on PostgreSQL.
* ** Fix double save in CategoryBase.save(): sort_order is set with a single update query.
* ** Generate toolbox API documentation with apidescribed; Django is configured via a mkdocs hook at docs build time.
* ** Reduce DB hits: get_from_category_qs() now uses a subquery instead of two queries; get_linked_objects() streams rows with iterator().

### v1.2.3 [2026-11-14]
* ** Fixed model/migrations drift (explicit on_delete for foreign keys; id field pinned to AutoField).

### v1.2.2 [2021-12-18]
* ** Django 4.0 compatibility improved.

### v1.2.1 [2021-01-25]
* ** Fix search in Django admin.

### v1.2.0 [2020-05-29]
* !! Dropped support for Django<2.0.
* !! Dropped support for Python 2 and 3.5.

### v1.1.0 [2019-12-07]
* !! Dropped QA for Django 1.7.
* !! Dropped QA for Python 2.
* ++ Add Django 3.0 compatibility. Effectively deprecates Py2 support.

### v1.0.0
* !! Dropped QA for Python 3.4.
* ** No functional changes. Celebrating 1.0.0.

### v0.7.0
* ++ Django 2.0 basic compatibility.
* ** Dropped support for Python<3.4 and Django<1.7.

### v0.6.3
* ** Django 1.11 compatibility improvements.

### v0.6.2
* ** Package distribution fix.
* ** Django 1.9 deprecation warning silenced.

### v0.6.1
* ** Django 1.9 compatibility improvements.

### v0.6.0
* ++ Added TieBase.get_linked_objects().
* ** IMPORTANT: Added migrations. Use `migrate sitecats --fake` to make DB up-to-date.

### v0.5.0
* ++ Added Spanish loco.
* ** Improved Django 1.8 compatibility.

### v0.4.0
* ++ Implemented categories cloud rendering JS.
* ++ Implemented editor enhancements JS.

### v0.3.1
* ** Fixed TypeError exception when get_category_lists() is used.

### v0.3.0
* ++ Implemented `toolbox.get_category_lists()`.
* ** DB hits number decreased.
* ** Fixed number of ties calculation for items.
* ** Slight API changes.

### v0.2.0
* ++ Implemented `category_separator` param support for category editor.
* ++ Implemented locked category restrictions for Django Admin.
* ++ Implemented category choices for editors.
* ++ Implemented `sitecats_url` template tag.
* ++ get_category_aliases_under() added into toolbox.
* ++ CategoryRequestHandler error messages now can be customized.
* ** Fixed category ordering.
* ** Fixed rendering category with no subcategories in editor.
* ** Fixed Cache._get_cache_entry() fail to get categories from root.

### v0.1.0
* ++ Basic functionality.
