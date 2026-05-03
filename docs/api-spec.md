# API Specifications

**Version:** 1.0.0

REST API for Vibe Codebase — covers authentication, user management, groups, permissions, and workspaces. Auth uses JWT-based tokens.

---

## Servers

| Environment | URL |
|---|---|
| Production | `https://api.example.com` |
| Development | `http://localhost:8020` |

---

## Authentication

All protected endpoints use **Bearer Token (JWT)**.

```
Authorization: Bearer <token>
```

| Security Scheme | Description |
|---|---|
| `JWTBearer` | Standard JWT for protected endpoints |
| `JWTRefresh` | JWT refresh for token refresh & validate |

> Tokens are also stored in HttpOnly cookies (`token`, `refresh_token`) as a fallback.

---

## Response Format

### Success Response

```json
{
  "metaData": {
    "pagination": {
      "size": 10,
      "totalElements": 100,
      "totalPages": 10,
      "scrollId": ""
    },
    "status": true,
    "executionTime": 12,
    "responseCode": 200,
    "message": "Success"
  },
  "data": {},
  "additionalInfo": {},
  "copyright": "string"
}
```

### Error Response

```json
{
  "metaData": {
    "pagination": { "size": 0, "totalElements": 0, "totalPages": 0, "scrollId": "" },
    "status": false,
    "executionTime": 5,
    "responseCode": 400,
    "message": "Error description"
  },
  "data": null,
  "additionalInfo": {},
  "copyright": "string"
}
```

> `metaData.pagination` is only present on `get-all` (paginated) endpoints.

---

## Pagination & Filter Standard (FindDTO)

All `get-all` endpoints use `FindDTO` as the request body:

```json
{
  "search": "string",
  "search_by": [],
  "operator": "AND | OR",
  "orderBy": "createdAt",
  "order": "desc",
  "page": 1,
  "size": 10,
  "searchIgnoreSpecial": false,
  "workspaceId": "string",
  "organizationId": "string",
  "filters": []
}
```

---

## Endpoints

### Monitoring

#### `GET /monitoring/threadpool`

Monitoring threadpool status.

**Response `200`**

```json
{
  "max_workers": 10,
  "current_threads": 10,
  "active_threads_estimate": 5,
  "queue_size_best_effort": 0
}
```

---

### Auth

#### `POST /auth/login`

Login and obtain access token + refresh token. Tokens are stored in HttpOnly cookies.

**Request Body** — `AuthDTO`

| Field | Type | Required | Description |
|---|---|---|---|
| `email` | string | yes | User email |
| `password` | string | yes | User password |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 12, "responseCode": 200, "message": "Success" },
  "data": {
    "user": {
      "id": "string",
      "fullname": "string",
      "username": "string",
      "email": "string",
      "phone": "string",
      "image": "string",
      "permissionId": "string",
      "workspaceId": "string",
      "groupId": "string",
      "status": "string",
      "additional": {}
    },
    "auth": {
      "token": "string",
      "refresh_token": "string",
      "expire": 1234567890,
      "multiLogin": false
    }
  }
}
```

> `auth` is not returned in the response body — it is moved to HttpOnly cookies (`token`, `refresh_token`).

**Responses**

| Status | Description |
|---|---|
| `200` | Login successful |
| `400` | Login failed |
| `403` | Account expired, deleted, or blocked |

---

#### `POST /auth/register`

Register a new account. Sends an OTP to the email.

**Request Body** — `RegisterDTO`

| Field | Type | Required | Description |
|---|---|---|---|
| `username` | string | yes | Unique username |
| `email` | string | yes | Valid email (will be verified for MX + deliverability) |
| `password` | string | yes | Password |
| `phone` | string | yes | Phone number |
| `fullname` | string | no | Full name |
| `workspaceId` | string | no | Workspace ID (default: personal) |
| `additional` | object | no | Additional data |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "message": "Email register sent" }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Registration successful, OTP sent |
| `400` | Invalid input or invalid email |

---

#### `POST /auth/verification`

Verify registration OTP.

**Request Body**

| Field | Type | Required |
|---|---|---|
| `otp` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "email": "string",
    "phone": "string",
    "fullname": "string",
    "status": "string"
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Verification successful, user object returned |
| `400` | Invalid OTP |

---

#### `DELETE /auth/logout` :lock:

Logout and clear tokens from cookies.

**Auth:** `JWTRefresh`

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": "Logout Success"
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Logout successful |
| `400` | Logout failed |

---

#### `GET /auth/validate` :lock:

Validate an active token.

**Auth:** `JWTRefresh`

**Query Parameters**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `full_response` | boolean | `false` | Return full user data if `true` |

**Response `200`** (default, `full_response=false`)

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "status": "active" }
}
```

**Response `200`** (`full_response=true`)

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "user": { "id": "string", "fullname": "string", "username": "string", "email": "string" },
    "auth": { "token": "string", "refresh_token": "string", "expire": 1234567890 }
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Token valid |
| `400` | Token invalid |

---

#### `GET /auth/refresh` :lock:

Refresh access token using refresh token.

**Auth:** `JWTRefresh`

**Query Parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user_id` | string | no | Target user ID |
| `organization_id` | string | no | Organization context |
| `permission_id` | string | no | Permission context |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": "Refresh Success"
}
```

> New tokens are stored in HttpOnly cookies (`token`, `refresh_token`).

**Responses**

| Status | Description |
|---|---|
| `200` | Refresh successful, new tokens in cookies |
| `400` | Refresh failed |
| `401` | Session not found or token expired > 24 hours ago |

---

#### `GET /auth/google`

Initiate Google OAuth redirect.

**Query Parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `redirect_uri` | string | yes | Redirect URI after auth |

**Response:** Redirects to Google OAuth consent screen.

---

#### `POST /auth/google/callback`

Google OAuth callback.

**Request Body** — `GoogleSSORequest`

| Field | Type | Required | Description |
|---|---|---|---|
| `code` | string | yes | Authorization code from Google |
| `redirect_uri` | string | yes | Same redirect URI as init |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 12, "responseCode": 200, "message": "Success" },
  "data": {
    "user": {
      "id": "string",
      "fullname": "string",
      "username": "string",
      "email": "string",
      "phone": "string",
      "image": "string",
      "workspaceId": "string",
      "status": "string"
    },
    "auth": {
      "token": "string",
      "refresh_token": "string",
      "expire": 1234567890,
      "multiLogin": false
    }
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Google login successful |
| `400` | Google auth failed |

---

#### `POST /auth/google/token_exchange`

Exchange a Google token.

**Request Body**

| Field | Type | Required |
|---|---|---|
| `token` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 12, "responseCode": 200, "message": "Success" },
  "data": {
    "user": { "id": "string", "fullname": "string", "username": "string", "email": "string" },
    "auth": { "token": "string", "refresh_token": "string", "expire": 1234567890 }
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Token exchange successful |
| `400` | Exchange failed |

---

#### `POST /auth/google/register`

Register a user via Google SSO.

**Request Body** — `UserDTO` (minimum: `email`, `phone`)

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "email": "string",
    "phone": "string",
    "fullname": "string",
    "status": "string"
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Google registration successful, user object returned |
| `400` | Registration failed |

---

#### `POST /auth/forgot-password/request`

Request a forgot password (sends OTP to email).

**Request Body** — `RequestChangeDTO`

| Field | Type | Required |
|---|---|---|
| `email` | string | yes |

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `setting_id` | string | no |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "message": "Email request password sent" }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | OTP sent to email |
| `400` | Invalid email or failed to send |

---

#### `POST /auth/forgot-password/verify`

Verify forgot password OTP.

**Request Body**

| Field | Type | Required |
|---|---|---|
| `otp` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "message": "OTP is Valid" }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | OTP valid |
| `400` | Invalid OTP |

---

#### `POST /auth/forgot-password/change`

Change password using OTP.

**Request Body** — `ChangePasswordOTPDTO`

| Field | Type | Required |
|---|---|---|
| `newPassword` | string | yes |
| `otp` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "email": "string",
    "phone": "string",
    "status": "string"
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Password changed successfully, user object returned |
| `400` | Failed to change password |

---

#### `POST /auth/verify-email/request`

Request email verification (sends a link to the email).

**Request Body** — `RequestChangeDTO`

| Field | Type | Required |
|---|---|---|
| `email` | string | yes |

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `setting_id` | string | no |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "message": "Email request verify email sent" }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Verification email sent |
| `400` | Failed to send |

---

#### `GET /auth/verify-email`

Verify email via token.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `token` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "email": "string",
    "phone": "string",
    "emailVerified": true,
    "status": "string"
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Email verified successfully, user object returned |
| `400` | Invalid token |

---

#### `POST /auth/2fa/generate`

Generate 2FA QR code or send OTP to email.

**Request Body** — `GenerateTwoFactorDTO`

| Field | Type | Required | Description |
|---|---|---|---|
| `email` | string | yes | User email |
| `password` | string | yes | User password |
| `type` | string | yes | `email` or `google_authenticator` |

**Response `200`** (`type: "email"`)

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "session_token": "string",
    "message": "string"
  }
}
```

**Response `200`** (`type: "google_authenticator"`)

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "session_token": "string",
    "qr_image_base64": "string",
    "secret_manual": "string",
    "message": "string"
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | QR code / OTP sent |
| `400` | Failed to generate |

---

#### `POST /auth/2fa/verify`

Verify 2FA OTP.

**Request Body** — `TwoFactorVerifyDTO`

| Field | Type | Required |
|---|---|---|
| `session_token` | string | yes |
| `otp` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 12, "responseCode": 200, "message": "Success" },
  "data": {
    "status": "true",
    "message": "Login Granted",
    "user": {
      "id": "string",
      "fullname": "string",
      "username": "string",
      "email": "string",
      "phone": "string",
      "workspaceId": "string",
      "status": "string"
    },
    "auth": {
      "token": "string",
      "refresh_token": "string",
      "expire": 1234567890,
      "multiLogin": false
    }
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | 2FA verified, full login response returned |
| `400` | Invalid OTP |

---

#### `POST /auth/2fa/resend`

Resend 2FA OTP.

**Request Body** — `TwoFactorResendDTO`

| Field | Type | Required |
|---|---|---|
| `session_token` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "message": "Verification code has been resent to your email." }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | OTP resent |
| `400` | Failed to resend |

---

### User :lock:

> All user endpoints require `JWTBearer` except `/{username}` and `/my-workspace` (GET).

#### `POST /user/add`

Add a new user.

**Request Body** — `UserDTO`

| Field | Type | Required |
|---|---|---|
| `phone` | string | yes |
| `username` | string | no |
| `fullname` | string | no |
| `password` | string | no |
| `email` | string | no |
| `permissionId` | string | no |
| `workspaceId` | string | no |
| `groupId` | string | no |
| `about` | string | no |
| `dateOfBirth` | integer | no |
| `gender` | string | no |
| `lastActive` | integer | no |
| `expiredDate` | integer | no |
| `status` | string | no |
| `image` | string | no |
| `multiLogin` | boolean | no |
| `emailVerified` | boolean | no |
| `address` | object | no |
| `tags` | string[] | no |
| `additional` | object | no |
| `createdBy` | string | no |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "fullname": "string",
    "email": "string",
    "phone": "string",
    "permissionId": "string",
    "workspaceId": "string",
    "groupId": "string",
    "status": "string",
    "image": "string",
    "createdAt": "datetime",
    "updatedAt": "datetime"
  }
}
```

> Email and password are censored in the response (original values are not returned).

**Responses**

| Status | Description |
|---|---|
| `200` | User added successfully |
| `400` | Failed to add user |

---

#### `PUT /user/update`

Update a user (full update).

**Request Body** — `UpdateUserDTO` (extends `UserDTO` + `id`)

| Field | Type | Required |
|---|---|---|
| `id` | string | yes |
| *(all UserDTO fields are optional)* | | |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "fullname": "string",
    "email": "string",
    "phone": "string",
    "status": "string",
    "updatedAt": "datetime"
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | User updated successfully |
| `400` | Failed to update |

---

#### `DELETE /user/delete`

Delete a user.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": "{id} has been deleted."
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | User deleted successfully |
| `400` | Failed to delete |

---

#### `POST /user/get-all`

List users with pagination & filter.

**Request Body** — `FindUserDTO` (extends `FindDTO`)

| Field | Type | Default |
|---|---|---|
| *(all FindDTO fields)* | | |
| `online` | boolean | `null` |

**Response `200`**

```json
{
  "metaData": {
    "status": true,
    "executionTime": 5,
    "responseCode": 200,
    "message": "Success",
    "pagination": { "size": 10, "totalElements": 100, "totalPages": 10, "scrollId": "" }
  },
  "data": [
    {
      "id": "string",
      "username": "string",
      "fullname": "string",
      "email": "string",
      "phone": "string",
      "status": "string",
      "createdAt": "datetime"
    }
  ]
}
```

---

#### `GET /user/get-one`

Get user details by ID (includes workspace detail & group detail).

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "fullname": "string",
    "email": "string",
    "phone": "string",
    "status": "string",
    "workspaceDetail": { "id": "string", "name": "string" },
    "groupDetail": { "id": "string", "name": "string" },
    "createdAt": "datetime",
    "updatedAt": "datetime"
  }
}
```

---

#### `GET /user/{username}`

Get user details by username.

**Path Parameter:** `username` (string, required)

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "fullname": "string",
    "email": "string",
    "phone": "string",
    "status": "string",
    "createdAt": "datetime"
  }
}
```

---

#### `GET /user/check-email`

Check email uniqueness.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `email` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "status": true }
}
```

> `status: true` = email is available (not in use), `false` = already taken.

---

#### `GET /user/check-username`

Check username uniqueness.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `username` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "status": true }
}
```

> `status: true` = username is available, `false` = already taken.

---

#### `GET /user/check-phone`

Check phone number uniqueness.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `phone` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "status": true }
}
```

> `status: true` = phone is available, `false` = already taken.

---

#### `POST /user/reset-password`

Reset a user's password (admin).

**Request Body** — `ResetPasswordDTO`

| Field | Type | Required |
|---|---|---|
| `id` | string | yes |
| `password` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "email": "string",
    "phone": "string",
    "status": "string"
  }
}
```

---

#### `POST /user/settings/change-password` :lock:

Change own password.

**Auth:** `JWTBearer` (injects `current_user` via `JWTChangeUserId`)

**Request Body** — `ChangePasswordDTO`

| Field | Type | Required |
|---|---|---|
| `id` | string | yes |
| `oldPassword` | string | yes |
| `newPassword` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": "Password for id {id} has been changed"
}
```

---

#### `PUT /user/settings/update-profile` :lock:

Update own profile.

**Auth:** `JWTBearer` (injects `current_user` via `JWTChangeUserId`)

**Request Body** — `UpdateUserDTO`

| Field | Type | Required |
|---|---|---|
| `id` | string | yes |
| *(other UserDTO fields are optional)* | | |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "username": "string",
    "fullname": "string",
    "email": "string",
    "phone": "string",
    "image": "string",
    "updatedAt": "datetime"
  }
}
```

---

#### `POST /user/my-workspace` :lock:

List workspaces of the currently logged-in user.

**Auth:** `JWTBearer`

**Request Body** — `FindDTO`

**Response `200`**

```json
{
  "metaData": {
    "status": true,
    "executionTime": 5,
    "responseCode": 200,
    "message": "Success",
    "pagination": { "size": 10, "totalElements": 5, "totalPages": 1, "scrollId": "" }
  },
  "data": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "image": "string",
      "status": "string",
      "personal": false,
      "private": false,
      "memberCount": 10,
      "permission": "string",
      "createdAt": "datetime"
    }
  ]
}
```

---

#### `GET /user/my-workspace`

List workspaces by user ID.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`**

```json
{
  "metaData": {
    "status": true,
    "executionTime": 5,
    "responseCode": 200,
    "message": "Success",
    "pagination": { "size": 100, "totalElements": 5, "totalPages": 1, "scrollId": "" }
  },
  "data": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "image": "string",
      "memberCount": 10,
      "permission": "string"
    }
  ]
}
```

---

#### `POST /user/import`

Import users from a file (CSV/Excel).

**Request:** `multipart/form-data`

| Field | Type | Required |
|---|---|---|
| `file` | file | yes |
| `createdBy` | string | yes |
| `dashboardId` | string | no |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 50, "responseCode": 200, "message": "Success" },
  "data": {
    "username1": "success",
    "username2": "error: email already exists"
  }
}
```

> Returns per-user import status (username as key, success/error message as value).

---

#### `GET /user/get/filters`

Get user filter by parameters.

**Query Parameters**

| Parameter | Type | Required | Default |
|---|---|---|---|
| `user_id` | string | no | `""` |
| `user_email` | string | no | `""` |
| `username` | string | no | `""` |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": { "filters": ["string"] }
}
```

---

### Group :lock:

> All group endpoints require `JWTBearer`.

#### `POST /group/add`

Add a new group.

**Request Body** — `GroupDTO`

| Field | Type | Required |
|---|---|---|
| `name` | string | no |
| `description` | string | no |
| `parentId` | string | no |
| `image` | string | no |
| `settings` | object | no |
| `filters` | object[] | no |
| `connectionGroupId` | string | no |
| `dashboardId` | string | no |
| `personalization` | object | no |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "name": "string",
    "description": "string",
    "parentId": "string",
    "image": "string",
    "settings": {},
    "filters": [],
    "connectionGroupId": "string",
    "dashboardId": "string",
    "personalization": {},
    "createdAt": "datetime",
    "updatedAt": "datetime"
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Group added successfully |
| `400` | Failed to add group |

---

#### `PUT /group/update`

Update a group (full update).

**Request Body** — `UpdateGroupDTO` (extends `GroupDTO` + `id`)

| Field | Type | Required |
|---|---|---|
| `id` | string | yes |
| *(all GroupDTO fields are optional)* | | |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "name": "string",
    "description": "string",
    "updatedAt": "datetime"
  }
}
```

---

#### `DELETE /group/delete`

Delete a group.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": "{id} has been deleted."
}
```

---

#### `POST /group/get-all`

List groups with pagination & filter.

**Request Body** — `FindDTO`

**Response `200`**

```json
{
  "metaData": {
    "status": true,
    "executionTime": 5,
    "responseCode": 200,
    "message": "Success",
    "pagination": { "size": 10, "totalElements": 50, "totalPages": 5, "scrollId": "" }
  },
  "data": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "parentId": "string",
      "image": "string",
      "createdAt": "datetime"
    }
  ]
}
```

---

#### `GET /group/get-one`

Get group details by ID.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "name": "string",
    "description": "string",
    "parentId": "string",
    "image": "string",
    "settings": {},
    "filters": [],
    "connectionGroupId": "string",
    "dashboardId": "string",
    "personalization": {},
    "createdAt": "datetime",
    "updatedAt": "datetime"
  }
}
```

---

### Permission :lock:

> All permission endpoints require `JWTBearer`.

#### `POST /permission/add`

Add a new permission.

**Request Body** — `PermissionDTO`

| Field | Type | Required |
|---|---|---|
| `name` | string | no |
| `description` | string | no |
| `alias` | string | no |
| `type` | string | no |
| `privileges` | list \| object | no |
| `parentId` | string | no |
| `image` | string | no |
| `dashboardId` | string | no |
| `workspaceId` | string | no |
| `change_application` | boolean | no |
| `main_page` | string | no |
| `rolePosition` | string | no |
| `createdBy` | string | no |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "name": "string",
    "description": "string",
    "alias": "string",
    "type": "string",
    "privileges": [],
    "parentId": "string",
    "image": "string",
    "dashboardId": "string",
    "workspaceId": "string",
    "change_application": false,
    "main_page": "string",
    "rolePosition": "string",
    "createdBy": "string",
    "createdAt": "datetime",
    "updatedAt": "datetime"
  }
}
```

**Responses**

| Status | Description |
|---|---|
| `200` | Permission added successfully |
| `400` | Failed to add permission |

---

#### `PUT /permission/update`

Update a permission (full update).

**Request Body** — `UpdatePermissionDTO` (extends `PermissionDTO` + `id`)

| Field | Type | Required |
|---|---|---|
| `id` | string | yes |
| *(all PermissionDTO fields are optional)* | | |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "name": "string",
    "description": "string",
    "privileges": [],
    "updatedAt": "datetime"
  }
}
```

---

#### `PUT /permission/update-partial`

Update a permission (partial update — merges privileges with existing ones).

**Request Body** — `UpdatePermissionDTO`

| Field | Type | Required |
|---|---|---|
| `id` | string | yes |
| *(only fields to be changed)* | | |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "name": "string",
    "description": "string",
    "privileges": [],
    "updatedAt": "datetime"
  }
}
```

> The `privileges` field is merged (combined) with existing privileges, not replaced.

---

#### `DELETE /permission/delete`

Delete a permission.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": "{id} has been deleted."
}
```

---

#### `POST /permission/get-all`

List permissions with pagination & filter.

**Request Body** — `FindDTO`

**Response `200`**

```json
{
  "metaData": {
    "status": true,
    "executionTime": 5,
    "responseCode": 200,
    "message": "Success",
    "pagination": { "size": 10, "totalElements": 30, "totalPages": 3, "scrollId": "" }
  },
  "data": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "alias": "string",
      "type": "string",
      "privileges": [],
      "main_page": "string",
      "rolePosition": "string",
      "createdAt": "datetime"
    }
  ]
}
```

---

#### `GET /permission/get-one`

Get permission details by ID.

**Query Parameters**

| Parameter | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`**

```json
{
  "metaData": { "status": true, "executionTime": 5, "responseCode": 200, "message": "Success" },
  "data": {
    "id": "string",
    "name": "string",
    "description": "string",
    "alias": "string",
    "type": "string",
    "privileges": [],
    "parentId": "string",
    "image": "string",
    "dashboardId": "string",
    "workspaceId": "string",
    "change_application": false,
    "main_page": "string",
    "rolePosition": "string",
    "createdBy": "string",
    "createdAt": "datetime",
    "updatedAt": "datetime"
  }
}
```

---

## Schemas

### BaseResponse

| Field | Type | Description |
|---|---|---|
| `metaData` | MetadataSuccess | Response metadata |
| `data` | object | Response data |
| `additionalInfo` | object | Additional info (optional) |
| `copyright` | string | Copyright text |

### MetadataSuccess

| Field | Type | Default |
|---|---|---|
| `status` | boolean | `true` |
| `executionTime` | integer | `0` |
| `responseCode` | integer | `200` |
| `message` | object | `"Success"` |
| `pagination` | Pagination | *(only on paginated responses)* |

### MetadataFailed

| Field | Type | Default |
|---|---|---|
| `status` | boolean | `false` |
| `executionTime` | integer | `0` |
| `responseCode` | integer | `400` |
| `message` | string | `"Failed"` |
| `pagination` | Pagination | *(always present)* |

### Pagination

| Field | Type | Description |
|---|---|---|
| `size` | integer | Items per page |
| `totalElements` | integer | Total items |
| `totalPages` | integer | Total pages |
| `scrollId` | string | Scroll pagination ID |

### FindDTO (base pagination & filter)

| Field | Type | Default | Description |
|---|---|---|---|
| `search` | string | `null` | Full-text search |
| `search_by` | string[] | `[]` | Fields to search in |
| `operator` | string | `null` | `AND` / `OR` |
| `orderBy` | string | `"createdAt"` | Sort field |
| `order` | string | `"desc"` | Sort direction |
| `page` | integer | `1` | Page number |
| `size` | integer | `10` | Items per page |
| `searchIgnoreSpecial` | boolean | `false` | Ignore special characters |
| `workspaceId` | string | `null` | Workspace scope |
| `organizationId` | string | `null` | Organization scope |
| `filters` | list | `[]` | Additional filters |

### User

| Field | Type | Required |
|---|---|---|
| `id` | string | auto |
| `username` | string | no |
| `fullname` | string | no |
| `email` | string | no |
| `phone` | string | yes |
| `password` | string | no |
| `permissionId` | string | no |
| `workspaceId` | string | no |
| `groupId` | string | no |
| `about` | string | no |
| `dateOfBirth` | integer | no |
| `gender` | string | no |
| `lastActive` | integer | no |
| `expiredDate` | integer | no |
| `status` | string | no |
| `image` | string | no |
| `multiLogin` | boolean | no |
| `emailVerified` | boolean | no |
| `address` | object | no |
| `tags` | string[] | no |
| `additional` | object | no |
| `createdBy` | string | no |
| `createdAt` | datetime | auto |
| `updatedAt` | datetime | auto |

### Group

| Field | Type | Description |
|---|---|---|
| `id` | string | Primary key |
| `name` | string | Group name |
| `description` | string | Description |
| `parentId` | string | Parent group |
| `image` | string | Image URL |
| `settings` | object | Group settings |
| `filters` | object[] | Saved filters |
| `connectionGroupId` | string | Connected group |
| `dashboardId` | string | Related dashboard |
| `personalization` | object | Personalization |
| `createdAt` | datetime | Created at |
| `updatedAt` | datetime | Updated at |

### Permission

| Field | Type | Description |
|---|---|---|
| `id` | string | Primary key |
| `name` | string | Permission/role name |
| `description` | string | Description |
| `alias` | string | Alias |
| `type` | string | Type |
| `privileges` | list \| object | Privilege list |
| `parentId` | string | Parent permission |
| `image` | string | Image URL |
| `dashboardId` | string | Related dashboard |
| `workspaceId` | string | Workspace scope |
| `change_application` | boolean | Can change application |
| `main_page` | string | Main page |
| `rolePosition` | string | Role position |
| `createdBy` | string | Created by |
| `createdAt` | datetime | Created at |
| `updatedAt` | datetime | Updated at |

---

## Endpoint Registry

| Method | Route | Description | Auth |
|--------|-------|-------------|------|
| GET | `/monitoring/threadpool` | Threadpool monitoring stats | No |
| POST | `/auth/login` | Login user | No |
| POST | `/auth/register` | Register new user | No |
| POST | `/auth/verification` | Verify registration OTP | No |
| DELETE | `/auth/logout` | Logout user | JWTRefresh |
| GET | `/auth/validate` | Validate token | JWTRefresh |
| GET | `/auth/refresh` | Refresh access token | JWTRefresh |
| GET | `/auth/google` | Initiate Google OAuth | No |
| POST | `/auth/google/callback` | Google OAuth callback | No |
| POST | `/auth/google/token_exchange` | Exchange Google token | No |
| POST | `/auth/google/register` | Register via Google SSO | No |
| POST | `/auth/forgot-password/request` | Request forgot password OTP | No |
| POST | `/auth/forgot-password/verify` | Verify forgot password OTP | No |
| POST | `/auth/forgot-password/change` | Change password via OTP | No |
| POST | `/auth/verify-email/request` | Request email verification | No |
| GET | `/auth/verify-email` | Verify email via token | No |
| POST | `/auth/2fa/generate` | Generate 2FA QR/OTP | No |
| POST | `/auth/2fa/verify` | Verify 2FA OTP | No |
| POST | `/auth/2fa/resend` | Resend 2FA OTP | No |
| POST | `/user/add` | Add user | JWTBearer |
| PUT | `/user/update` | Update user | JWTBearer |
| DELETE | `/user/delete` | Delete user | JWTBearer |
| POST | `/user/get-all` | List users (paginated) | JWTBearer |
| GET | `/user/get-one` | User details by ID | JWTBearer |
| GET | `/user/{username}` | User details by username | JWTBearer |
| GET | `/user/check-email` | Check email uniqueness | JWTBearer |
| GET | `/user/check-username` | Check username uniqueness | JWTBearer |
| GET | `/user/check-phone` | Check phone uniqueness | JWTBearer |
| POST | `/user/reset-password` | Reset password (admin) | JWTBearer |
| POST | `/user/settings/change-password` | Change own password | JWTBearer |
| PUT | `/user/settings/update-profile` | Update own profile | JWTBearer |
| POST | `/user/my-workspace` | User workspaces (auth) | JWTBearer |
| GET | `/user/my-workspace` | User workspaces (by ID) | JWTBearer |
| POST | `/user/import` | Import users from file | JWTBearer |
| GET | `/user/get/filters` | User filter lookup | JWTBearer |
| POST | `/group/add` | Add group | JWTBearer |
| PUT | `/group/update` | Update group | JWTBearer |
| DELETE | `/group/delete` | Delete group | JWTBearer |
| POST | `/group/get-all` | List groups (paginated) | JWTBearer |
| GET | `/group/get-one` | Group details by ID | JWTBearer |
| POST | `/permission/add` | Add permission | JWTBearer |
| PUT | `/permission/update` | Update permission | JWTBearer |
| PUT | `/permission/update-partial` | Update partial permission | JWTBearer |
| DELETE | `/permission/delete` | Delete permission | JWTBearer |
| POST | `/permission/get-all` | List permissions (paginated) | JWTBearer |
| GET | `/permission/get-one` | Permission details by ID | JWTBearer |

---

> :lock: = Endpoint requires Bearer Token (JWT)
