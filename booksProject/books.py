from fastapi import Body, FastAPI # Body is used in POST method to get the data from the request body. FastAPI is a class which we will use to create an instance of FastAPI application.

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


# NOTE: POST Method -> used to create data

# GET cannot have a body but POST can have.
@app.post("/books/create_book")
async def create_book(new_book = Body()):
    BOOKS.append(new_book)

# Although in python we can put double or single quotes for string but when using POST method, use double quotes in request body.
# since we aren't returning anything in the function, we'll see status code 200 and Response body null.

# NOTE:
# In books.py, new_book = Body() has no type or schema, so FastAPI accepts any valid JSON body—including a JSON string—and passes it to BOOKS.append(new_book). That’s why the string shows up in the list. The request succeeds with 200 because the endpoint doesn’t reject it; it returns null because the function has no return statement.

# For a books API, define a model so FastAPI validates the body’s shape:
# from pydantic import BaseModel

# class Book(BaseModel):
#     title: str
#     author: str
#     category: str

# @app.post("/books/create_book", status_code=201)
# async def create_book(new_book: Book):
#     book = new_book.model_dump()
#     BOOKS.append(book)
#     return book

# Now the request body must be an object with those fields; sending a string or omitting a required field produces a 422 validation response instead of adding it. 201 indicates a resource was created, and returning the created book gives the client a useful response. Note that BOOKS is only in memory, so changes won’t persist after the app restarts.
# the example doesn’t use Body() explicitly, but new_book: Book still comes from the request body. FastAPI recognizes the Pydantic model parameter as body data, then validates it against the model.

# We can write new_book: Book = Body() to make that explicit, but it’s usually unnecessary. Body() is more useful when we want to explicitly mark a simple value like str as body data

@app.put("/books/update_book")
async def update_book(updated_book=Body()):
    for i in range(len(BOOKS)):
        if(BOOKS[i].get('title').casefold() == updated_book.get('title').casefold()):
            BOOKS[i] = updated_book
            return updated_book

# This thing can also be written using enumerate like: 
# for index, book in enumerate(BOOKS):
#     if book["title"].casefold() == updated_book["title"].casefold():
#         BOOKS[index] = updated_book
#         return updated_book

# enumerate() returns both the index and value while iterating.
# It avoids manually maintaining a counter inside a for loop.
# Syntax: enumerate(iterable, start=0)
# By default, indexing starts from 0, but we can change it using start.



@app.delete("/books/delete_book/{book_title}")
async def delete_book(book_title: str):
    for index, book in enumerate(BOOKS):
        if(book['title'].casefold() == book_title.casefold()):
            BOOKS.pop(index) # .pop() without a key raises TypeError. To remove the whole book, call .pop(index) on BOOKS list
            break


# creating a new API Endpoint that can fetch all books from a specific author using either Path parameters or Query Parameters

# USING PATH PARAMETER
# @app.get("/books/books_from_author/{book_author}")
# async def fetch_books_from_author(book_author: str):
#     books_to_return = []
#     for book in BOOKS:
#         if(book.get('author').casefold() == book_author.casefold()):
#             books_to_return.append(book)

#     return books_to_return

# USING QUERY PARAMETER
@app.get("/books/books_from_author/")
async def fetch_books_from_author(book_author: str):
    books_to_return = []
    for book in BOOKS:
        if(book.get('author').casefold() == book_author.casefold()):
            books_to_return.append(book)

    return books_to_return

# THIS WILL CAUSE ONE ISSUE BECAUSE THIS ROUTE WILL TRY TO MATCH IT WITH books/{book_author}/ BECAUSE IT IS WRITTEN BEFORE THIS ONE, book_author WILL BECOME books_from_author and IT WILL EXPECT ANOTHER PARAMETER AS WELL SINCE WE ARE USING THAT IN THE ABOVE ONE, TO NOT FACE THIS WE CAN PUT THIS FUNCTION BEFORE THAT ONE.

# NOTE: always put smaller api endpoints before the larger ones (the ones taking more parameters should come later than the shorter ones)