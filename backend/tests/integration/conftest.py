import os
import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.engine import make_url


@pytest.fixture
async def integration_context(api_app):
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("Set TEST_DATABASE_URL to run PostgreSQL integration tests")

    url = make_url(database_url)
    if not url.drivername.startswith("postgresql+asyncpg"):
        pytest.fail("TEST_DATABASE_URL must use postgresql+asyncpg")
    if "test" not in (url.database or "").lower():
        pytest.fail("Refusing to run integration tests: TEST_DATABASE_URL database name must contain 'test'")

    from core.database import Base, get_db
    from main import app

    schema = f"codex_test_{uuid.uuid4().hex}"
    admin_engine = create_async_engine(database_url)
    test_engine = None
    try:
        async with admin_engine.begin() as connection:
            await connection.execute(text(f'CREATE SCHEMA "{schema}"'))

        test_engine = create_async_engine(
            database_url,
            connect_args={"server_settings": {"search_path": schema}},
        )
        async with test_engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

        session_factory = async_sessionmaker(test_engine, expire_on_commit=False)

        async def override_get_db():
            async with session_factory() as session:
                yield session

        app.dependency_overrides[get_db] = override_get_db
        yield session_factory
    finally:
        app.dependency_overrides.pop(get_db, None)
        if test_engine is not None:
            await test_engine.dispose()
        async with admin_engine.begin() as connection:
            await connection.execute(text(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE'))
        await admin_engine.dispose()


@pytest.fixture
async def integration_client(integration_context):
    import httpx

    from main import app

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client


@pytest.fixture
async def seeded_admin(integration_context):
    from authentication.security import hash_password
    from core.enums import LangEnum, UserRole
    from users.models import UserOrm

    async with integration_context() as session:
        admin = UserOrm(
            email="admin@integration.test",
            name="Integration Admin",
            password_hash=hash_password("admin-password"),
            role=UserRole.ADMIN,
            native_language=LangEnum.EN,
            daily_goal_minutes=15,
            is_active=True,
        )
        session.add(admin)
        await session.commit()
        await session.refresh(admin)
        return admin.id
