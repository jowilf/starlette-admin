"""A sync engine must not run SQL on the event loop.

Every blocking call on a sync ``Session`` is expected to go through
``anyio.to_thread``. These tests record the thread each statement runs on
and check that none ran on the event loop's thread.
"""

import threading

import anyio
from sqlalchemy import Integer, String, create_engine, event, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.pool import StaticPool
from starlette.applications import Starlette
from starlette_admin.contrib.sqla import Admin
from starlette_admin.contrib.sqla.view import ModelView, _begin_nested_in_thread

from tests.utils import csrf_async_client


class Base(DeclarativeBase):
    pass


class Note(Base):
    __tablename__ = "sync_session_note"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(100))


async def test_create_and_edit_run_sql_off_the_event_loop():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    admin = Admin(engine)
    admin.add_view(ModelView(Note))
    app = Starlette()
    admin.mount_to(app)

    on_loop: list[str] = []
    loop_thread = threading.get_ident()

    def record(conn, cursor, statement, parameters, context, executemany):
        if threading.get_ident() == loop_thread:
            on_loop.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        async with csrf_async_client(app) as client:
            response = await client.post(
                "/admin/note/create", data={"title": "a"}, follow_redirects=False
            )
            assert response.status_code == 303
            response = await client.post(
                "/admin/note/edit?pk=1", data={"title": "b"}, follow_redirects=False
            )
            assert response.status_code == 303
    finally:
        event.remove(engine, "before_cursor_execute", record)

    assert on_loop == []
    with Session(engine) as session:
        assert session.execute(select(Note.title)).scalar_one() == "b"


async def test_a_cancelled_savepoint_is_still_left():
    """A request cancelled inside the savepoint still rolls it back, as
    `with session.begin_nested():` does, although leaving it awaits a thread."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        with anyio.CancelScope() as scope:
            async with _begin_nested_in_thread(session):
                scope.cancel()
                await anyio.sleep(0)
        assert scope.cancelled_caught
        assert not session.in_nested_transaction()
