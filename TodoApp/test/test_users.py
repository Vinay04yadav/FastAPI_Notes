from .utils import *
from fastapi import status
from routers.users import get_current_user, get_db


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_return_user(existing_user):
    response = client.get("/users/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == "VinayYadav"
    assert response.json()["email"] == "vinay@mail.com"
    assert response.json()["first_name"] == "Vinay"
    assert response.json()["last_name"] == "Yadav"
    assert response.json()["role"] == "admin"
    assert response.json()["phone_number"] == "9876543210"

    # we are not checking for password because it is hashed and we don't want to expose it in the response.


def test_change_password_success(existing_user):
    response = client.put("/users/password", json={"password": "testpassword", "new_password": "newtestpassword"})

    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    try:
        model = db.query(Users).filter(Users.id == 1).first()
        assert model is not None
        assert bcrypt_context.verify("newtestpassword", model.hashed_password)
    finally:
        db.close()


def test_change_password_invalid_current_password(existing_user):
    response = client.put("/users/password", json={"password": "wrongpassword", "new_password": "newtestpassword"})

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {"detail": "Error on password change"}


def test_change_phone_number_test(existing_user):
    response = client.put("/users/phonenumber/1111111111")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    try:
        model = db.query(Users).filter(Users.id == 1).first()
        assert model is not None
        assert model.phone_number == "1111111111"
    finally:
        db.close()