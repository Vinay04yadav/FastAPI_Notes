from fastapi import FastAPI, Body, Path, Query, HTTPException # Path is a way to validate path parameters and Query for query parameters, HTTPException to handle HTTP exceptions (HTTP exception is something that we have to raise withing our methods, which will cancel the functionality of our method and return a message in status code back to our user.)
from pydantic import BaseModel, Field
from typing import Optional
from starlette import status # Fastapi works using starlette so it comes with fastAPI and status helps us to return status codes on successful executions.

app = FastAPI()

class Book:
    id: int
    title: str
    author: str
    description: str
    rating: int
    publish_date: int

    # constructor
    def __init__(self, id, title, author, description, rating, publish_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.publish_date = publish_date
        

BOOKS = [
    Book(1, "Computer Science Pro", "Author 1", "A very nice book!", 5, 2010),
    Book(2, "Be Fast with FastAPI", "Author 1", "A great book!", 5, 2011),
    Book(3, "Master Endpoints", "Author 1", "A awesome book!", 5, 2010),
    Book(4, "HP1", "Author 2", "Book Description 1", 2, 2012),
    Book(5, "HP2", "Author 3", "Book Description 2", 3, 2020),
    Book(6, "HP3", "Author 4", "Book Description 3", 4, 2020),
]

@app.get("/books", status_code=status.HTTP_200_OK)
async def read_all_books():
    return BOOKS

# searching book by id
@app.get("/books/{book_id}", status_code=status.HTTP_200_OK)
async def read_book(book_id: int = Path(gt=0)):
    for book in BOOKS:
        if(book.id == book_id):
            return book

    # If the book is not found, the user has put wrong id, we need to throw 404 status code telling that client has sent a wrong request.
    raise HTTPException(status_code=404, detail="Item not found")

# filtering books by rating
@app.get("/books/", status_code=status.HTTP_200_OK)
async def read_book_by_rating(book_rating: int = Query(gt=-1, lt=6)):
    books_to_return = []
    for book in BOOKS:
        if(book.rating == book_rating):
            books_to_return.append(book)

    return books_to_return

# filtering by publishDate
@app.get("/books/publish-date/", status_code=status.HTTP_200_OK)
async def read_book_by_publish_date(book_published: int = Query(gt=2000, lt=2027)):
    books_to_return = []
    for book in BOOKS:
        if(book.publish_date == book_published):
            books_to_return.append(book)

    return books_to_return

# @app.post("/create-book")
# async def create_book(book_request = Body()):
#     BOOKS.append(book_request)
#     return book_request

    # Here in the post example, we are not doing any validation... anything can be written for the post method and it will be done, we need to do some validation, using Body() doesnt help with validation.

# for data validation and error handling we use pydantic library

# ** operator will pass the key/value from BookRequest() into Book() constructor (unpacks properly)

class BookRequest(BaseModel):
    id: Optional[int] = Field(description="ID is not needed on create", default=None) # even if we don't pass id in post request, it won't cause any issue since we are handling that already using find_book_id function.
    # Initially id will get a null value and then when the value is assigned using the fn, it will be updated.
    title: str = Field(min_length=3)
    author: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=100)
    rating: int = Field(gt=-1, lt=6)
    publish_date: int = Field(gt=2000, lt=2027)

    # We can even change the example on swagger UI, right now it's having id 0, rating 5, and "string" for other things.

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "A new book",
                "author": "codingWithRoby",
                "description": "A new description of a book",
                "rating": 5,
                "publish_date": 2020
            }
        }
    }

def find_book_id(book: Book):
    if(len(BOOKS) > 0):
        book.id = BOOKS[-1].id + 1
    else:
        book.id = 1

    # or we can write 
    # book.id = 1 if len(BOOKS) == 0 else BOOKS[-1].id + 1

    return book

@app.post("/create-book", status_code=status.HTTP_201_CREATED)
async def create_book(book_request: BookRequest):
    # BOOKS.append(book_request) # by directly doing this the type of book_request is BookRequest but we need to keep Book type everywhere so what we will do is dump the BookRequest data into Book.
    new_book = Book(**book_request.model_dump())
    print(type(new_book)) # now it's <class 'books2.Book'>
    find_book_id(new_book)
    BOOKS.append(new_book)
    return new_book


@app.put("/books/update-book", status_code=status.HTTP_204_NO_CONTENT) # we are not returning anything in this, 204 basically means what user had asked is done.
async def update_book(book: BookRequest):
    book_changed = False
    for i in range(len(BOOKS)):
        if(BOOKS[i].id == book.id):
            BOOKS[i] = book
            book_changed = True

    if not book_changed:
        raise HTTPException(status_code=404, detail="Item not found")


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int = Path(gt=0)):
    book_changed = False
    for i in range(len(BOOKS)):
        if(BOOKS[i].id == book_id):
            BOOKS.pop(i)
            book_changed = True
            break

    if not book_changed:
        raise HTTPException(status_code=404, detail="Item not found")

# NOTE: Without these http exceptions, if the id doesn't match or something, the status code will be 200 only because the function executed, with these exceptions we are rasing the right exceptions with right status codes.