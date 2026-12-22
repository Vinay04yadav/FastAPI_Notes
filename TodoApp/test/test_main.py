from fastapi.testclient import TestClient
import main
from fastapi import status

# TestClient lets the test send HTTP requests to the FastAPI app without
# starting an external server or typing a URL into a browser.
# Pass the FastAPI app instance that should handle the simulated requests.
client = TestClient(main.app)


def test_return_health_check():
    # Send a simulated GET request to /healthy using the ASGI app passed above.
    # No host or server needs to be started; client.get() returns a response
    # object containing status, headers, and the response body.
    response = client.get("/healthy")

    # Verify that the endpoint returned HTTP 200 OK.
    assert response.status_code == status.HTTP_200_OK

    # Parse the JSON response body and verify its exact dictionary value.
    assert response.json() == {"status": "Healthy"}