from .utils import *
from routers.admin import get_db, get_current_user #it has to be from routers.admin because every file in routers has their get_db and get_current_user functions, we need the admin's functions here so that we override the correct ones.
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_admin_read_all_authenticated(existing_todo):
    response = client.get("/admin/todo")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{"complete": False, "title": "Learn to code!", "description": "Need to learn everyday!", "id": 1, "priority": 5, "owner_id": 1}]

    # When /admin/todo runs:
    # if user is None or user.get("user_role") != "admin":
    #     raise HTTPException(status_code=401, ...)
    # The fake user has "admin", so the condition is false and the endpoint continues. The response assertions then verify status 200 and the Todo list.
    # However, this test only proves:
    # An authenticated fake user whose returned role is "admin" can access /admin/todo.


# ========================================== Here is how we could have done this admin thing more professionally (checking for admin and user role both (admin authenticated and not authenticated)) ==========================================================

# import pytest
# from fastapi import status
# from .utils import *

# from routers.admin import get_db, get_current_user

# app.dependency_overrides[get_db] = override_get_db


# @pytest.fixture
# def current_user_role(request):
#     role = request.param

#     def override_current_user():
#         return {
#             "username": "test-user",
#             "id": 1,
#             "user_role": role,
#         }

#     app.dependency_overrides[get_current_user] = override_current_user
#     yield
#     app.dependency_overrides[get_current_user] = override_get_current_user


# Then parameterize each test:

# @pytest.mark.parametrize("current_user_role", ["admin"], indirect=True)
# def test_admin_read_all_authenticated(existing_todo, current_user_role):
#     response = client.get("/admin/todo")

#     assert response.status_code == status.HTTP_200_OK
#     assert response.json() == [
#         {
#             "complete": False,
#             "title": "Learn to code!",
#             "description": "Need to learn everyday!",
#             "id": 1,
#             "priority": 5,
#             "owner_id": 1,
#         }
#     ]


# @pytest.mark.parametrize("current_user_role", ["user"], indirect=True)
# def test_admin_read_all_rejects_non_admin(existing_todo, current_user_role):
#     response = client.get("/admin/todo")

#     assert response.status_code == status.HTTP_401_UNAUTHORIZED
#     assert response.json() == {"detail": "Authentication Failed"}

# The fixture’s yield pauses during the test. After the test finishes, it restores the default override from utils.py.


# ==============================================================================================================================

def test_admin_delete_todo(existing_todo):
    response = client.delete("/admin/todo/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()

    assert model is None


def test_admin_delete_todo_not_found(existing_todo):
    response = client.delete("/admin/todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}