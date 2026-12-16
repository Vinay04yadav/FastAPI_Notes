# JWT Notes

- JWT stands for JSON Web Token.
- JWT is one of the most popular bearer tokens and authorization protocols used with APIs.
- JWT is a self-contained way to securely transmit data between two parties using a JSON object.
- A JWT can be trusted because it is digitally signed, allowing the server to determine whether the token has been changed.
- JWT is an authorization method that allows the client and server to maintain a relationship without requiring the user to log in again for every request. It is not an authentication method like Basic or Digest authentication.

## What a JWT contains

A JWT consists of three Base64URL-encoded parts separated by dots:

```text
header.payload.signature
```

- **Header:** Contains the signing algorithm and token type.
- **Payload:** Contains claims such as the user ID, username, roles, issued-at time, and expiration time.
- **Signature:** Proves that the header and payload have not been changed after the token was created.

The payload is encoded, not encrypted. Anyone who receives a JWT can decode its payload, so sensitive information should not be stored in it.

## Step 1: User submits login credentials

The client sends the username and password to the login endpoint, usually through an OAuth2 password form:

```text
POST /token
Content-Type: application/x-www-form-urlencoded

username=vinay&password=secret
```

The server receives the form data and extracts the username and password.

## Step 2: Server validates the credentials

The server:

1. Searches the database for the username.
2. Retrieves the user's stored hashed password.
3. Uses a password verification function to compare the submitted password with the stored hash.
4. Rejects the request if the username does not exist or the password is incorrect.

The server should never compare or store the user's plain-text password.

## Step 3: Server creates the JWT

After successful authentication, the server creates a JWT containing the information needed for authorization. A typical payload might include:

```json
{
  "sub": "user-id",
  "username": "vinay",
  "role": "user",
  "iat": 1760000000,
  "exp": 1760003600
}
```

The server signs the token using a secret key or a private key. The signature prevents a client from changing the claims without invalidating the token.

The server then returns the token to the client:

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

## Step 4: Client stores the JWT

The client stores the access token securely. In a browser application, this may involve secure cookies or another storage method that protects the token from cross-site scripting.

The client sends the token with later requests in the `Authorization` header:

```text
Authorization: Bearer <jwt>
```

## Step 5: Server receives a protected request

When the client requests a protected endpoint, the server:

1. Reads the `Authorization` header.
2. Checks that it starts with `Bearer`.
3. Extracts the JWT from the header.
4. Verifies the token signature.
5. Checks the token's expiration and other claims.
6. Extracts the user identity and permissions from the payload.

If the token is missing, malformed, expired, or signed incorrectly, the server rejects the request with an authentication error, usually `401 Unauthorized`.

## Step 6: Server authorizes the request

Authentication proves who the user is. Authorization decides what that user is allowed to do.

The server may inspect claims such as:

```json
{
  "sub": "user-id",
  "role": "admin"
}
```

For example, a user role can determine whether the request can:

- Read their own todos.
- Update a todo they own.
- Delete a todo.
- Access an admin-only endpoint.

If the user is authenticated but does not have permission, the server returns `403 Forbidden`.

## Step 7: Server returns the response

After authentication and authorization succeed, the server processes the request and returns the normal response. The client does not need to send its username and password again.

## Complete request flow

```text
Client                         Server
  |                              |
  | POST /token                  |
  | username + password          |
  |----------------------------->|
  |                              | Validate credentials
  |                              | Create and sign JWT
  |<-----------------------------|
  | Return access token          |
  |                              |
  | GET /todos                   |
  | Authorization: Bearer JWT    |
  |----------------------------->|
  |                              | Verify signature
  |                              | Check expiration
  |                              | Read user/role claims
  |                              | Check authorization
  |<-----------------------------|
  | Return protected response    |
```

## Simple login flow

1. The user logs in with their username and password.
2. The server verifies the credentials and creates an access token and a refresh token.
3. The access token expires after a short time, such as 10 minutes.
4. While the user is using the website, the client sends the refresh token to the server when the access token expires.
5. The server verifies the refresh token and creates a new access token.
6. The user continues using the website without noticing the token renewal.
7. When the user closes the browser and opens the website again later, the browser uses the stored refresh token or session cookie.
8. If the refresh token or session is still valid, the server creates a new access token and keeps the user logged in.
9. If the refresh token or session has expired or been revoked, the user must log in again.

The browser stores the refresh token or session, while the access token is used for authorized API requests. The access token is not automatically renewed by itself; it must be replaced using the refresh token.

## Why JWT helps

- The server does not need to store a session for every authenticated request.
- The token contains the identity and authorization claims needed by the server.
- The signature prevents clients from changing the token's claims.
- The client does not need to resend its password for every request.
- Expiration limits how long a stolen token remains usable.

## Important security considerations

- Keep the signing secret or private key secure.
- Use a short access-token expiration time.
- Never place passwords or other sensitive information in the payload.
- Use HTTPS so tokens cannot be intercepted.
- Validate the signature, expiration, issuer, and audience.
- Implement token revocation or refresh-token rotation when logout or immediate revocation is required.
- A JWT is signed, but it is not encrypted by default; its payload can be decoded by anyone who has the token.

## Check online

- you can check demo JWT on https://jwt.io
