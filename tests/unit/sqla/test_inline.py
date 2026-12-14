"""Unit tests for `starlette_admin.contrib.sqla` `InlineModelView` helpers."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from starlette.datastructures import State
from starlette.exceptions import HTTPException
from starlette_admin import IntegerField, StringField
from starlette_admin.contrib.sqla.view import InlineModelView, ModelView


class Base(DeclarativeBase):
    pass


class _Other(Base):
    __tablename__ = "test_inline_other"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)


class _Parent(Base):
    __tablename__ = "test_inline_parent"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    other_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("test_inline_other.id")
    )
    children: Mapped[list["_Child"]] = relationship("_Child", back_populates="parent")
    other: Mapped["_Other"] = relationship("_Other", uselist=False)


class _Child(Base):
    __tablename__ = "test_inline_child"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    parent_id: Mapped[int] = mapped_column(Integer, ForeignKey("test_inline_parent.id"))
    parent: Mapped["_Parent"] = relationship("_Parent", back_populates="children")


class _Orphan(Base):
    __tablename__ = "test_inline_orphan"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    parent_id: Mapped[int] = mapped_column(Integer)


class _ParentView(ModelView):
    fields = [IntegerField("id"), StringField("name")]


class _ChildInline(InlineModelView):
    model = _Child
    fk_attr = ""
    fields = [IntegerField("id"), IntegerField("parent_id")]


class _AutoChildInline(InlineModelView):
    model = _Child
    fk_attr = ""
    fields = [IntegerField("id"), IntegerField("parent_id")]


class _ChildInlineExplicit(InlineModelView):
    model = _Child
    fk_attr = "parent_id"
    fields = [IntegerField("id"), IntegerField("parent_id")]


class _OrphanInline(InlineModelView):
    model = _Orphan
    fk_attr = ""
    fields = [IntegerField("id"), IntegerField("parent_id")]


def test_detect_fk_requires_parent_view():
    inline = _ChildInline()
    with pytest.raises(RuntimeError, match="Cannot auto-detect fk_attr"):
        inline._get_fk_attr()


def test_detect_fk_skips_unrelated_relationships():
    inline = _AutoChildInline()
    inline.parent_view = _ParentView(_Parent)
    assert inline._get_fk_attr() == "parent_id"


def test_detect_fk_fails_when_no_relationship():
    inline = _OrphanInline()
    inline.parent_view = _ParentView(_Parent)
    with pytest.raises(ValueError, match="cannot auto-detect fk_attr"):
        inline._get_fk_attr()


@pytest.mark.asyncio
async def test_find_by_parent_uses_async_session():
    inline = _ChildInlineExplicit()
    inline.parent_view = _ParentView(_Parent)
    parent = _Parent(id=1, name="P")
    child = _Child(id=1, parent_id=1)

    request = MagicMock()
    session = MagicMock(spec=AsyncSession)
    session.execute = AsyncMock(
        return_value=MagicMock(
            scalars=MagicMock(
                return_value=MagicMock(
                    unique=MagicMock(
                        return_value=MagicMock(all=MagicMock(return_value=[child]))
                    )
                )
            )
        )
    )
    request.state.session = session

    rows = await inline.find_by_parent(request, parent)
    session.execute.assert_awaited_once()
    assert rows == [child]


class _OwnParent(Base):
    __tablename__ = "unit_own_parent"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    children: Mapped[list["_OwnChild"]] = relationship(
        "_OwnChild", back_populates="parent"
    )


class _OwnChild(Base):
    __tablename__ = "unit_own_child"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    parent_id: Mapped[int] = mapped_column(Integer, ForeignKey("unit_own_parent.id"))
    parent: Mapped["_OwnParent"] = relationship("_OwnParent", back_populates="children")


class _OwnOrder(Base):
    __tablename__ = "unit_own_order"
    store_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    seq: Mapped[int] = mapped_column(Integer, primary_key=True)


class _OwnOrderLine(Base):
    __tablename__ = "unit_own_order_line"
    order_store_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_seq: Mapped[int] = mapped_column(Integer, primary_key=True)
    line_no: Mapped[int] = mapped_column(Integer, primary_key=True)


class _OwnChildInline(InlineModelView):
    model = _OwnChild
    fk_attr = "parent_id"
    fields = [IntegerField("id"), IntegerField("parent_id")]


class _OwnParentView(ModelView):
    fields = [IntegerField("id")]


class _OwnOrderLineInline(InlineModelView):
    model = _OwnOrderLine
    fk_attr = ("order_store_id", "order_seq")
    fields = [
        IntegerField("order_store_id"),
        IntegerField("order_seq"),
        IntegerField("line_no"),
    ]


class _OwnOrderView(ModelView):
    fields = [IntegerField("store_id"), IntegerField("seq")]


def _own_sqla_inline():
    inline = _OwnChildInline()
    inline.parent_view = _OwnParentView(_OwnParent)
    return inline


def _own_request(session):
    req = MagicMock()
    req.state.session = session
    return req


def _own_ok_result(exists=True):
    res = MagicMock()
    res.scalar_one_or_none.return_value = 1 if exists else None
    return res


@pytest.mark.asyncio
async def test_ownership_async_session_exists():
    inline = _own_sqla_inline()
    session = MagicMock(spec=AsyncSession)
    session.execute = AsyncMock(return_value=_own_ok_result(True))
    await inline.ensure_child_belongs_to_parent(
        _own_request(session), "1", _OwnParent(id=1)
    )
    session.execute.assert_awaited_once()


@pytest.mark.asyncio
async def test_ownership_sync_not_exists_is_403():
    inline = _own_sqla_inline()
    session = MagicMock()
    session.execute.return_value = _own_ok_result(False)
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(
            _own_request(session), "999", _OwnParent(id=1)
        )
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_ownership_malformed_single_pk_is_403():
    inline = _own_sqla_inline()
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(
            _own_request(MagicMock()), "not-an-int", _OwnParent(id=1)
        )
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_ownership_execute_error_is_403():
    inline = _own_sqla_inline()
    session = MagicMock()
    session.execute.side_effect = RuntimeError("db down")
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(
            _own_request(session), "1", _OwnParent(id=1)
        )
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_ownership_async_execute_error_is_403():
    inline = _own_sqla_inline()
    session = MagicMock(spec=AsyncSession)
    session.execute = AsyncMock(side_effect=RuntimeError("db down"))
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(
            _own_request(session), "1", _OwnParent(id=1)
        )
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_ownership_bad_composite_pk_is_403():
    inline = _OwnOrderLineInline()
    inline.parent_view = _OwnOrderView(_OwnOrder)
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(
            _own_request(MagicMock()), "1", _OwnOrder(store_id=1, seq=1)
        )
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_ownership_composite_fk_clause_error_is_403():
    inline = _OwnOrderLineInline()
    inline.parent_view = _OwnOrderView(_OwnOrder)
    with (
        patch.object(
            type(inline), "_build_fk_parent_map", side_effect=RuntimeError("no fk")
        ),
        pytest.raises(HTTPException) as exc,
    ):
        await inline.ensure_child_belongs_to_parent(
            _own_request(MagicMock()),
            "1,1,1",
            _OwnOrder(store_id=1, seq=1),
        )
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_ownership_missing_session_is_403():
    inline = _own_sqla_inline()
    request = MagicMock()
    request.state = State()
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(request, "1", _OwnParent(id=1))
    assert exc.value.status_code == 403
