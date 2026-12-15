"""Unit tests for the Tortoise contrib's view construction and converter
error paths. No database connection is required: everything here inspects
model metadata available at class-definition time.
"""

from unittest.mock import AsyncMock, MagicMock

import pytest
from starlette.exceptions import HTTPException
from starlette_admin.contrib.tortoise import ModelView
from starlette_admin.contrib.tortoise.converters import ModelConverter
from starlette_admin.contrib.tortoise.exceptions import (
    InvalidModelError,
    NotSupportedField,
)
from starlette_admin.fields import ComputedField, IntegerField, StringField
from tortoise import fields
from tortoise.models import Model


class Item(Model):
    id = fields.IntField(primary_key=True)
    name = fields.CharField(max_length=50)
    payload = fields.BinaryField(null=True)


class Node(Model):
    """A model whose relations are never resolved: this module is never
    passed to `Tortoise.init()` or `Tortoise.init_models()`.
    """

    id = fields.IntField(primary_key=True)
    parent = fields.ForeignKeyField("models.Node", related_name="children")


def test_invalid_model_raises():
    class NotAModel:
        pass

    with pytest.raises(InvalidModelError, match="not a Tortoise ORM model"):
        ModelView(NotAModel)


def test_uninitialized_relations_raise():
    with pytest.raises(InvalidModelError, match="not initialized"):
        ModelView(Node)


def test_pk_field_falls_back_to_string_field():
    class ItemView(ModelView):
        fields = ["name"]

    view = ItemView(Item)
    assert view.pk_attr == "id"
    assert view.pk_field == StringField("id")


def test_declared_pk_field_is_reused():
    class ItemView(ModelView):
        fields = ["id", "name"]

    view = ItemView(Item)
    assert isinstance(view.pk_field, IntegerField)


def test_base_field_instances_pass_through():
    class ItemView(ModelView):
        fields = [
            "id",
            StringField("name", label="Custom", searchable=False, orderable=False),
            ComputedField("summary", getter=lambda req, obj: obj.name),
        ]

    view = ItemView(Item)
    assert view.fields[1].label == "Custom"
    assert view.searchable_fields == ["id"]
    assert view.sortable_fields == ["id"]
    assert not view.fields[1].searchable
    assert not view.fields[1].orderable
    assert not view.fields[2].searchable
    assert not view.fields[2].orderable


def test_unknown_field_name_raises():
    class ItemView(ModelView):
        fields = ["nope"]

    with pytest.raises(ValueError, match="Can't find field with key: nope"):
        ItemView(Item)


def test_unsupported_field_type_raises():
    with pytest.raises(NotSupportedField, match="BinaryField is not supported"):
        ModelConverter().convert_fields_list(fields=["payload"], model=Item)


def test_register_converter_plugin_api():
    """`register_converter` (the plugin API) extends every new
    `ModelConverter` instance, since it feeds `_external_converters`."""
    from starlette_admin.contrib.tortoise.converters import (
        _EXTERNAL_CONVERTERS,
        register_converter,
    )

    class _PluginFieldType(fields.Field):
        pass

    @register_converter(_PluginFieldType)
    def _conv_plugin_type(name, field):
        return StringField(name)

    try:
        converter = ModelConverter()
        assert converter.get_converter(_PluginFieldType()) is _conv_plugin_type
    finally:
        del _EXTERNAL_CONVERTERS[_PluginFieldType]


@pytest.mark.asyncio
async def test_inline_ownership_malformed_pk_is_403():
    from starlette_admin.contrib.tortoise.view import (
        InlineModelView as TortoiseInline,
    )

    inline = object.__new__(TortoiseInline)
    inline._coerce_pk = MagicMock(return_value=None)
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(MagicMock(), "bad", object())
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_inline_ownership_filter_error_is_403():
    from starlette_admin.contrib.tortoise.view import (
        InlineModelView as TortoiseInline,
    )

    inline = object.__new__(TortoiseInline)
    inline._coerce_pk = MagicMock(return_value=1)
    inline.parent_view = MagicMock()
    inline.parent_view.get_pk_value = AsyncMock(return_value=1)
    inline.pk_attr = "id"
    inline._get_fk_attr = MagicMock(return_value="article_id")
    model = MagicMock()
    model.filter.side_effect = RuntimeError("db down")
    inline.model = model
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(MagicMock(), "1", object())
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_inline_ownership_not_exists_is_403():
    from starlette_admin.contrib.tortoise.view import (
        InlineModelView as TortoiseInline,
    )

    inline = object.__new__(TortoiseInline)
    inline._coerce_pk = MagicMock(return_value=1)
    inline.parent_view = MagicMock()
    inline.parent_view.get_pk_value = AsyncMock(return_value=1)
    inline.pk_attr = "id"
    inline._get_fk_attr = MagicMock(return_value="article_id")
    qs = MagicMock()
    qs.exists = AsyncMock(return_value=False)
    inline.model = MagicMock()
    inline.model.filter.return_value = qs
    with pytest.raises(HTTPException) as exc:
        await inline.ensure_child_belongs_to_parent(MagicMock(), "999", object())
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_inline_ownership_exists_ok():
    from starlette_admin.contrib.tortoise.view import (
        InlineModelView as TortoiseInline,
    )

    inline = object.__new__(TortoiseInline)
    inline._coerce_pk = MagicMock(return_value=1)
    inline.parent_view = MagicMock()
    inline.parent_view.get_pk_value = AsyncMock(return_value=1)
    inline.pk_attr = "id"
    inline._get_fk_attr = MagicMock(return_value="article_id")
    qs = MagicMock()
    qs.exists = AsyncMock(return_value=True)
    inline.model = MagicMock()
    inline.model.filter.return_value = qs
    await inline.ensure_child_belongs_to_parent(MagicMock(), "1", object())
