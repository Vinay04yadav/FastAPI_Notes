# The file replaces real FastAPI dependencies with test versions, so the test can use an isolated database and an authenticated fake user.

from routers.todos import get_db, get_current_user # Imports the exact dependency functions used by the Todo routes. The dependency overrides must use these same function objects.
from fastapi import status # status provides named constants such as status.HTTP_200_OK
from models import Todos
from main import app
from .utils import *


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user
# NOTE:
# that is FastAPI’s override syntax
# app.dependency_overrides is a dictionary maintained by the FastAPI application.
# Whenever FastAPI encounters Depends(get_db), call override_get_db instead.

# The key points are:
# The original dependency object must be used as the dictionary key.
# The replacement must be callable.
# The replacement must return/yield the shape expected by the route.
# The override remains active until removed or the application/test process ends.

# For example:
# app.dependency_overrides.clear()
# removes all overrides.

# To remove only one:
# app.dependency_overrides.pop(get_db, None)

# FastAPI normally sees Depends(get_db) and calls the real get_db. This mapping tells it:
# For get_db, call override_get_db instead.

# Similarly, FastAPI replaces Depends(get_current_user) with override_get_current_user.
# This works because todos.py imported get_current_user and get_db, and FastAPI dependency references use those exact callable objects.


def test_read_all_authenticated(existing_todo):
    response = client.get("/todos/")
    assert response.status_code == status.HTTP_200_OK
    # assert response.json() == [] # it has to be empty since we haven't added any todos yet.
    # If testdb.db already contains todos, this will fail or not reflect a fresh test database.
    assert response.json() == [{"complete": False, "title": "Learn to code!", "description": "Need to learn everyday!", "priority": 5, "id": 1, "owner_id": 1}] # we are assuming that id will be one for newly created todo, if we don't delete the todo then this will break since id would be something different.

def test_read_one_authenticated(existing_todo):
    response = client.get("/todos/todo/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"complete": False, "title": "Learn to code!", "description": "Need to learn everyday!", "priority": 5, "id": 1, "owner_id": 1} # instead of list it will be a single object.

def test_read_one_authenticated_not_found():
    response = client.get("/todos/todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail" : "Todo not found"}


def test_create_todo(existing_todo):
    request_data = {
        "title": "New Todo!",
        "description": "New todo description",
        "priority": 5,
        "complete": False
    }

    response = client.post("/todos/todo/", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED

    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 2).first()
    assert model.title == request_data.get("title")
    assert model.description == request_data.get("description")
    assert model.priority == request_data.get("priority")
    assert model.complete == request_data.get("complete")


def test_update_todo(existing_todo):
    request_data_update = {
        "title": "change the title of the todo already saved",
        "description": "Need to learn everyday!",
        "priority": 5,
        "complete": False,
    }

    response = client.put("/todos/todo/1", json=request_data_update)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    updated_model = db.query(Todos).filter(Todos.id == 1).first()
    assert updated_model.title == "change the title of the todo already saved"


def test_update_todo_not_found(existing_todo):
    request_data_update = {
        "title": "change the title of the todo already saved",
        "description": "Need to learn everyday!",
        "priority": 5,
        "complete": False,
    }

    response = client.put("/todos/todo/999", json=request_data_update)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}


def test_delete_todo(existing_todo):
    response = client.delete("/todos/todo/1")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model is None

    # ANOTHER WAY:
    # count = db.query(Todos).filter(Todos.id == 1).count()
    # assert count == 0

    # NOTE:
    # query(...) / filter(...) = build a query.
    # .first() / .all() / .one_or_none() = execute it and return data.


def test_delete_todo_not_found(existing_todo):
    response = client.delete("/todos/todo/999")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail" : "Todo not found"}