# Now This is the todos route file, everything we did in main.py is now here having todos route.

from fastapi import APIRouter, Depends, HTTPException, Path, Request
from starlette import status
from models import Todos
from database import sessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from .auth import get_current_user
from starlette.responses import RedirectResponse # This redirect response will help us to redirect users on different urls, say if user is not logged in and tries to access todo page then we can redirect him to login page.
from fastapi.templating import Jinja2Templates


templates = Jinja2Templates(directory="templates")

router = APIRouter(
     prefix="/todos",
     tags=["todos"]
)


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

user_dependency = Annotated[dict, Depends(get_current_user)]

# pydantic model to validate post and put requests.
class TodoRequest(BaseModel):
    # ID is being automatically handled by sqlite since it's unique, primary key and not null and a user anyways is not supposed to pass the id, that has to be done by the db and backend.
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    complete: bool


def redirect_to_login():
     redirect_response = RedirectResponse(url="/auth/login-page", status_code=status.HTTP_302_FOUND)
     redirect_response.delete_cookie(key="access_token") # Deleting the cookie is not necessary when no cookie exists, but it is safe and useful as cleanup
     return redirect_response

#### Pages ####
@router.get("/todo-page")
async def render_todo_page(request: Request, db: db_dependency):
    try:
         user = await get_current_user(request.cookies.get("access_token"))
         if user is None:
              return redirect_to_login()

         todos = db.query(Todos).filter(Todos.owner_id == user.get("id")).all() # all the todos belonging to user

         return templates.TemplateResponse(request=request, name="todo.html", context={"todos": todos, "user": user})

    except:
         return redirect_to_login()


@router.get("/add-todo-page")
async def render_todo_page(request: Request):
     try:
        user = await get_current_user(request.cookies.get("access_token"))
        if user is None:
             return redirect_to_login()

        return templates.TemplateResponse(request=request, name="add-todo.html", context={"user": user})

     except:
          return redirect_to_login()


@router.get("/edit-todo-page/{todo_id}")
async def render_edit_todo_page(request: Request, todo_id: int, db: db_dependency):
     try:
          user = await get_current_user(request.cookies.get("access_token"))
          if user is None:
               return redirect_to_login()

          todo = db.query(Todos).filter(Todos.id == todo_id).first()

          return templates.TemplateResponse(request=request, name="edit-todo.html", context={"todo": todo, "user": user})

     except:
          return redirect_to_login()




#### Endpoints ####
@router.get("/", status_code=status.HTTP_200_OK)
async def read_all(user: user_dependency, db: db_dependency): # equivalent to -> db: Annotated[Session, Depends(get_db)]
    if user is None:
            raise HTTPException(status_code=401, detail="Authentication Failed")
    return db.query(Todos).filter(Todos.owner_id == user.get("id")).all() 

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


@router.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
async def read_todo_by_id(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    if user is None:
            raise HTTPException(status_code=401, detail="Authentication Failed")
    todo_model = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first() # first makes it fast, since we know there is only one and unique id, we can stop our search as soon as we find the id.

    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=404, detail="Todo not found")


# FastAPI resolves dependencies before create_todo() runs.
# user_dependency calls get_current_user(), which extracts the Bearer token, validates it, and returns {'username': ..., 'id': ...}.
# That result is injected into user, so create_todo() only executes after authentication has succeeded. The check for user is None is defensive;
# get_current_user normally returns a user or raises 401.
@router.post("/todo", status_code=status.HTTP_201_CREATED)
async def create_todo(user: user_dependency, db: db_dependency, todo_request: TodoRequest):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    todo_model = Todos(**todo_request.model_dump(), owner_id=user.get("id")) # since we have added owner column as foreign key.

    db.add(todo_model)
    db.commit() # think of adding and commit like git. commit will actually flush everything into db


@router.put("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(user: user_dependency, db: db_dependency, todo_request: TodoRequest, todo_id: int = Path(gt=0)):
    if user is None:
            raise HTTPException(status_code=401, detail="Authentication Failed")
    todo_model = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first()
    if(todo_model is None):
        raise HTTPException(status_code=404, detail="Todo not found")

    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority = todo_request.priority
    todo_model.complete = todo_request.complete

    db.add(todo_model)
    db.commit()


@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    if user is None:
                raise HTTPException(status_code=401, detail="Authentication Failed")
    todo_model = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first()

    if(todo_model is None):
        raise HTTPException(status_code=404, detail="Todo not found")

    db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).delete()
    db.commit()