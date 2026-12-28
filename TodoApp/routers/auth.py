from fastapi import APIRouter, Depends, HTTPException, Request # APIRouter will help us to route from main to auth
from pydantic import BaseModel, Field
from models import Users
from passlib.context import CryptContext # for encrypting and hashing passwords
from database import sessionLocal
from sqlalchemy.orm import Session
from typing import Annotated
from starlette import status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from datetime import timedelta, datetime, timezone
import os
from dotenv import load_dotenv
from fastapi.templating import Jinja2Templates

# app = FastAPI() # Here we are creating a different instance of fastAPI but this is not feasible, we won't be able to access our todo endpoints if we run this one and if we run todo instance then won't be able to access auth endpoints.
# To handle this thing we will use APIRouter which is a class that allows us to create a router for our endpoints. We will create a router for our auth endpoints and then we will include this router in our main app instance. (routing basically)

# Instead of doing app = FastAPI() we'll use APIRouter

router = APIRouter(
    prefix='/auth', # the endpoints gonna have /auth as prefix, hence the "/auth" endpoint below is "/" now
    tags=['auth'] # gonna show this on swagger UI (organising the endpoints)
) # This is a class that allows us to create a router for our endpoints.

# JWT needs a secret and algorithm

load_dotenv()
SECRET_KEY = os.getenv("JWT_SECRET_KEY") # This is a random string that is used to sign the JWT. It should be kept secret and should be at least 32 bytes long. This one is generated using `openssl rand -hex 32` which is a command that generates a random string of 32 bytes in hexadecimal format.
ALGORITHM = "HS256"

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
# schemes=["bcrypt"] — use bcrypt when hashing passwords.
# deprecated="auto" — automatically mark older schemes as deprecated if you later add newer schemes.

oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token')

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

# NOTE: The code before finally is executed before the response and finally is executed after the response has been delivered.
# This thing makes fastAPI fast and safe since it only opens a db connection when required and closes as soon as the purpose is served.

db_dependency = Annotated[Session, Depends(get_db)]

# Adding pydantic class to do validation while creating new user.
class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    role: str
    phone_number: str

    # We have left ID since it will be handled by alchemy and also the "active" thing is true by default.

class Token(BaseModel):
    access_token: str
    token_type: str



templates = Jinja2Templates(directory="templates")

#### UNDERSTAND ABOUT FLOW AND FRONTEND BACKEND ####

# Browser
#   |
#   | GET /todos/todo-page
#   v
# FastAPI page route
#   -> renders Jinja HTML
#   |
#   | HTML + static CSS/JS
#   v
# Browser JavaScript
#   | fetch()/POST/PUT/DELETE
#   v
# FastAPI API routes
#   -> authentication
#   -> validation
#   -> database
#   -> JSON/status response


# The frontend and backend “work differently” mainly in their response format:

# Page routes generally return HTML.
# API routes generally return JSON or 204/200/error responses.
# Both run FastAPI/Python code and can use the same database, authentication, and business rules.
# This is server-rendered/full-stack FastAPI:

# FastAPI serves templates and static files.
# Jinja renders HTML on the server.
# JavaScript enhances the page and calls JSON APIs.

# The alternative is a separate frontend:
# React/Vue/another app  -> HTTP/JSON -> FastAPI API

# In that architecture, FastAPI usually does not need page-rendering routes; it primarily provides API endpoints, while the frontend framework serves/renders the UI.

# For your current application, I would not automatically move the same operation into both a page route and API route unless both are needed:

# /auth/login-page: serves HTML.
# /auth/token: performs login and returns a token.
# /todos/todo-page: serves the Todo HTML page.
# /todos/todo: returns/manages Todo JSON.



### Pages ###
# NOTE: Page/UI routes return HTML for the browser.

# Browser GET /auth/login-page
# -> FastAPI renders login.html
# -> Browser receives HTML
@router.get("/login-page")
def render_login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={})


@router.get("/register-page")
def render_register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html", context={})


### Endpoints ###
# NOTE: API/data routes return JSON or status codes for data operations.
def authenticate_user(username: str, password: str, db):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user


def create_access_token(username: str, user_id: int, user_role: str, expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id, 'role': user_role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires}) # adding the expiration claim to the payload.
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get('sub')
        user_id: int = payload.get('id')
        user_role: str = payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate user")
        return {'username': username, 'id': user_id, 'user_role': user_role}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate user")


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(db: db_dependency, create_user_request: CreateUserRequest):
    create_user_model = Users(
        username = create_user_request.username,
        email = create_user_request.email,
        first_name = create_user_request.first_name,
        last_name = create_user_request.last_name,
        hashed_password = bcrypt_context.hash(create_user_request.password),
        role = create_user_request.role,
        is_active = True,
        phone_number = create_user_request.phone_number
    )

    db.add(create_user_model)
    db.commit()

    # Here we couldn't simply use model.dump since our Users model has hashed_password and in pydantic it's password. hence done in this way.


# User authentication part, where user will fill the details and he'll be checked.
# OAuth2PasswordRequestForm parses the login request as application/x-www-form-urlencoded data and provides fields such as username and password. FastAPI uses it to show a login form in Swagger UI, so we can test authentication without building a frontend.
# Depends() tells FastAPI to create and inject the OAuth2PasswordRequestForm dependency automatically. It has no argument because OAuth2PasswordRequestForm itself is the callable dependency.

# In the authentication part, we have to return the JWT if the user is authenticated else return failed authentication.
@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate user")

    # return the token if user is authenticated.
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=20))
    return {"access_token": token, "token_type": "bearer"}