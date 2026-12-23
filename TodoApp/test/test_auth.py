from .utils import *
from fastapi import status
from routers.auth import get_db, authenticate_user, create_access_token, SECRET_KEY, ALGORITHM, get_current_user
from jose import jwt
from datetime import timedelta
import pytest # to use pytest asyncio (to test async await fns, we need this)
from fastapi import HTTPException

app.dependency_overrides[get_db] = override_get_db

def test_authenticate_user(existing_user):
    db = TestingSessionLocal()

    authenticated_user = authenticate_user(existing_user.username, "testpassword", db)
    assert authenticated_user is not None
    assert authenticated_user.username == existing_user.username
    assert bcrypt_context.verify("testpassword", authenticated_user.hashed_password)

    non_existent_user = authenticate_user("wrong_username", "testpassword", db)
    assert non_existent_user is False

    wrong_password_user = authenticate_user(existing_user.username, "wrongpassword", db)
    assert wrong_password_user is False


def test_create_access_token():
    username = "testuser"
    user_id = 1
    role = "user"
    expires_delta = timedelta(days=1)

    # create_access_token() returns a JWT string. Here, "token" means the
    # signed access token that will be sent by the client as a bearer credential.
    token = create_access_token(username, user_id, role, expires_delta)

    # Decode the token for test assertions. In this test, options disables
    # signature verification so the payload claims can be inspected directly;
    # production/current-user validation should verify the signature.
    decode_token = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"verify_signature": False})

    assert decode_token["sub"] == username
    assert decode_token["id"] == user_id
    assert decode_token["role"] == role

@pytest.mark.asyncio
async def test_get_current_user_valid_token(): # we are testing an async fn, hence it has to be async too.
    encode = {"sub": "testuser", "id": 1, "role": "admin"}
    # This "token" is the JWT string produced from encode. get_current_user()
    # receives the token string through its token parameter, then decodes it
    # and extracts the identity claims used by protected endpoints.
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

    user = await get_current_user(token=token)
    assert user == {"username": "testuser", "id": 1, "user_role": "admin"}


@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
    encode = {"role": "user"}
    # "token" again means the encoded JWT string. This token is deliberately
    # missing sub and id, so get_current_user() should reject it as invalid.
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

    with pytest.raises(HTTPException) as excinfo:
        await get_current_user(token=token)

    assert excinfo.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert excinfo.value.detail == "Could not validate user"