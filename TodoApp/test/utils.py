# The part of code that is re-usable is kept in utils.

from sqlalchemy import create_engine, text # Imports SQLAlchemy’s function for creating a database engine/connection.
from sqlalchemy.pool import StaticPool # Imports StaticPool, which keeps one in-memory-style shared connection for the SQLite test engine. It is useful with SQLite’s multiple connection/thread behavior.
from sqlalchemy.orm import sessionmaker # Imports sessionmaker, which creates the factory for SQLAlchemy Session objects.
from database import Base # Imports the SQLAlchemy declarative base used by models.py. SQLAlchemy uses Base.metadata to know which mapped tables/models should be created.
from main import app # Imports the real FastAPI application, including its routers and routes.
from fastapi.testclient import TestClient # TestClient sends simulated HTTP requests to the FastAPI app.
import pytest
from models import Todos, Users
from routers.auth import bcrypt_context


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



@pytest.fixture
def existing_user():

    db = TestingSessionLocal()

    try:
        user = Users(
            username="VinayYadav",
            email="vinay@mail.com",
            hashed_password=bcrypt_context.hash("testpassword"),
            first_name="Vinay",
            last_name="Yadav",
            role="admin",
            phone_number="9876543210"
        )
        db.add(user)
        db.commit()
        yield user
    finally:
        db.close()
        # cleanup
        with engine.connect() as connection:
            connection.execute(text("DELETE FROM users;"))
            connection.commit()