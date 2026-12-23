# The file replaces real FastAPI dependencies with test versions, so the test can use an isolated database and an authenticated fake user.

from sqlalchemy import create_engine, text # Imports SQLAlchemy’s function for creating a database engine/connection.
from sqlalchemy.pool import StaticPool # Imports StaticPool, which keeps one in-memory-style shared connection for the SQLite test engine. It is useful with SQLite’s multiple connection/thread behavior.
from sqlalchemy.orm import sessionmaker # Imports sessionmaker, which creates the factory for SQLAlchemy Session objects.
from database import Base # Imports the SQLAlchemy declarative base used by models.py. SQLAlchemy uses Base.metadata to know which mapped tables/models should be created.
from main import app # Imports the real FastAPI application, including its routers and routes.
from routers.todos import get_db, get_current_user # Imports the exact dependency functions used by the Todo routes. The dependency overrides must use these same function objects.
from fastapi.testclient import TestClient # TestClient sends simulated HTTP requests to the FastAPI app.
from fastapi import status # status provides named constants such as status.HTTP_200_OK
import pytest
from models import Todos

SQL_ALCHEMY_DATABASE_URL = "sqlite:///./testdb.db" # making a test database

engine = create_engine(
    SQL_ALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass = StaticPool
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush = False, bind = engine)

Base.metadata.create_all(bind=engine) # Creates tables represented by SQLAlchemy models using Base.metadata. It creates missing tables but does not update an existing table schema.

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# NOTE:
# This replaces the real get_db() dependency during tests.
# It:
# Creates a test database session.
# yields it to the endpoint.
# Closes it after the request finishes.


def override_get_current_user():
    return {"username": "codingwithvinaytest", "id": 1, "user_role": "admin"}

# NOTE:
# This replaces JWT authentication for tests.
# Instead of checking an Authorization header, decoding a JWT, or querying a real user, FastAPI supplies this fake authenticated-user dictionary.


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

client = TestClient(app)

# Earlier we only had empty todo, now we are making a todo, will put it in db, test it and remove it. that's how we achieve unit testing. we are testing individual things separately.

@pytest.fixture
def existing_todo():
    # todo = Todos(
    #     title="Learn to code!",
    #     description="Need to learn everyday!",
    #     priority=5,
    #     complete=False,
    #     owner_id=1
    # )

    db = TestingSessionLocal()
    try:
        todo = Todos(
            title="Learn to code!",
            description="Need to learn everyday!",
            priority=5,
            complete=False,
            owner_id=1
        )
        db.add(todo)
        db.commit()
        yield todo
    finally:
        db.close()
        # Cleanup
        with engine.connect() as connection:
            connection.execute(text("DELETE FROM todos;"))
            connection.commit()

    # SHORT NOTE FOR YIELD:
    # the yield keyword is used to turn a regular function into a generator, allowing it to produce a sequence of values lazily (one at a time) rather than computing and returning them all at once.
    # How yield Works vs. return
    # return: Terminates a function completely, sends back a single value (or a whole collection), and wipes out the function's local variables.
    # yield: Pauses the function, sends a value back to the caller, and saves the function's exact state (local variables and current line of execution). When the next value is requested, the function resumes right where it left off.
    # NOTE: yield is used to separate setup code (before yield) from teardown/cleanup code (after yield) when creating custom with statements.

    # engine.connect() opens a SQLAlchemy database connection.
    # with ... as connection: closes that connection automatically at the end.
    # text(...) creates a SQLAlchemy textual SQL expression for the raw SQL.
    # execute(...) runs DELETE FROM todos;.
    # This deletes all rows from the todos table.
    # Committing is important for SQLAlchemy 2.x: connection execution does not necessarily make the DELETE permanent until the transaction is committed.


    # THE FLOW OF THE FUNCTION:
    # Runs setup before yield.
    # Provides todo to test_read_all_authenticated(test_todo).
    # Pauses fixture execution at yield.
    # Runs the test.
    # Resumes after yield to run cleanup.

def test_read_all_authenticated(existing_todo):
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    # assert response.json() == [] # it has to be empty since we haven't added any todos yet.
    # If testdb.db already contains todos, this will fail or not reflect a fresh test database.
    assert response.json() == [{"complete": False, "title": "Learn to code!", "description": "Need to learn everyday!", "priority": 5, "id": 1, "owner_id": 1}] # we are assuming that id will be one for newly created todo, if we don't delete the todo then this will break since id would be something different.

def test_read_one_authenticated(existing_todo):
    response = client.get("/todo/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"complete": False, "title": "Learn to code!", "description": "Need to learn everyday!", "priority": 5, "id": 1, "owner_id": 1} # instead of list it will be a single object.

def test_read_one_authenticated_not_found():
    response = client.get("/todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail" : "Todo not found"}


def test_create_todo(existing_todo):
    request_data = {
        "title": "New Todo!",
        "description": "New todo description",
        "priority": 5,
        "complete": False
    }

    response = client.post("/todo/", json=request_data)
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

    response = client.put("/todo/1", json=request_data_update)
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

    response = client.put("/todo/999", json=request_data_update)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}


def test_delete_todo(existing_todo):
    response = client.delete("/todo/1")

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
    response = client.delete("/todo/999")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail" : "Todo not found"}