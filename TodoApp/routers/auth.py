from fastapi import APIRouter # APIRouter will help us to route from main to auth
from pydantic import BaseModel, Field
from models import Users
from passlib.context import CryptContext # for encrypting and hashing passwords

# app = FastAPI() # Here we are creating a different instance of fastAPI but this is not feasible, we won't be able to access our todo endpoints if we run this one and if we run todo instance then won't be able to access auth endpoints.
# To handle this thing we will use APIRouter which is a class that allows us to create a router for our endpoints. We will create a router for our auth endpoints and then we will include this router in our main app instance. (routing basically)

# Instead of doing app = FastAPI() we'll use APIRouter

router = APIRouter() # This is a class that allows us to create a router for our endpoints.

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
# schemes=["bcrypt"] — use bcrypt when hashing passwords.
# deprecated="auto" — automatically mark older schemes as deprecated if you later add newer schemes.

# Adding pydantic class to do validation while creating new user.
class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    role: str

    # We have left ID since it will be handled by alchemy and also the "active" thing is true by default.

@router.post("/auth")
async def create_user(create_user_request: CreateUserRequest):
    create_user_model = Users(
        username = create_user_request.username,
        email = create_user_request.email,
        first_name = create_user_request.first_name,
        last_name = create_user_request.last_name,
        hashed_password = bcrypt_context.hash(create_user_request.password),
        role = create_user_request.role,
        is_active = True
    )

    return create_user_model

    # Here we couldn't simply use model.dump since our Users model has hashed_password and in pydantic it's password. hence done in this way.
