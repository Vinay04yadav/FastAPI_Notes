# The file replaces real FastAPI dependencies with test versions, so the test can use an isolated database and an authenticated fake user.

from sqlalchemy import create_engine # Imports SQLAlchemy’s function for creating a database engine/connection.
from sqlalchemy.pool import StaticPool # Imports StaticPool, which keeps one in-memory-style shared connection for the SQLite test engine. It is useful with SQLite’s multiple connection/thread behavior.
from sqlalchemy.orm import sessionmaker # Imports sessionmaker, which creates the factory for SQLAlchemy Session objects.
from database import Base # Imports the SQLAlchemy declarative base used by models.py. SQLAlchemy uses Base.metadata to know which mapped tables/models should be created.
from main import app # Imports the real FastAPI application, including its routers and routes.
from routers.todos import get_db, get_current_user # Imports the exact dependency functions used by the Todo routes. The dependency overrides must use these same function objects.
from fastapi.testclient import TestClient # TestClient sends simulated HTTP requests to the FastAPI app.
from fastapi import status # status provides named constants such as status.HTTP_200_OK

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

def test_read_all_authenticated():
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [] # it has to be empty since we haven't added any todos yet.
    # If testdb.db already contains todos, this will fail or not reflect a fresh test database.