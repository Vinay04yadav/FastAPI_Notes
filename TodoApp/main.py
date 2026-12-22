# This is the main file having fastapi instance and db creation and stuff. endpoints are shifted to auth and todos files.
from fastapi import FastAPI
import models
from database import engine
from routers import auth, todos, admin, users


app = FastAPI()

models.Base.metadata.create_all(bind=engine) # this will create the table in database using database engine and models. The create_all method is used to create all the tables in the database that are defined in the models. The bind parameter is used to bind the database engine to the models.
# NOTE: This will only run when todos.db doesn't exist, if it's there it wont execute. hence if we make additions to our model then it won't run automatically since db file is already there.

# After running main file till here, todos.db will be created (uvicorn main:app --reload)

@app.get("/healthy")
def health_check():
    return {"status": "Healthy"}

app.include_router(auth.router) # This is how we include the router in our main app instance.
app.include_router(todos.router)
app.include_router(admin.router)
app.include_router(users.router)