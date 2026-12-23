# FastAPI Notes

This repository contains my FastAPI learning notes and example applications. I will add more notes as I continue.

## `booksProject/`

| File | Summary |
| --- | --- |
| `books.py` | Introductory FastAPI examples covering application setup, GET requests, path parameters, query parameters, POST/PUT/DELETE operations, and running a FastAPI app. |
| `books2.py` | A larger in-memory books API covering CRUD routes, filtering, Pydantic request validation, parameter validation with `Path` and `Query`, and HTTP status codes using Starlette. |
| `statusCodes.md` | Notes summarizing common HTTP status-code groups and examples of 2xx, 4xx, and 5xx responses. |

## `TodoApp/`

### Application files

| File | Summary |
| --- | --- |
| `main.py` | Creates the FastAPI application, initializes database tables, adds the health-check endpoint, and registers the auth, Todo, admin, and users routers. |
| `database.py` | Configures the PostgreSQL SQLAlchemy engine and database sessions using environment variables. |
| `models.py` | Defines SQLAlchemy `Users` and `Todos` models, including their columns and the Todo owner foreign key. |

### `TodoApp/routers/`

| File | Summary |
| --- | --- |
| `auth.py` | Handles user registration, password hashing and authentication, JWT creation/validation, OAuth2 password login, and the current-user dependency. |
| `todos.py` | Provides authenticated CRUD endpoints for Todos and limits read/update/delete operations to the current user's owned Todos. |
| `users.py` | Provides authenticated user-profile access and endpoints for changing a password or phone number. |
| `admin.py` | Provides role-protected admin endpoints for listing all Todos and deleting a Todo by ID. |
| `JWT.md` | Detailed notes about JWT structure, login and request flows, access/refresh-token concepts, authorization, and security considerations. |

### `TodoApp/todoalembic/`

| File or folder | Summary |
| --- | --- |
| `env.py` | Configures Alembic to use PostgreSQL environment variables and the application's SQLAlchemy metadata. |
| `versions/` | Contains database migration revisions; the current revision adds the user `phone_number` column. |
| `README` | Brief information about the Alembic migration environment. |
| `script.py.mako` | Alembic's template for generating migration revision files. |

### `TodoApp/alembic.ini`

Alembic's project configuration, including the migrations directory and a non-secret placeholder database URL overridden by `env.py`.

### `TodoApp/test/`

| File | Summary |
| --- | --- |
| `test_example.py` | Basic pytest examples for assertions, types, booleans, collections, and fixtures. |
| `test_main.py` | Tests the application's health-check endpoint using FastAPI's `TestClient`. |
| `test_todos.py` | Tests Todo read, create, update, delete, and not-found behavior with dependency overrides and test fixtures. |
| `test_auth.py` | Tests password authentication, JWT creation/decoding, and current-user/JWT validation, including async tests. |
| `test_users.py` | Tests authenticated user lookup and password/phone-number update behavior. |
| `test_admin.py` | Tests admin Todo read/delete behavior and role authorization. |
| `utils.py` | Shared test database setup, dependency overrides, `TestClient`, and reusable fixtures. |
| `pytestflow.md` | Notes explaining the pytest module setup, collection, fixture, dependency override, and request flow through the create-Todo test. |

## Root files

| File | Summary |
| --- | --- |
| `requirements.txt` | Python packages used by the examples and tests, including FastAPI, SQLAlchemy, PostgreSQL driver, Alembic, Passlib, JWT, and pytest dependencies. |
| `.gitignore` | Excludes local environments, Python cache files, environment variables, local databases, and test database files. |
