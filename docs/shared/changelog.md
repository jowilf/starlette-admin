---
title: Changelog
description: Release notes and version history for starlette-admin, detailing new features, bug fixes, and deprecations.
---

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## \[1.0.5\] - 2026-12-15

### Security

- Sign file-serving URLs with expiring signatures by [@jowilf](https://github.com/jowilf)
  in [#974](https://github.com/jowilf/starlette-admin/pull/974).
  `LocalStorage` now generates signed `?expires=<ts>&sig=<hmac>` URLs
  (5 minutes by default; set `expires` to change the lifetime, or
  `public=True` for permanent unsigned URLs), and the GridFS and
  sqlalchemy-file file routes use the same scheme. Serve handlers verify the
  signature before any backend lookup and return `403` for missing, invalid,
  or expired values, instead of serving the file to anyone who knows its
  predictable path. Previously bookmarked or externally shared unsigned file
  URLs will stop working.

- Enforce inline row permissions and ownership by [@jowilf](https://github.com/jowilf)
  in [#975](https://github.com/jowilf/starlette-admin/pull/975).
  Every inline formset row is now checked against the child view's
  permissions (`is_accessible`, plus `can_create`/`can_edit`/`can_delete` as
  appropriate) and verified to belong to the parent being edited, before the
  parent changes and again at save time; a rejected row returns `403` without
  leaving a partly saved parent or formset behind. Edited rows also have
  their foreign key reset to the current parent. Applies to all backends,
  with a single ownership query per row on SQLAlchemy, MongoEngine, Beanie,
  and Tortoise.

## \[1.0.4\] - 2026-11-22

### Added

- Fall back to the model's custom `__str__` in `__admin_repr__` and Select2 results
  by [@MortezaKarimi77](https://github.com/MortezaKarimi77)
  in [#921](https://github.com/jowilf/starlette-admin/pull/921)

- Type field lists by each backend's field references by [@Bear-03](https://github.com/Bear-03)
  in [#904](https://github.com/jowilf/starlette-admin/pull/904)

- Support field names in `BaseModelView.fields` annotation by [@jowilf](https://github.com/jowilf)
  in [#890](https://github.com/jowilf/starlette-admin/pull/890)

- Add `target` option to `link_row_action` to open links in a new tab by [@jowilf](https://github.com/jowilf)
  in [#879](https://github.com/jowilf/starlette-admin/pull/879)

### Changed

- Refine Select2 option states by [@MortezaKarimi77](https://github.com/MortezaKarimi77)
  in [#910](https://github.com/jowilf/starlette-admin/pull/910)

- Use a full-width `container-fluid` layout for the page header and body
  by [@MortezaKarimi77](https://github.com/MortezaKarimi77)
  in [#899](https://github.com/jowilf/starlette-admin/pull/899)

### Fixed

- Keep the nav-link icon visible at the `md` breakpoint by [@MortezaKarimi77](https://github.com/MortezaKarimi77)
  in [#908](https://github.com/jowilf/starlette-admin/pull/908)

- Render `EnumField(multiple=True)` as a list in list and detail views
  by [@MortezaKarimi77](https://github.com/MortezaKarimi77)
  in [#901](https://github.com/jowilf/starlette-admin/pull/901)

- Render sub-view icons inside the sidebar `DropDown` menu by [@MortezaKarimi77](https://github.com/MortezaKarimi77)
  in [#897](https://github.com/jowilf/starlette-admin/pull/897)

- Include `IPAddressField` in the SQLAlchemy default full-text search query
  by [@MortezaKarimi77](https://github.com/MortezaKarimi77)
  in [#893](https://github.com/jowilf/starlette-admin/pull/893)

- Style the Select2 dropdown and search field with Tabler theme variables to fix dark mode
  by [@jowilf](https://github.com/jowilf)
  in [#889](https://github.com/jowilf/starlette-admin/pull/889)

## \[1.0.3\] - 2026-10-24

### Added

- Add starlette-admin-infinite-scroll to "Community plugins" section  by [@Alwinator](https://github.com/Alwinator)
  in [#847](https://github.com/jowilf/starlette-admin/pull/847)

### Fixed

- Fix sorting for hybrid properties by [@wilddom](https://github.com/wilddom)
  in [#861](https://github.com/jowilf/starlette-admin/pull/861)

## \[1.0.2\] - 2026-10-03

### Added

- Add dedicated page for community plugins and themes by [@jowilf](https://github.com/jowilf)
  in [#856](https://github.com/jowilf/starlette-admin/pull/856)

### Fixed

- Fix ImportError with SQLAlchemy 2.1 by using `RelationshipProperty.uselist` instead of private `ScalarObjectAttributeImpl`
  by [@moshfrid](https://github.com/moshfrid) in [#844](https://github.com/jowilf/starlette-admin/pull/844)

## \[1.0.1\] - 2026-08-24

### Added

- Add localized documentation (French, Spanish, German, Russian, Hindi, Simplified Chinese) by [@jowilf](https://github.com/jowilf)
  in [#824](https://github.com/jowilf/starlette-admin/pull/824)

- Include `.agents` directory in wheel and sdist build targets by [@jowilf](https://github.com/jowilf)
  in [#821](https://github.com/jowilf/starlette-admin/pull/821)

### Fixed

- Fix flash messages not displayed on `CustomView` widget pages by [@jowilf](https://github.com/jowilf)
  in [#823](https://github.com/jowilf/starlette-admin/pull/823)

## \[1.0.0\] - 2026-08-16

This release refactors starlette-admin's internals and adds a large set of new features. The high-level
API is mostly unchanged; the one big rewrite is the list page rendering, which replaces DataTables with a server-rendered table.

See the [Migration Guide](migration.md#from-017x-to-100) for what's new, every breaking change,
and step-by-step upgrade instructions from 0.17.x.


## \[0.17.1\] - 2026-07-19

### Fixed

- Validate that the `next` redirect target is same-origin to prevent open redirect attacks
  by [@KezoSec](https://github.com/KezoSec)
  in [#795](https://github.com/jowilf/starlette-admin/pull/795)

## \[0.17.0\] - 2026-07-11

### Added

- Add optional JSON Schema validation to `JSONField` by [@ricardogsilva](https://github.com/ricardogsilva)
  in [#740](https://github.com/jowilf/starlette-admin/pull/740)
- Add Simplified Chinese (zh) translation by [@SHYXIN](https://github.com/SHYXIN)
  in [#763](https://github.com/jowilf/starlette-admin/pull/763)

### Changed

- Replace text input with a select dropdown for `EnumField` filters by [@shana0440](https://github.com/shana0440)
  in [#746](https://github.com/jowilf/starlette-admin/pull/746)
- Standardize error status code usage and remove `HTTP_422_UNPROCESSABLE_ENTITY` references
  by [@danielGetafe](https://github.com/danielGetafe)
  in [#730](https://github.com/jowilf/starlette-admin/pull/730)

### Fixed

- Quote JSON field names when selecting to account for possible numeric parts in the name
  by [@ricardogsilva](https://github.com/ricardogsilva)
  in [#741](https://github.com/jowilf/starlette-admin/pull/741)

## \[0.16.1\] - 2026-06-06

###  Security Fix

- Server-side validation for sortable and searchable fields [Full Changelog](https://github.com/jowilf/starlette-admin/compare/0.16.0...0.16.1)

## \[0.16.0\] - 2025-12-13

### Added

- Add Beanie exception handler function by [@wanderer056](https://github.com/wanderer056)
  in [#680](https://github.com/jowilf/starlette-admin/pull/680)
- Add support for Beanie hooks by [@alexdlukens](https://github.com/alexdlukens)
  in [#671](https://github.com/jowilf/starlette-admin/pull/671)
- Show and edit datetime values in the user’s local timezone by [@limouren](https://github.com/limouren)
  in [#682](https://github.com/jowilf/starlette-admin/pull/682)
- Persist application state in URL query parameters by [@jowilf](https://github.com/jowilf)
  in [#700](https://github.com/jowilf/starlette-admin/pull/700)
- Set versions for custom JavaScript files by [@jowilf](https://github.com/jowilf)
  in [#702](https://github.com/jowilf/starlette-admin/pull/702)

### Fixed

- Fix Beanie serialization error when `id` is excluded in list views by [@wanderer056](https://github.com/wanderer056)
  in [#678](https://github.com/jowilf/starlette-admin/pull/678)
- Fix Beanie field resolution when overridden in `ModelView` by [@wanderer056](https://github.com/wanderer056)
  in [#676](https://github.com/jowilf/starlette-admin/pull/676)
- Fix Beanie validation order to persist `before_edit` hook changes by [@abishek0057](https://github.com/abishek0057)
  in [#697](https://github.com/jowilf/starlette-admin/pull/697)
- Fix issue where page number could be `NaN` in URL query parameters by [@jowilf](https://github.com/jowilf)
  in [#701](https://github.com/jowilf/starlette-admin/pull/701)
- Fix page number not updating correctly in URL query parameters by [@jowilf](https://github.com/jowilf)
  in [#703](https://github.com/jowilf/starlette-admin/pull/703)
- Fix numerical filter where `0` was sent to the backend as an empty string
  by [@MajorXaker](https://github.com/MajorXaker)
  in [#708](https://github.com/jowilf/starlette-admin/pull/708)
- Fix `CustomView.is_active` when using a custom root path by [@Alwinator](https://github.com/Alwinator)
  in [#715](https://github.com/jowilf/starlette-admin/pull/715)

## \[0.15.1\] - 2025-05-26

### Fixed

- Reenable autoescaping in template rendering by [@jowilf](https://github.com/jowilf)
  in [#662](https://github.com/jowilf/starlette-admin/pull/662)

## \[0.15.0\] - 2025-05-21

### Breaking Changes

#### Updated Method Signatures in `ModelView` Class

The following methods in the `ModelView` class now require an additional `request` parameter:

1. **`get_list_query`**
    - **Old Signature:** `def get_list_query(self) -> Select`
    - **New Signature:** `def get_list_query(self, request: Request) -> Select`

2. **`get_count_query`**
    - **Old Signature:** `def get_count_query(self) -> Select`
    - **New Signature:** `def get_count_query(self, request: Request) -> Select`

#### Impact on Custom Implementations

If you have extended or overridden the `get_list_query` or `get_count_query` methods in your custom views, you **must
update** their definitions to include the `request` parameter.

#### Example Update

=== "Before"

    ```python
    def get_list_query(self) -> Select:
        return super().get_list_query().where(Post.published == true())
    ```

=== "After"

    ```python
    def get_list_query(self, request: Request) -> Select:
        return super().get_list_query(request).where(Post.published == true())
    ```

### Added

* Implement Beanie ODM Support by [@alexdlukens](https://github.com/alexdlukens)
  in [#656](https://github.com/jowilf/starlette-admin/pull/656)
* Add zh_Hant (Traditional Chinese) translation by [@limouren](https://github.com/limouren)
  in [#646](https://github.com/jowilf/starlette-admin/pull/646)
* Add `get_details_query` to SQLAlchemy ModelView. by [@nimaxin](https://github.com/nimaxin)
  in [#643](https://github.com/jowilf/starlette-admin/pull/643)
* feat(sqla): add support for joined table polymorphic inheritance by [@noamsto](https://github.com/noamsto)
  in [#633](https://github.com/jowilf/starlette-admin/pull/633)
* Improve JsonField form template by [@jowilf](https://github.com/jowilf)
  in [#639](https://github.com/jowilf/starlette-admin/pull/639)
* bump httpx test dependency by [@pbsds](https://github.com/pbsds)
  in [#630](https://github.com/jowilf/starlette-admin/pull/630)
* Allow overriding the default templates by [@jowilf](https://github.com/jowilf)
  in [#636](https://github.com/jowilf/starlette-admin/pull/636)
* upgrade tabler to 1.1.0 by [@jowilf](https://github.com/jowilf)
  in [#637](https://github.com/jowilf/starlette-admin/pull/637)
* Add support for sqlalchemy `collection_class` property by [@jowilf](https://github.com/jowilf)
  in [#625](https://github.com/jowilf/starlette-admin/pull/625)
* feat(base): add redirect_slashes option to mount_to method by [@noamsto](https://github.com/noamsto)
  in [#618](https://github.com/jowilf/starlette-admin/pull/618)
* escape row and bulk actions form value in template by [@jowilf](https://github.com/jowilf)
  in [#615](https://github.com/jowilf/starlette-admin/pull/615)
* upgrade tabler to beta21 by [@jowilf](https://github.com/jowilf)
  in [#599](https://github.com/jowilf/starlette-admin/pull/599)
* Upgrade Odmantic support to v1.0+ by [@jowilf](https://github.com/jowilf)
  in [#594](https://github.com/jowilf/starlette-admin/pull/594)
* Add Portuguese translation by [@abnerjacobsen](https://github.com/abnerjacobsen)
  in [#480](https://github.com/jowilf/starlette-admin/pull/480)

### Fixed

* Fix dictionary size change exception when using SQLAlchemy `association_proxy` by [@jowilf](https://github.com/jowilf)
  in [#624](https://github.com/jowilf/starlette-admin/pull/624)
* Update enum rendering to ensure 'selected' state is applied for data value of 0
  by [@tomopy03](https://github.com/tomopy03) in [#621](https://github.com/jowilf/starlette-admin/pull/621)
* escape json value in relation template by [@jowilf](https://github.com/jowilf)
  in [#598](https://github.com/jowilf/starlette-admin/pull/598)
* Fix Deprecation Warnings for TemplateResponse and Jinja2Templates by [@ptrstn](https://github.com/ptrstn)
  in [#575](https://github.com/jowilf/starlette-admin/pull/575)

## \[0.14.1\] - 2024-07-12

### Fixed

* Fix JSON serialization error for UUID primary keys when excluded from list by [@alg](https://github.com/alg)
  in [#553](https://github.com/jowilf/starlette-admin/pull/553)

## \[0.14.0\] - 2024-05-28

### Added

* Add German translation
  by [@disrupted](https://github.com/disrupted)
  in [#523](https://github.com/jowilf/starlette-admin/pull/523)
* Add Support for favicon customization
  by [@omarmoo5](https://github.com/omarmoo5)
  in [#520](https://github.com/jowilf/starlette-admin/pull/520)

## \[0.13.2\] - 2024-02-04

### Fixed

* Remove extra whitespaces from TextAreaField form template (0.13.0 regression) by [@jowilf](https://github.com/jowilf)
  in [#494](https://github.com/jowilf/starlette-admin/pull/494)

## \[0.13.1\] - 2024-01-21

### Fixed

* Fixed the StopIteration exception raised in Sqlalchemy ModelView when the primary key is not included in the field
  list by [@jowilf](https://github.com/jowilf) in [#482](https://github.com/jowilf/starlette-admin/pull/482)

## \[0.13.0\] - 2024-01-16

### Added

* Enhance AuthMiddleware, introduce `@login_not_required` decorator and `allow_routes`, deprecate `allow_paths`
  by [@jowilf](https://github.com/jowilf)
  in [#474](https://github.com/jowilf/starlette-admin/pull/474)
* Add a search bar on detail page to search by attributes or values
  by [@hasansezertasan](https://github.com/hasansezertasan)
  in [#461](https://github.com/jowilf/starlette-admin/pull/461)
* Refactor TinyMCEEditorField: support custom TinyMCE configuration
  by [@hasansezertasan](https://github.com/hasansezertasan)
  in [#380](https://github.com/jowilf/starlette-admin/pull/380)
* Add support for SQLAlchemy `column_property` by [@jowilf](https://github.com/jowilf)
  in [#408](https://github.com/jowilf/starlette-admin/pull/408)
* Add support for SQLAlchemy Models with Multiple Primary Keys by [@jowilf](https://github.com/jowilf)
  in [#402](https://github.com/jowilf/starlette-admin/pull/402)
* Adds `AdminConfig` to override `app_title` and `logo_url` in the templates
  by [@hasansezertasan](https://github.com/hasansezertasan)
  in [#374](https://github.com/jowilf/starlette-admin/pull/374)

### Fixed

* Support translation for login form placeholders by [@hasansezertasan](https://github.com/hasansezertasan)
  in [#425](https://github.com/jowilf/starlette-admin/pull/425)
* Fixes actions docstrings
  by [@mrharpo](https://github.com/mrharpo)
  in [#401](https://github.com/jowilf/starlette-admin/pull/401)

## \[0.12.2\] - 2023-11-13

* Fixed issue where "Empty" and "Not Empty" filters raised NotImplementedError on SQLAlchemy relationship attributes
  by [@whchi](https://github.com/whchi) in [#394](https://github.com/jowilf/starlette-admin/pull/394)

## \[0.12.1\] - 2023-11-07

* Fixed a regression caused by [#361](https://github.com/jowilf/starlette-admin/pull/361) where SQLAlchemy models with
  Mixin Classes raises AttributeError by [@hasansezertasan](https://github.com/hasansezertasan)
  in [#385](https://github.com/jowilf/starlette-admin/pull/385)

## \[0.12.0\] - 2023-11-07

### Added

* Add Before and After Hooks for Create, Edit, and Delete Operations by [@jowilf](https://github.com/jowilf)
  in [#327](https://github.com/jowilf/starlette-admin/pull/327)
* Feature: Row actions by [@jowilf](https://github.com/jowilf) & [@mrharpo](https://github.com/mrharpo)
  in [#348](https://github.com/jowilf/starlette-admin/pull/348)
  and [#302](https://github.com/jowilf/starlette-admin/pull/302)
* Add Support for Custom Sortable Field Mapping in SQLAlchemy ModelView by [@jowilf](https://github.com/jowilf)
  in [#328](https://github.com/jowilf/starlette-admin/pull/328)

???+ usage

    ```python hl_lines="12"
    class Post(Base):
        __tablename__ = "post"

        id: Mapped[int] = mapped_column(primary_key=True)
        title: Mapped[str] = mapped_column()
        user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
        user: Mapped[User] = relationship(back_populates="posts")


    class PostView(ModelView):
        sortable_field = ["id", "title", "user"]
        sortable_field_mapping = {
            "user": User.age,  # Sort by the age of the related user
        }
    ```

* Add support for Turkish language by [@hasansezertasan](https://github.com/hasansezertasan)
  in [#330](https://github.com/jowilf/starlette-admin/pull/330) & [#377](https://github.com/jowilf/starlette-admin/pull/377).
* Allow the page title customization from the ModelView by [@mrharpo](https://github.com/mrharpo)
  in [#311](https://github.com/jowilf/starlette-admin/pull/311)
* Add support for custom DataTables options by [@mrharpo](https://github.com/mrharpo)
  in [#308](https://github.com/jowilf/starlette-admin/pull/308)
* Add support for datatables [state saving](https://datatables.net/examples/basic_init/state_save.html)

???+ usage

    ```python
    class MyModelView(ModelView):
        save_state = True
    ```

### Fixed

* Fix [#347](https://github.com/jowilf/starlette-admin/issues/347): Detect SQLAlchemy primary key with custom column
  name by [@jowilf](https://github.com/jowilf)
  in [#361](https://github.com/jowilf/starlette-admin/pull/361)

* Fixed a bug with field access authorization where restricted users could not modify a partial list of fields in an
  entity by [@jowilf](https://github.com/jowilf) in [#360](https://github.com/jowilf/starlette-admin/pull/360)

### Internals

* Explicitly export all public functions and classes by [@jowilf](https://github.com/jowilf)
  in [#362](https://github.com/jowilf/starlette-admin/pull/362)

## \[0.11.2\] - 2023-08-31

### Fixed

* Bug Fix: Current Enum Value Not Pre-Selected on Edit by [@jowilf](https://github.com/jowilf)
  in [#273](https://github.com/jowilf/starlette-admin/pull/273)

## \[0.11.1\] - 2023-07-29

### Fixed

* Bug Fix: Ensure Excluded fields from a RequestAction are not treated by [@jowilf](https://github.com/jowilf)
  in [#251](https://github.com/jowilf/starlette-admin/pull/251)

## \[0.11.0\] - 2023-07-26

### Added

* Improve the Authentication Provider to support custom flow such as oauth2/OIDC by [@jowilf](https://github.com/jowilf)
  in [#221](https://github.com/jowilf/starlette-admin/pull/221).

### Internals

* Drop python 3.7 support by [@jowilf](https://github.com/jowilf)
  in [#248](https://github.com/jowilf/starlette-admin/pull/248)

## \[0.10.1\] - 2023-07-22

### Fixed

* Fix [#224](https://github.com/jowilf/starlette-admin/issues/224) by [@jowilf](https://github.com/jowilf)
  in [#227](https://github.com/jowilf/starlette-admin/pull/227)
* Fix [#239](https://github.com/jowilf/starlette-admin/issues/239): Order Select2 data by primary key during fetching by
  [@jowilf](https://github.com/jowilf) in [#241](https://github.com/jowilf/starlette-admin/issues/241)

## \[0.10.0\] - 2023-06-26

### Added

* Added support for Russian language in the web interface by [@nessshon](https://github.com/nessshon)
  in [#201](https://github.com/jowilf/starlette-admin/pull/201)
* i18n: Update message catalogs by [@jowilf](https://github.com/jowilf)
  in [#202](https://github.com/jowilf/starlette-admin/pull/202)
* Support custom response for batch actions by [@jowilf](https://github.com/jowilf)
  in [#212](https://github.com/jowilf/starlette-admin/pull/212)

### Fixed

* Fixed [#206](https://github.com/jowilf/starlette-admin/issues/206): Setting `add_to_menu=False` in CustomView still
  results in the view being displayed in the menu

## \[0.9.0\] - 2023-05-25

### Added

* Enhance fields conversion logic to support custom converters
  by [@jowilf](https://github.com/jowilf) in [#191](https://github.com/jowilf/starlette-admin/pull/191)
* Add deployment section to documentation by [@jowilf](https://github.com/jowilf)
  in [#195](https://github.com/jowilf/starlette-admin/pull/195)

### Fixed

* Blank Edit Form Displayed for IntegerField with Value 0 by [@jowilf](https://github.com/jowilf)
  in [#194](https://github.com/jowilf/starlette-admin/pull/194)

## \[0.8.2\] - 2023-05-12

### Added

* Add `allow_paths` parameter to AuthProvider to allow unauthenticated access to specific paths
  by [@jowilf](https://github.com/jowilf)
  in [#187](https://github.com/jowilf/starlette-admin/pull/187)
* Allow Unauthenticated Access to `js.cookie.min.js` by [@mixartemev](https://github.com/mixartemev)
  in [#183](https://github.com/jowilf/starlette-admin/pull/183)

## \[0.8.1\] - 2023-04-30

### Added

* Update fontawesome to 6.4.0 & add missings webfonts by [@jowilf](https://github.com/jowilf)
  in [#176](https://github.com/jowilf/starlette-admin/pull/176)
* Allow class level configuration for ModelView identity, name & label by [@jowilf](https://github.com/jowilf)
  in [#178](https://github.com/jowilf/starlette-admin/pull/178)

## \[0.8.0\] - 2023-04-09

### Added

* Add extension to autovalidate SQLAlchemy data with pydantic by [@jowilf](https://github.com/jowilf)
  in [#144](https://github.com/jowilf/starlette-admin/pull/144)
* Make `_extract_fields()` method in BaseModelView public and renamed
  to [get_fields_list()](../api/views/#starlette_admin.views.BaseModelView.get_fields_list) by [@jowilf](https://github.com/jowilf)
  in [#148](https://github.com/jowilf/starlette-admin/pull/148)
* Add support for custom object representations in the admin interface with `__admin_repr__`
  and `__admin_select2_repr__`  by [@jowilf](https://github.com/jowilf)
  in [#152](https://github.com/jowilf/starlette-admin/pull/152). The documentation can be
  found [here](../user-guide/configurations/modelview/#object-representation)

### Internals

* Enhance code quality with additional ruff rules by [@jowilf](https://github.com/jowilf)
  in [#159](https://github.com/jowilf/starlette-admin/pull/159)

## \[0.7.0\] - 2023-03-24

### Added

* Allow custom form for batch actions by [@giaptx](https://github.com/giaptx) and [@jowilf](https://github.com/jowilf)
  in [#61](https://github.com/jowilf/starlette-admin/pull/61)
* Add [TinyMCEEditorField](../api/fields/#starlette_admin.fields.TinyMCEEditorField) by [@sinisaos](https://github.com/sinisaos)
  and [@jowilf](https://github.com/jowilf)
  in [#131](https://github.com/jowilf/starlette-admin/pull/131)

### Internals

* Add SQLAlchemy model with Pydantic validation example [@jowilf](https://github.com/jowilf)
  in [#125](https://github.com/jowilf/starlette-admin/pull/125)
* Refactor and format HTML files for better readability by [@jowilf](https://github.com/jowilf)
  in [#136](https://github.com/jowilf/starlette-admin/pull/136)

## \[0.6.0\] - 2023-03-12

### Added

* Setup i18n and Add French translations by [@jowilf](https://github.com/jowilf)
  in [#74](https://github.com/jowilf/starlette-admin/pull/74)
*

Add [TimeZoneField](../api/fields/#starlette_admin.fields.TimeZoneField), [CountryField](../api/fields/#starlette_admin.fields.CountryField), [CurrencyField](../api/fields/#starlette_admin.fields.CurrencyField) & [ArrowField](../api/fields/#starlette_admin.fields.ArrowField)

* Add support for [sqlalchemy_utils](https://github.com/kvesteri/sqlalchemy-utils) data types
* Add SQLAlchemy 2 support by  [@jowilf](https://github.com/jowilf)
  in [#113](https://github.com/jowilf/starlette-admin/pull/113)
* Add support for initial order (sort) to apply to the table by [@jowilf](https://github.com/jowilf)
  in [#115](https://github.com/jowilf/starlette-admin/pull/115)

!!! usage

    ```python
    class User:
        id: int
        last_name: str
        first_name: str


    class UserView(ModelView):
        fields_default_sort = ["last_name", ("first_name", True)]


    admin.add_view(UserView(User))
    ```

### Fixed

* Fix [#69](https://github.com/jowilf/starlette-admin/issues/69) : Return `HTTP_422_UNPROCESSABLE_ENTITY` when form data
  is not valid

### Deprecated

* `EnumField.from_enum("status", Status)` is deprecated. Use `EnumField("status", enum=Status)` instead.
* `EnumField.from_choices("language", [('cpp', 'C++'), ('py', 'Python')])` is deprecated.
  Use `EnumField("name", choices=[('cpp', 'C++'), ('py', 'Python')])` instead.

## \[0.5.5\] - 2023-03-06

### Fixed

* Fix [#116](https://github.com/jowilf/starlette-admin/issues/116) : Internal Server Error when login credentials are
  wrong by [@jowilf](https://github.com/jowilf) in [#117](https://github.com/jowilf/starlette-admin/pull/117)

## \[0.5.4\] - 2023-03-03

### Fixed

* Fix [#99](https://github.com/jowilf/starlette-admin/issues/99) : Show error message when an error occur on `delete`
  action (detail view).

### Added

* Display meaningfully error message when SQLAlchemyError occur during action execution
  by [@jowilf](https://github.com/jowilf) and [@dolamroth](https://github.com/dolamroth)
  in [#105](https://github.com/jowilf/starlette-admin/pull/105)

## \[0.5.3\] - 2023-02-25

### Fixed

* Fix Bug with SQLAlchemy column converters by [@jowilf](https://github.com/jowilf)
  in [#103](https://github.com/jowilf/starlette-admin/pull/103)

## \[0.5.2\] - 2022-12-29

### Fixed

* Fix Bug with `search_format` params for [DateField](../api/fields/#starlette_admin.fields.DateField)
  and [TimeField](../api/fields/#starlette_admin.fields.TimeField)
  by [@jowilf](https://github.com/jowilf) & [@ihuro](https://github.com/ihuro)
  in [#68](https://github.com/jowilf/starlette-admin/pull/68) & [#71](https://github.com/jowilf/starlette-admin/pull/71)

## \[0.5.1\] - 2022-12-27

### Fixed

* Fix Bug with `sqlalchemy.dialects.postgresql.base.UUID` column by [@jowilf](https://github.com/jowilf)
  in [#65](https://github.com/jowilf/starlette-admin/pull/65)

## \[0.5.0\] - 2022-12-17

### Added

* Introduce [`AdminUser`](../api/auth/#starlette_admin.auth.BaseAuthProvider.get_admin_user) and add navbar to show the
  current [`AdminUser`](../api/auth/#starlette_admin.auth.BaseAuthProvider.get_admin_user) information (`username` and `photo`)
  by [@jowilf](https://github.com/jowilf) in [#49](https://github.com/jowilf/starlette-admin/pull/49)

### Internals

* Add auth example by [@jowilf](https://github.com/jowilf) in [#51](https://github.com/jowilf/starlette-admin/pull/51)

## \[0.4.0\] - 2022-12-07

---

### Added

* Custom batch actions by [@jowilf](https://github.com/jowilf)
  in [#44](https://github.com/jowilf/starlette-admin/pull/44)
* Add `get_list_query`, `get_count_query` and `get_search_query` methods to SQLAlchemy backend that can be inherited for
  customization by [@jowilf](https://github.com/jowilf) in [#47](https://github.com/jowilf/starlette-admin/pull/47)

### Internals

* Update datatables to `1.13.1`
* Update Search builder UI to fit tabler design

## \[0.3.2\] - 2022-12-02

---

### Fixed

* Fix Datatables warning when primary key is not included in `fields` by [@jowilf](https://github.com/jowilf)
  in [#23](https://github.com/jowilf/starlette-admin/issues/23)

### Docs

* Add spanish translation for `docs/index.md` by [@rafnixg](https://github.com/rafnixg)
  in [#35](https://github.com/jowilf/starlette-admin/pull/35)

### Internals

* Use Ruff for linting by [@jowilf](https://github.com/jowilf)
  in [#29](https://github.com/jowilf/starlette-admin/pull/29)
* Migrate to Hatch by [@jowilf](https://github.com/jowilf) in [#30](https://github.com/jowilf/starlette-admin/pull/30)
* Setup pre-commit by [@jowilf](https://github.com/jowilf) in [#33](https://github.com/jowilf/starlette-admin/pull/33)
* Add support for Python 3.11 in test suite by [@jowilf](https://github.com/jowilf)
  in [#34](https://github.com/jowilf/starlette-admin/pull/34)

## \[0.3.1\] - 2022-11-22

---

### Fixed

* Fix Regression on SQLModel backend: Duplicate instances when creating or updating a model with relationships
  in [#23](https://github.com/jowilf/starlette-admin/issues/23)

## \[0.3.0\] - 2022-11-21

---

### Breaking Changes

* Changes in `ModelView` definition

=== "Now"

    ```python
    class Post:
        id: int
        title: str


    admin.add_view(ModelView(Post, icon="fa fa-blog", label="Blog Posts"))
    ```

=== "Before"

    ```python
    class Post:
        id: int
        title: str


    class PostView(ModelView, model=Post):
        icon = "fa fa-blog"
        label = "Blog Posts"


    admin.add_view(PostView)
    ```

* Changes in `CustomView` definition

=== "Now"

    ```python
    admin.add_view(
        CustomView(label="Home", icon="fa fa-home", path="/home", template_path="home.html")
    )
    ```

=== "Before"

    ```python
    class HomeView(CustomView):
        label = "Home"
        icon = "fa fa-home"
        path = "/home"
        template_path = "home.html"


    admin.add_view(HomeView)
    ```

* Changes in `Link` definition

=== "Now"

    ```python
    admin.add_view(Link(label="Back to Home", icon="fa fa-home", url="/", target="_blank"))
    ```

=== "Before"

    ```python
    class BackToHome(Link):
        label = "Back to Home"
        icon = "fa fa-home"
        url = "/"
        target = "_blank"
    ```

These changes are inspired from *Flask-admin* and are introduced to help reduce code size and keep it simple.

### Added

* Add `CollectionField`
* Add `ListField`
* Add support for [Odmantic](https://art049.github.io/odmantic/)
* Add support for datatables [responsive extensions](https://datatables.net/extensions/responsive/)

!!! usage

    ```python
    class MyModelView(ModelView):
        responsive_table = True
    ```

### Changed

* Move `SQLModel` to it own contrib package
* MongoEngine `EmbeddedDocumentField` is now converted into `CollectionField`

### Removed

* Remove PDF from default `export_types`

## \[0.2.2\] - 2022-09-20

---

### Fixed

* Null support for EnumField in [#17](https://github.com/jowilf/starlette-admin/pull/17)

## \[0.2.1\] - 2022-09-19

---

### Fixed

* Fix SearchBuilder not working with dates (SQLAlchemy) in [#15](https://github.com/jowilf/starlette-admin/pull/15)

## \[0.2.0\] - 2022-09-14

---

### Changed

* Date & Time input now use Flatpickr in [#10](https://github.com/jowilf/starlette-admin/pull/10)

## \[0.1.1\] - 2022-09-09

---

### Added

- Add `ColorField` in [#7](https://github.com/jowilf/starlette-admin/pull/7)
- AsyncEngine support for SQLAlchemy in [#8](https://github.com/jowilf/starlette-admin/pull/8)
