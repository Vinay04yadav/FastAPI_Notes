# Status Codes

An HTTP Status Code is used to help the Client (the user or system submitting data to the server) to understand what happened on the server side application.

Status Codes are international standards on how a Client/Server should handle the result of a request.

It allows everyone who sends a request to know if their submission was successful or not.

## Status Codes:

- 1xx -> Information Response: Request Processing.
- 2xx -> Success: Request Successfully complete.
- 3xx -> Redirection: Further action must be complete.
- 4xx -> Client Errors: An error was caused by the client.
- 5xx -> Server Errors: An error occured on the server.

## A bit more about 2xx, 4xx, 5xx status codes:

### 2xx Successful Status Codes:

- 200: OK -> Standard Response for a successful request. Commonly used for successful GET requests when data is being returned.
- 201: Created -> The request has been successful, creating a new resource. Used when a POST creates an entity.
- 204: No Content -> The request has been successful, did not create an entity nor return anything. Commonly used with PUT requests.

### 4xx Client Errors Status Codes:

- 400: Bad Request -> Cannot process request due to client error. Commonly used for invalid request methods.
- 401: Unauthorized -> Client does not have valid authentication for target resource.
- 404: Not Found -> The client's requested resource cannot be found
- 422: Unprocessable Entity -> Semantic Errors in Client Request.

### 5xx Server Status Codes:

- 500: Internal Server Error -> Generic Error Message, when an unexpected issue on the server happened.
