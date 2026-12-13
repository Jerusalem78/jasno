# PostgreSQL integration tests

These tests send HTTP requests through the real FastAPI app and use its real services and repositories against PostgreSQL. They create a uniquely named temporary schema for each test, then drop only that schema afterward.

Set `TEST_DATABASE_URL` to a dedicated PostgreSQL database whose name contains `test` (for example, `jasno_test`). The database user needs permission to create and drop schemas. Do not point this variable at a production or development database.

From the `backend` directory, run:

```bash
TEST_DATABASE_URL='postgresql+asyncpg://USER:PASSWORD@HOST:5432/jasno_test' uv run --extra test pytest tests/integration -q
```

To run the service, mocked-route, and integration tests together:

```bash
TEST_DATABASE_URL='postgresql+asyncpg://USER:PASSWORD@HOST:5432/jasno_test' uv run --extra test pytest tests -q
```

If `TEST_DATABASE_URL` is unset, integration tests are skipped; the other tests still run.
