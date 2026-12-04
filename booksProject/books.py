from fastapi import FastAPI

app = FastAPI()

BOOKS = [
    {'title': 'Title One', 'author': 'Author One', 'category': 'science'},
    {'title': 'Title Two', 'author': 'Author Two', 'category': 'science'},
    {'title': 'Title Three', 'author': 'Author Three', 'category': 'history'},
    {'title': 'Title Four', 'author': 'Author Four', 'category': 'math'},
    {'title': 'Title Five', 'author': 'Author Five', 'category': 'math'},
    {'title': 'Title Six', 'author': 'Author Two', 'category': 'math'}
]


@app.get("/")
async def first_api(): 
    return {"message": "Hello Vinay"}

@app.get("/logs")
async def another_api():
    return "The logs are being printed here!"

@app.get("/books")
async def read_all_books():
    return BOOKS


# How to run a fastApi application / server
# uvicorn books:app --reload
# 1. uvicorn is a web server comes with fastapi, which we use to start a FastAPI application.
# 2. books is the python file name we are referring to.
# 3. app is the instance of FastAPI class we are referring to.
# 4. --reload will reload the application with every code change.
# This command will spin up the url : 127.0.0.1:8000

# There are two other ways too: 
# >>> fastapi run books.py -> This command will run the application in production mode. It will not reload the application with every code change.
# >>> fastapi dev books.py -> This command will run the application in development mode. It will reload the application with every code change.
# We will be using uvicorn because it's the most popular way to run a FastAPI application. It is also the recommended way to run a FastAPI application in production.

# Static path parameters: these are kind of hard coded parameters in the url. eg: 127.0.0.1:8000/books/book_one, now it could be book_two, book_three etc. but we have to hard code all the possible values in the url. This is not a good way to handle parameters in the url. So we will use dynamic path parameters instead.

# fastapi goes in chronological order so if there is a static parameter and a dynamic one, let us say they both are hitting the same url then the first one is shown and second one is never.


# NOTE : PATH PARAMETERS 

# @app.get("/books/{dynamic_param}")
# async def read_all_books(dynamic_param: str): # providing type to the parameter is recommended
#     return {"dynamic_param" : dynamic_param} # the parameter in the function and in url should match (dynamic_param in this case. if the spellings are different then we'll land into errors)


# @app.get("/books/mybook")
# async def read_all_books():
#     return {"book_title" : "My favourite book!"}

# since fastapi follows the order, the second url will be hit as the dynamic one, hence it will show {"dynamic_param" : mybook} and not {"book_title" : "My favourite book!"}
# If this one will be placed before dynamic one then even if you hit mybook endpoint dynamically, the static one will be hit.

@app.get("/books/{book_title}")
async def read_book(book_title: str):
    for book in BOOKS: # looping through all the books
        if(book.get('title').casefold() == book_title.casefold()): # casefold is a stronger way of lower.
            return book


# %20 is " " (space)


# NOTE : QUERY PARAMETERS

# filtering books by category:

@app.get("/books/")
async def read_category_by_query(category: str):
    books_to_return = []
    for book in BOOKS:
        if(book.get("category").casefold() == category.casefold()):
            books_to_return.append(book)

    return books_to_return

# FastAPI treats `category` as a query parameter because it is a function parameter that is not part of the route path (`/books/`). It is required because it has no default, so call this endpoint with, for example,`/books/?category=science`. Omitting `category` results in a 422 validation error.

# Query parameters do not select the route; the path does. Since `/books` is already registered above to return all books, `/books/` is a distinct path for this category filter. If both GET handlers used `/books`, the earlier matching route would handle the request.


# NOTE: PATH + QUERY Parameter

@app.get("/books/{book_author}/")
async def read_author_category_by_query(book_author: str, category: str):
    books_to_return = []
    for book in BOOKS:
        if(book.get("author").casefold() == book_author.casefold()) and \
            (book.get("category").casefold() == category.casefold()):
            books_to_return.append(book)

    return books_to_return

# ex url: http://127.0.0.1:8000/books/author%20two/?category=science