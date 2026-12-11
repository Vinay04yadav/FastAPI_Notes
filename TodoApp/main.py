# Now lets actually create the table in database using database engine and models.

from fastapi import FastAPI, Depends, HTTPException, Path
from starlette import status
import models
from models import Todos
from database import engine, sessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from routers import auth


app = FastAPI()

models.Base.metadata.create_all(bind=engine) # this will create the table in database using database engine and models. The create_all method is used to create all the tables in the database that are defined in the models. The bind parameter is used to bind the database engine to the models.
# NOTE: This will only run when todos.db doesn't exist, if it's there it wont execute. hence if we make additions to our model then it won't run automatically since db file is already there.

# After running main file till here, todos.db will be created (uvicorn main:app --reload)

app.include_router(auth.router) # This is how we include the router in our main app instance.


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

# NOTE: The code before finally is executed before the response and finally is executed after the response has been delivered.
# This thing makes fastAPI fast and safe since it only opens a db connection when required and closes as soon as the purpose is served.

db_dependency = Annotated[Session, Depends(get_db)] # This is a new way of declaring dependencies in fastAPI. It is a new feature in python 3.9 and above. It is used to declare dependencies in a more readable way.

# Session is the type. It tells Python that db is a SQLAlchemy database session.
# Depends(get_db) is FastAPI metadata. It tells FastAPI to call get_db() and provide its result as db.

# So the function is effectively saying:
# “db will be a SQLAlchemy session.”
# And the Depends(get_db) part says:
# “Before running this endpoint, call get_db(), use the yielded session, and close it afterward.”

# Annotated combines both pieces into one reusable declaration:
# It is not passing Session and Depends() as two separate types. It is constructing one annotated type whose base type is Session and whose metadata says how FastAPI should obtain it.

# pydantic model to validate post and put requests.
class TodoRequest(BaseModel):
    # ID is being automatically handled by sqlite since it's unique, primary key and not null and a user anyways is not supposed to pass the id, that has to be done by the db and backend.
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    complete: bool


@app.get("/", status_code=status.HTTP_200_OK)
async def read_all(db: db_dependency): # equivalent to -> db: Annotated[Session, Depends(get_db)]
    return db.query(Todos).all() 

# NOTE: breakdown of return statement for understanding
# It works from left to right:

# db —> the SQLAlchemy Session provided by get_db().
# db.query(Todos) —> creates a database query for the Todos model/table.
# .all() —> executes that query and returns every matching row as a Python list.
# return —> sends the list back to FastAPI, which converts it to JSON.
# Conceptually, it is equivalent to: SELECT * FROM todos;

# Todos is a Python class, but SQLAlchemy treats it as a mapped table model.

# Because Todos inherits from SQLAlchemy’s Base, SQLAlchemy registers it as a mapping between:
# the Python class Todos
# the database table todos

# When we call:
# db.query(Todos)
# SQLAlchemy uses that mapping to generate a query equivalent to:
# SELECT * FROM todos;
# Then .all() executes it and converts each returned row into a Todos object.


@app.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
async def read_todo_by_id(db: db_dependency, todo_id: int = Path(gt=0)):
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first() # first makes it fast, since we know there is only one and unique id, we can stop our search as soon as we find the id.

    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=404, detail="Todo not found")


@app.post("/todo", status_code=status.HTTP_201_CREATED)
async def create_todo(db: db_dependency, todo_request: TodoRequest):
    todo_model = Todos(**todo_request.model_dump())

    db.add(todo_model)
    db.commit() # think of adding and commit like git. commit will actually flush everything into db


@app.put("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(db: db_dependency, todo_request: TodoRequest, todo_id: int = Path(gt=0)):
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
    if(todo_model is None):
        raise HTTPException(status_code=404, detail="Todo not found")

    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority = todo_request.priority
    todo_model.complete = todo_request.complete

    db.add(todo_model)
    db.commit()


@app.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(db: db_dependency, todo_id: int = Path(gt=0)):
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first()

    if(todo_model is None):
        raise HTTPException(status_code=404, detail="Todo not found")

    db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()