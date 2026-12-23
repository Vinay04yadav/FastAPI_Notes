# Pytest Todo Flow

This document covers the test flow from module setup through the create-Todo test. It explains the read-all, read-one, not-found, and create-Todo tests enough to understand how pytest, fixtures, dependency overrides, `TestClient`, and FastAPI work together.

## 1. Module import and setup

When pytest imports `test_todos.py`, it executes the module-level code once:

1. Creates the SQLite test engine.
2. Creates `TestingSessionLocal`.
3. Calls `Base.metadata.create_all(...)`.
4. Defines `override_get_db()` and `override_get_current_user()`.
5. Registers those overrides on `app`.
6. Creates `client = TestClient(app)`.

This module-level setup is not itself a test.

## 2. Pytest collection

Pytest collects these test functions:

- `test_read_all_authenticated(existing_todo)`
- `test_read_one_authenticated(existing_todo)`
- `test_read_one_authenticated_not_found()`
- `test_create_todo(existing_todo)`

It also discovers `existing_todo`, but as a fixture rather than a test.

## 3. Running tests independently

For tests that request `existing_todo`, pytest executes the fixture before the test body.

### Read-all test flow

For `test_read_all_authenticated(existing_todo)`:

1. Pytest calls `existing_todo()`.
2. The fixture creates and inserts a Todo into the test database.
3. `db.commit()` saves it.
4. Execution reaches `yield todo`.
5. Fixture execution pauses and pytest passes `todo` to the test parameter.
6. The test calls `client.get("/")`.
7. FastAPI resolves `get_db` and `get_current_user`.
8. Dependency overrides run instead of the real database/JWT dependencies:
   - `override_get_db()` creates and yields a test session.
   - `override_get_current_user()` returns the fake user dictionary.
9. The Todo endpoint queries Todos owned by fake user ID `1`.
10. The response is checked.
11. The test function finishes.
12. Pytest resumes `existing_todo()` after `yield`.
13. The fixture closes the session and deletes the Todo rows.

The same fixture setup/request/teardown flow is used for the other fixture-based tests.

### Not-found test flow

`test_read_one_authenticated_not_found()` does not request `existing_todo`, so the fixture does not insert a Todo for this test.

It requests `/todo/999`, receives no matching Todo, and checks for `404` plus the expected error detail.

## 4. Create-Todo test flow

`test_create_todo(existing_todo)` has two separate sources of setup:

- `existing_todo` inserts the first Todo.
- `request_data` defines the data sent in the POST request.

The flow is:

1. `existing_todo` inserts Todo 1 and pauses at `yield`.
2. `test_create_todo(existing_todo)` starts.
3. `request_data` is created locally.
4. `client.post("/todo/", json=request_data)` sends the HTTP POST.
5. FastAPI resolves its dependencies:
   - Test database session from `override_get_db`.
   - Fake authenticated user from `override_get_current_user`.
6. The real Todo POST endpoint validates `request_data`.
7. It creates a SQLAlchemy `Todos` object, assigns owner ID `1`, adds it to the test session, and commits it.
8. The test opens another session and queries the newly created Todo.
9. The test assumes the request-created Todo has ID `2`, because Todo 1 was inserted by the fixture.
10. It compares database fields with `request_data`.
11. The test finishes.
12. Pytest resumes `existing_todo()` and deletes rows/closes resources.

The fixture does not create `request_data`, and it does not send the POST request. `request_data` is only a Python dictionary passed to `client.post(json=request_data)`.

## 5. Dependency override flow

For a Todo request:

```text
TestClient request
  -> FastAPI sees Depends(get_db)
  -> calls override_get_db()
  -> creates a test Session
  -> yields it to the endpoint
  -> endpoint runs
  -> override_get_db() resumes
  -> closes the Session
```

The current-user dependency follows a similar path:

```text
FastAPI sees Depends(get_current_user)
  -> calls override_get_current_user()
  -> receives fake {"id": 1, ...}
  -> endpoint receives user
```

## 6. Ordering and cleanup considerations

The test suite is not guaranteed to leave the database in a known state unless setup and cleanup reset it reliably.

- Clear Todos before fixture insertion.
- Do not assume the created ID is exactly `2`; query by unique request fields or capture/refresh the created object.
- Close database sessions opened by tests.
- Avoid depending on test execution order.

## Overall flow

```text
pytest imports module
  -> pytest collects tests
  -> fixture setup
  -> test request to FastAPI
  -> dependency overrides
  -> endpoint/database work
  -> assertions
  -> fixture teardown
  -> next test
```
