from fastapi import APIRouter # APIRouter will help us to route from main to auth

# app = FastAPI() # Here we are creating a different instance of fastAPI but this is not feasible, we won't be able to access our todo endpoints if we run this one and if we run todo instance then won't be able to access auth endpoints.
# To handle this thing we will use APIRouter which is a class that allows us to create a router for our endpoints. We will create a router for our auth endpoints and then we will include this router in our main app instance. (routing basically)

# Instead of doing app = FastAPI() we'll use APIRouter

router = APIRouter() # This is a class that allows us to create a router for our endpoints.

@router.get("/auth/")
async def get_user():
    return {"User": "Authenticated"}