# FastAPI Notes

This repository contains my notes and examples as I learn FastAPI.

## Files

- [`booksProject/books.py`](booksProject/books.py) — The example FastAPI application described below.
- [`FastAPI+Slides.pdf`](FastAPI+Slides.pdf) — A supplemental FastAPI slide deck for reference.
- `.gitignore` — Excludes the local `fastapienv/` virtual environment and generated Python cache files.

## `booksProject/books.py`

This file creates a `FastAPI` application named `app` and defines a sample in-memory collection named `BOOKS`. Each book is a dictionary with a `title`, `author`, and `category`:

| Title | Author | Category |
| --- | --- | --- |
| Title One | Author One | science |
| Title Two | Author Two | science |
| Title Three | Author Three | history |
| Title Four | Author Four | math |
| Title Five | Author Five | math |
| Title Six | Author Two | math |

### Endpoints

All endpoints use `GET`:

| Path | Inputs | What it returns |
| --- | --- | --- |
| `/` | None | A greeting: `{"message": "Hello Vinay"}` |
| `/logs` | None | A short log-message string |
| `/books` | None | The complete `BOOKS` list |
| `/books/{book_title}` | `book_title` in the path | The first book whose title matches, without regard to letter case |
| `/books/` | Required `category` query parameter | All books matching that category, without regard to letter case |
| `/books/{book_author}/` | `book_author` in the path and required `category` query parameter | All books matching both author and category, without regard to letter case |

Examples:

```text
/books/Title%20One
/books/?category=science
/books/author%20two/?category=science
```

`%20` represents a space in a URL. For example, `Title%20One` is received as `Title One`.

### Path parameters and query parameters

- A value written in braces in the route, such as `{book_title}` or `{book_author}`, is a **path parameter**. FastAPI takes its value from that part of the URL and passes it to the function argument with the same name.
- A function argument that is not included in the route path, such as `category: str`, is treated as a **query parameter**. Query parameters follow `?` in the URL as `name=value`; for example, `/books/?category=science`.
- `category` has no default value, so it is required. Calling `/books/` without `?category=...` results in a 422 request-validation error.
- Query parameters do not choose which endpoint handles a request; the HTTP method and path do. This file already uses `/books` to return all books, so `/books/` is a distinct route for category filtering. The trailing slash is a path choice here, not a general requirement for query parameters.
- The author-and-category route combines both kinds: the author is part of the path, while the category is supplied after `?`.

The title, category, and author comparisons use `casefold()`, so capitalization does not have to match. The title endpoint currently has no explicit not-found response: if no title matches, the function returns `None`. The category and author/category filters return an empty list when nothing matches.

### Notes and commented examples

The file also contains notes about:

- Starting the app with Uvicorn using `uvicorn books:app --reload` (`books` is the module name, `app` is the FastAPI instance, and `--reload` restarts the server after code changes).
- The FastAPI CLI alternatives `fastapi dev books.py` and `fastapi run books.py`.
- Static and dynamic path parameters, route order, and matching route parameter names. The sample static/dynamic routes in comments are teaching examples only; they are commented out and are not registered endpoints.

## Run the example

Install FastAPI and Uvicorn in your Python environment if they are not already installed. From the repository root, activate the environment if needed, then run:

```bash
cd booksProject
uvicorn books:app --reload
```

The app is available at <http://127.0.0.1:8000>. Interactive API documentation is at <http://127.0.0.1:8000/docs>.
