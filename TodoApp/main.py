# This is the main file having fastapi instance and db creation and stuff. endpoints are shifted to auth and todos files.
from fastapi import FastAPI, Request, status # Request is used to get the request object in the endpoint function. It is used to get the request data like headers, cookies, etc.
import models
from database import engine
from routers import auth, todos, admin, users
from fastapi.templating import Jinja2Templates # Jinja2 let's us use html files, DOM kind of thing in python.
# NOTE: Jinja2 is used to build HTML pages directly on the server rather than sending raw JSON data to a separate frontend
from fastapi.responses import RedirectResponse

from fastapi.staticfiles import StaticFiles # StaticFiles is used to serve static files like css, js, images, etc. It is used to serve static files from the "static" directory.

app = FastAPI()

models.Base.metadata.create_all(bind=engine) # this will create the table in database using database engine and models. The create_all method is used to create all the tables in the database that are defined in the models. The bind parameter is used to bind the database engine to the models.
# NOTE: This will only run when todos.db doesn't exist, if it's there it wont execute. hence if we make additions to our model then it won't run automatically since db file is already there.

# After running main file till here, todos.db will be created (uvicorn main:app --reload)

# templates = Jinja2Templates(directory="templates") # where our html files gonna live. since TodoApp is our working directory, we have kept just "templates", if root directory is considered then it should be "TodoApp/templates" (this is also not required now since we arent using templating here anymore.)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def test(request: Request):
    # return templates.TemplateResponse(request=request, name="home.html", context={}) # this was for stat now it's not required since we will be directing user to todos page if he has the cookie, if not then he will be on login page automatically.

    return RedirectResponse(url="/todos/todo-page", status_code=status.HTTP_302_FOUND)

# NOTE:
# Think of a normal browser request:
# Browser → GET /?name=Vinay → FastAPI route → HTML response
# FastAPI creates a Request object from that incoming call:
# request.method == "GET"
# request.url.path == "/"
# request.query_params["name"] == "Vinay" (if present)
# request.headers contains request headers
# request.cookies contains cookies


"""
You don’t need to pass Request explicitly in every route; FastAPI only injects it if the endpoint declares it.

Routes are Python functions, and FastAPI examines their parameters:

Path/query/body parameters are read from the request.
Request gives the whole incoming request object.
If the route does not declare Request, FastAPI does not pass it; the route simply doesn’t receive that object.

For example:
@app.get("/todos")
def get_todos(db: db_dependency):
    ...

The route can work without Request because it only needs db.

Declare it only when needed:
@app.get("/page")
def page(request: Request):
    print(request.method)
    print(request.url.path)

Or use it for:

cookies
headers
query parameters not separately declared
client IP
request-aware templates
custom middleware/context
Many endpoints use only specific information:
@app.get("/todos")
def get_todos(todo_id: int, db: db_dependency):

Then todo_id and db are enough, so adding Request would be unnecessary.

With templates:

TemplateResponse needs the Request object in the API you’re using.
If the template does not need request data, a route can still use manually rendering/HTMLResponse or can be adapted to a version/signature that does not require it.
A route may use TemplateResponse and not otherwise inspect request.method, etc.
"""


@app.get("/healthy")
def health_check():
    return {"status": "Healthy"}

app.include_router(auth.router) # This is how we include the router in our main app instance.
app.include_router(todos.router)
app.include_router(admin.router)
app.include_router(users.router)