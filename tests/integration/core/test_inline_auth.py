"""Integration tests for inline formset permission and ownership checks.

Child ``can_*`` and ``allow_delete`` settings apply to inline rows, and
submitted child PKs are limited to the parent under edit.

The policy lives on ``InlineModelView``
(``authorize_inline_operation``, ``get_parent_child_pks``,
``ensure_child_belongs_to_parent``) and is exercised here through the
TinyDB backend.
"""

from starlette.applications import Starlette
from starlette.testclient import TestClient
from starlette_admin import BaseAdmin, IntegerField, StringField

from tests.integration.core.tinydb_model_view import (
    TinydbBaseModel,
    TinydbInlineModelView,
    TinydbModelView,
)
from tests.utils import CsrfTestClient


class Author(TinydbBaseModel):
    name: str


class Book(TinydbBaseModel):
    author_id: int
    title: str = ""


class LockedBookInline(TinydbInlineModelView):
    model = Book
    fk_attr = "author_id"
    fields = [IntegerField("id"), StringField("title")]
    extra = 1

    def can_edit(self, request):
        return False

    def can_create(self, request):
        return False

    def can_delete(self, request):
        return False


class AuthorView(TinydbModelView):
    fields = [IntegerField("id"), StringField("name")]
    inlines = [LockedBookInline]


class NoDeleteBookInline(TinydbInlineModelView):
    model = Book
    fk_attr = "author_id"
    key = "nodelete-book"
    fields = [IntegerField("id"), StringField("title")]
    extra = 1
    allow_delete = False


class AuthorViewNoDelete(TinydbModelView):
    key = "author-nodelete"
    fields = [IntegerField("id"), StringField("name")]
    inlines = [NoDeleteBookInline]


class HiddenBookInline(TinydbInlineModelView):
    model = Book
    fk_attr = "author_id"
    key = "hidden-book"
    fields = [IntegerField("id"), StringField("title")]
    extra = 1

    def is_accessible(self, request):
        return False


class HiddenAuthorView(TinydbModelView):
    key = "hidden-author"
    fields = [IntegerField("id"), StringField("name")]
    inlines = [HiddenBookInline]


class OpenBookInline(TinydbInlineModelView):
    model = Book
    fk_attr = "author_id"
    key = "open-book"
    fields = [IntegerField("id"), StringField("title")]
    extra = 1


class OpenAuthorView(TinydbModelView):
    key = "open-author"
    fields = [IntegerField("id"), StringField("name")]
    inlines = [OpenBookInline]


def _locked_client() -> TestClient:
    AuthorView._db.truncate()
    LockedBookInline._db.truncate()
    AuthorView._db.insert(Author(name="Alice").to_tinydb_doc())
    AuthorView._db.insert(Author(name="Bob").to_tinydb_doc())
    LockedBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
    LockedBookInline._db.insert(Book(author_id=2, title="Book2").to_tinydb_doc())
    admin = BaseAdmin()
    app = Starlette()
    admin.add_view(AuthorView(Author))
    admin.mount_to(app)
    return CsrfTestClient(app)


def _open_client() -> TestClient:
    OpenAuthorView._db.truncate()
    OpenBookInline._db.truncate()
    OpenAuthorView._db.insert(Author(name="Alice").to_tinydb_doc())
    OpenAuthorView._db.insert(Author(name="Bob").to_tinydb_doc())
    OpenBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
    OpenBookInline._db.insert(Book(author_id=2, title="Book2").to_tinydb_doc())
    admin = BaseAdmin()
    app = Starlette()
    admin.add_view(OpenAuthorView(Author))
    admin.mount_to(app)
    return CsrfTestClient(app)


class TestInlineAuthBypass:
    def test_inline_edit_denied_when_can_edit_false(self):
        client = _locked_client()
        resp = client.post(
            "/admin/author/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.book.0.pk": "1",
                "inlines.book.0.title": "HACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert LockedBookInline._get(1).title == "Book1"

    def test_inline_create_denied_when_can_create_false(self):
        client = _locked_client()
        resp = client.post(
            "/admin/author/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.book.0.title": "New hacked",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert LockedBookInline._len() == 2

    def test_inline_denied_when_is_accessible_false(self):
        HiddenAuthorView._db.truncate()
        HiddenBookInline._db.truncate()
        HiddenAuthorView._db.insert(Author(name="Alice").to_tinydb_doc())
        HiddenBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
        admin = BaseAdmin()
        app = Starlette()
        admin.add_view(HiddenAuthorView(Author))
        admin.mount_to(app)
        client = CsrfTestClient(app)
        resp = client.post(
            "/admin/hidden-author/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.hidden-book.0.pk": "1",
                "inlines.hidden-book.0.title": "HACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert HiddenBookInline._get(1).title == "Book1"

    def test_inline_delete_denied_when_can_delete_false(self):
        client = _locked_client()
        resp = client.post(
            "/admin/author/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.book.0.pk": "1",
                "inlines.book.0.title": "Book1",
                "inlines.book.0.DELETE": "on",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert LockedBookInline._get(1) is not None

    def test_cross_parent_edit_denied(self):
        client = _locked_client()
        resp = client.post(
            "/admin/author/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.book.0.pk": "2",
                "inlines.book.0.title": "HIJACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert LockedBookInline._get(2).title == "Book2"

    def test_cross_parent_delete_denied(self):
        client = _locked_client()
        resp = client.post(
            "/admin/author/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.book.0.pk": "2",
                "inlines.book.0.title": "Book2",
                "inlines.book.0.DELETE": "on",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert LockedBookInline._get(2) is not None

    def test_parent_create_with_forged_pk_denied(self):
        client = _locked_client()
        resp = client.post(
            "/admin/author/create",
            data={
                "name": "Eve",
                "inlines.book.0.pk": "1",
                "inlines.book.0.title": "HACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert LockedBookInline._get(1).title == "Book1"

    def test_delete_denied_when_allow_delete_false(self):
        AuthorViewNoDelete._db.truncate()
        NoDeleteBookInline._db.truncate()
        AuthorViewNoDelete._db.insert(Author(name="Alice").to_tinydb_doc())
        NoDeleteBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
        admin = BaseAdmin()
        app = Starlette()
        admin.add_view(AuthorViewNoDelete(Author))
        admin.mount_to(app)
        client = CsrfTestClient(app)
        resp = client.post(
            "/admin/author-nodelete/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.nodelete-book.0.pk": "1",
                "inlines.nodelete-book.0.title": "Book1",
                "inlines.nodelete-book.0.DELETE": "on",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert NoDeleteBookInline._get(1) is not None


class TestInlineValidOpsStillWork:
    def test_open_cross_parent_edit_denied(self):
        OpenAuthorView._db.truncate()
        OpenBookInline._db.truncate()
        OpenAuthorView._db.insert(Author(name="Alice").to_tinydb_doc())
        OpenAuthorView._db.insert(Author(name="Bob").to_tinydb_doc())
        OpenBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
        OpenBookInline._db.insert(Book(author_id=2, title="Book2").to_tinydb_doc())
        admin = BaseAdmin()
        app = Starlette()
        admin.add_view(OpenAuthorView(Author))
        admin.mount_to(app)
        client = CsrfTestClient(app)
        resp = client.post(
            "/admin/open-author/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.open-book.0.pk": "2",
                "inlines.open-book.0.title": "HIJACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert OpenBookInline._get(2).title == "Book2"

    def test_open_cross_parent_delete_denied(self):
        OpenAuthorView._db.truncate()
        OpenBookInline._db.truncate()
        OpenAuthorView._db.insert(Author(name="Alice").to_tinydb_doc())
        OpenAuthorView._db.insert(Author(name="Bob").to_tinydb_doc())
        OpenBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
        OpenBookInline._db.insert(Book(author_id=2, title="Book2").to_tinydb_doc())
        admin = BaseAdmin()
        app = Starlette()
        admin.add_view(OpenAuthorView(Author))
        admin.mount_to(app)
        client = CsrfTestClient(app)
        resp = client.post(
            "/admin/open-author/edit?pk=1",
            data={
                "name": "Alice",
                "inlines.open-book.0.pk": "2",
                "inlines.open-book.0.title": "Book2",
                "inlines.open-book.0.DELETE": "on",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert OpenBookInline._get(2) is not None

    def test_same_parent_edit_create_delete_allowed(self):
        OpenAuthorView._db.truncate()
        OpenBookInline._db.truncate()
        OpenAuthorView._db.insert(Author(name="Alice").to_tinydb_doc())
        OpenBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
        admin = BaseAdmin()
        app = Starlette()
        admin.add_view(OpenAuthorView(Author))
        admin.mount_to(app)
        client = CsrfTestClient(app)

        # edit
        resp = client.post(
            "/admin/open-author/edit?pk=1",
            data={
                "name": "Alice2",
                "inlines.open-book.0.pk": "1",
                "inlines.open-book.0.title": "Book1 edited",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 303
        assert OpenBookInline._get(1).title == "Book1 edited"

        # create
        resp = client.post(
            "/admin/open-author/edit?pk=1",
            data={
                "name": "Alice2",
                "inlines.open-book.0.pk": "1",
                "inlines.open-book.0.title": "Book1 edited",
                "inlines.open-book.1.title": "Book2",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 303
        assert OpenBookInline._len() == 2

        # delete the newly created row (pk 2 belongs to parent 1)
        resp = client.post(
            "/admin/open-author/edit?pk=1",
            data={
                "name": "Alice2",
                "inlines.open-book.0.pk": "1",
                "inlines.open-book.0.title": "Book1 edited",
                "inlines.open-book.1.pk": "2",
                "inlines.open-book.1.title": "Book2",
                "inlines.open-book.1.DELETE": "on",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 303
        assert OpenBookInline._len() == 1


class FKExposedBookInline(TinydbInlineModelView):
    """Inline that includes the FK column in its fields."""

    model = Book
    fk_attr = "author_id"
    key = "fk-book"
    fields = [IntegerField("id"), IntegerField("author_id"), StringField("title")]
    extra = 0


class FKAuthorView(TinydbModelView):
    key = "fk-author"
    fields = [IntegerField("id"), StringField("name")]
    inlines = [FKExposedBookInline]


class TestInlineReparenting:
    def test_edit_cannot_reparent_via_fk_field(self):
        FKAuthorView._db.truncate()
        FKExposedBookInline._db.truncate()
        FKAuthorView._db.insert(Author(name="Author1").to_tinydb_doc())
        FKAuthorView._db.insert(Author(name="Author2").to_tinydb_doc())
        FKExposedBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
        admin = BaseAdmin()
        app = Starlette()
        admin.add_view(FKAuthorView(Author))
        admin.mount_to(app)
        client = CsrfTestClient(app)
        resp = client.post(
            "/admin/fk-author/edit?pk=1",
            data={
                "name": "Author1",
                "inlines.fk-book.0.pk": "1",
                "inlines.fk-book.0.author_id": "2",
                "inlines.fk-book.0.title": "Reparented",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 303
        assert FKExposedBookInline._get(1).author_id == 1
        assert FKExposedBookInline._get(1).title == "Reparented"


class TestInlinePreAuthorization:
    """Denied rows fail before the parent or any sibling row changes."""

    def test_parent_not_mutated_when_inline_forged(self):
        client = _locked_client()
        resp = client.post(
            "/admin/author/edit?pk=1",
            data={
                "name": "PWNED",
                "inlines.book.0.pk": "2",
                "inlines.book.0.title": "HIJACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert LockedBookInline._get(2).title == "Book2"
        assert AuthorView._db.get(doc_id=1)["name"] == "Alice"

    def test_no_orphan_parent_when_create_inline_forged(self):
        client = _locked_client()
        before = len(AuthorView._db)
        resp = client.post(
            "/admin/author/create",
            data={
                "name": "Eve",
                "inlines.book.0.pk": "1",
                "inlines.book.0.title": "HACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert len(AuthorView._db) == before
        assert LockedBookInline._get(1).title == "Book1"

    def test_no_partial_formset_save(self):
        OpenAuthorView._db.truncate()
        OpenBookInline._db.truncate()
        OpenAuthorView._db.insert(Author(name="Alice").to_tinydb_doc())
        OpenAuthorView._db.insert(Author(name="Bob").to_tinydb_doc())
        OpenBookInline._db.insert(Book(author_id=1, title="Book1").to_tinydb_doc())
        OpenBookInline._db.insert(Book(author_id=2, title="Book2").to_tinydb_doc())
        admin = BaseAdmin()
        app = Starlette()
        admin.add_view(OpenAuthorView(Author))
        admin.mount_to(app)
        client = CsrfTestClient(app)
        resp = client.post(
            "/admin/open-author/edit?pk=1",
            data={
                "name": "Alice",
                # mixed valid and invalid rows: nothing persists
                "inlines.open-book.0.pk": "1",
                "inlines.open-book.0.title": "Edited",
                "inlines.open-book.1.pk": "2",
                "inlines.open-book.1.title": "HIJACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert OpenBookInline._get(1).title == "Book1"
        assert OpenBookInline._get(2).title == "Book2"

    def test_create_denied_when_inline_can_create_false(self):
        AuthorView._db.truncate()
        LockedBookInline._db.truncate()
        AuthorView._db.insert(Author(name="Alice").to_tinydb_doc())
        admin = BaseAdmin()
        app = Starlette()
        admin.add_view(AuthorView(Author))
        admin.mount_to(app)
        client = CsrfTestClient(app)
        before = len(AuthorView._db)
        resp = client.post(
            "/admin/author/create",
            data={
                "name": "New Author",
                "inlines.book.0.title": "New Book",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert len(AuthorView._db) == before

    def test_open_create_route_pk_edit_denied(self):
        client = _open_client()
        before = len(OpenAuthorView._db)
        resp = client.post(
            "/admin/open-author/create",
            data={
                "name": "Eve",
                "inlines.open-book.0.pk": "1",
                "inlines.open-book.0.title": "HACKED",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert len(OpenAuthorView._db) == before
        assert OpenBookInline._get(1).title == "Book1"

    def test_open_create_route_pk_delete_denied(self):
        client = _open_client()
        before = len(OpenAuthorView._db)
        resp = client.post(
            "/admin/open-author/create",
            data={
                "name": "Eve",
                "inlines.open-book.0.pk": "1",
                "inlines.open-book.0.title": "Book1",
                "inlines.open-book.0.DELETE": "on",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 403
        assert len(OpenAuthorView._db) == before
        assert OpenBookInline._get(1) is not None

    def test_delete_row_without_pk_is_noop(self):
        client = _open_client()
        resp = client.post(
            "/admin/open-author/edit?pk=1",
            data={
                "name": "Alice2",
                "inlines.open-book.0.DELETE": "on",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 303
        assert OpenAuthorView._db.get(doc_id=1)["name"] == "Alice2"
        assert OpenBookInline._get(1) is not None

    def test_generic_ownership_http_exception_reraised(self):
        import asyncio
        from unittest.mock import AsyncMock, MagicMock

        from starlette.exceptions import HTTPException as StarletteHTTPException
        from starlette_admin.views import InlineModelView as CoreInline

        inline = object.__new__(CoreInline)
        inline.find_by_parent = AsyncMock(side_effect=StarletteHTTPException(404))
        try:
            asyncio.run(
                inline.ensure_child_belongs_to_parent(MagicMock(), "1", object())
            )
        except StarletteHTTPException as exc:
            assert exc.status_code == 404
        else:
            raise AssertionError("expected HTTPException(404) to be reraised")

    def test_authorize_async_permission_hooks(self):
        import asyncio
        from unittest.mock import MagicMock

        from starlette.exceptions import HTTPException as StarletteHTTPException
        from starlette_admin.views import InlineModelView as CoreInline

        async def _accessible(request):
            return True

        async def _cannot_edit(request):
            return False

        inline = object.__new__(CoreInline)
        inline.is_accessible = _accessible
        inline.can_edit = _cannot_edit
        try:
            asyncio.run(inline.authorize_inline_operation(MagicMock(), "edit"))
        except StarletteHTTPException as exc:
            assert exc.status_code == 403
        else:
            raise AssertionError("expected HTTPException(403)")

    def test_generic_ownership_backend_error_is_403(self):
        import asyncio
        from unittest.mock import AsyncMock, MagicMock

        from starlette_admin.views import InlineModelView as CoreInline

        inline = object.__new__(CoreInline)
        inline.find_by_parent = AsyncMock(side_effect=RuntimeError("db down"))
        try:
            asyncio.run(
                inline.ensure_child_belongs_to_parent(MagicMock(), "1", object())
            )
        except Exception as exc:
            from starlette.exceptions import HTTPException as StarletteHTTPException

            assert isinstance(exc, StarletteHTTPException)
            assert exc.status_code == 403
        else:
            raise AssertionError("expected HTTPException(403)")
