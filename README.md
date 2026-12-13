# Personal Finance Dashboard

Personal Finance Dashboard is a full-stack application for importing and organizing personal financial data. The backend processes CSV transactions and stores them in a database, while the frontend presents the data in a clear, structured interface.

## Current Status

🚧 **Work in progress**

- CSV transaction import is currently supported for Trade Republic.
- The backend is built with FastAPI and SQLite.
- The frontend uses React, TypeScript, and Vite. Dashboard views and frontend-to-backend integration are under development.
- User registration, email verification, and sign-in are implemented.
- JWT access tokens are issued after a successful sign-in. Validating access tokens and using them to protect endpoints are not implemented yet.
- The application currently runs locally.

The project is intended to support additional financial providers as development progresses.

## Authentication

Users register with a username, email address, and password. The backend stores a password hash and creates a one-time email verification token. Only the token's hash is stored in the database; the raw token is sent to the user's email address in a verification link.

The link opens the frontend's `/verify-email` page. The frontend sends the token to the backend for verification. Verification tokens expire after 30 minutes and can only be used once. After successful verification, the token hash and expiration time are cleared from the user's record, and the account's email address is marked as verified.

Users can sign in with their username and password after verifying their email address. On successful sign-in, the backend returns a JWT access token signed with HS256. The token contains the user's ID in the `sub` claim and an expiration time in the `exp` claim. Access-token validation and its use for protecting endpoints are still under development.
