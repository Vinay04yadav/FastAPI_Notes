# To be able to create or connect to our database, we need SQL Alchemy. It establishes the connection between database and fastapi application.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker # sessionmaker is a function that creates a new session factory. A session factory is a class that can be used to create new sessions. A session is a temporary connection to the database that allows us to perform operations on the database.
from sqlalchemy.ext.declarative import declarative_base
from dotenv import load_dotenv
import os
from urllib.parse import quote_plus # quote_plus() from urllib.parse converts text into URL-safe percent-encoded text

# Eg: quote_plus("p@ss/word")  # p%40ss%2Fword

load_dotenv()
postgres_pass = quote_plus(os.getenv("POSTGRES_PASSWORD"))

# 1. give a URL
SQLALCHEMY_DATABASE_URL = f'postgresql+psycopg2://postgres:{postgres_pass}@localhost/TodoApplicationDatabase' # for now we are using sqlite, this url is going to be used to be able to create a location of this database on our fastAPI application. This db has two tables one for users and one for todos.

# 2. create a database engine
# a database engine is something that we can use to be able to open up a connection and be able to use our database.

engine = create_engine(SQLALCHEMY_DATABASE_URL) # create_engine is a function that takes in a URL and returns a database engine. The connect_args parameter is used to pass additional arguments to the database engine. In this case, we are passing check_same_thread=False because SQLite does not allow multiple threads to access the same database connection.

# Few other connect_args that we have are 
# {'timeout': 30} - sets the timeout for the database connection
# {'pool_size': 10} - sets the size of the connection pool

# 3. create session
sessionLocal = sessionmaker(autocommit = False, autoflush = False, bind = engine) # The autocommit parameter is set to False because we want to manually commit our changes to the database. The autoflush parameter is set to False because we want to manually flush our changes to the database. The bind parameter is set to the database engine that we created earlier.

# 4. create a base class
Base = declarative_base() # The declarative_base function is used to create a base class, this base class is going to be used to create our models. A model is a class that represents a table in the database. The declarative_base function returns a new base class that we can use to create our models.

