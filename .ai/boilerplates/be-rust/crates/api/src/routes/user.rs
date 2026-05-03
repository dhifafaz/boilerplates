use std::time::Instant;

use axum::{
    extract::{Path, Query, State},
    routing::{delete, get, post, put},
    Json, Router,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;

use be_auth::bearer::JwtBearer;
use be_core::{BaseResponse, BeError, BeResult};
use be_dto::user::{
    ChangePasswordDto, CreateUserDto, FindUserDto, ResetPasswordDto, UpdateUserDto,
};
use be_service::user::{make_pagination, UserService};

use crate::state::AppState;

// ---------------------------------------------------------------------------
// Router
// ---------------------------------------------------------------------------

pub fn router() -> Router<AppState> {
    Router::new()
        // Public
        .route("/user/add", post(add))
        .route("/user/update", put(update))
        .route("/user/delete", delete(delete_user))
        .route("/user/get-all", post(get_all))
        .route("/user/get-one", get(get_one))
        .route("/user/check-email", get(check_email))
        .route("/user/check-username", get(check_username))
        .route("/user/check-phone", get(check_phone))
        .route("/user/reset-password", post(reset_password))
        // Authenticated
        .route("/user/settings/change-password", post(change_password))
        .route("/user/settings/update-profile", put(update_profile))
        // Path param last to avoid shadowing
        .route("/user/{username}", get(get_by_username))
}

fn svc(state: &AppState) -> UserService {
    UserService::new(state.as_ref())
}

// ---------------------------------------------------------------------------
// Public handlers
// ---------------------------------------------------------------------------

/// Create a new user.
///
/// `POST /user/add`
#[utoipa::path(
    post,
    path = "/user/add",
    tag = "user",
    request_body = CreateUserDto,
    responses(
        (status = 200, description = "User created successfully"),
        (status = 400, description = "Validation error")
    )
)]
pub async fn add(
    State(state): State<AppState>,
    Json(dto): Json<CreateUserDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state).add(dto).await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

/// Update an existing user.
///
/// `PUT /user/update`
#[utoipa::path(
    put,
    path = "/user/update",
    tag = "user",
    request_body = inline(UpdateUserDto),
    responses(
        (status = 200, description = "User updated successfully"),
        (status = 404, description = "User not found")
    )
)]
pub async fn update(
    State(state): State<AppState>,
    Json(dto): Json<UpdateUserDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state).update(dto).await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

/// Soft-delete a user (sets `status = "deleted"`).
///
/// `DELETE /user/delete?id=<id>`
#[utoipa::path(
    delete,
    path = "/user/delete",
    tag = "user",
    params(("id" = String, Query, description = "User _id")),
    responses(
        (status = 200, description = "User deleted"),
        (status = 404, description = "User not found")
    )
)]
pub async fn delete_user(
    State(state): State<AppState>,
    Query(params): Query<IdQuery>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    svc(&state).delete(&params.id).await?;
    Ok(BaseResponse::new(
        serde_json::json!({ "id": params.id, "deleted": true }),
        t.elapsed(),
    ))
}

/// Paginated user list.
///
/// `POST /user/get-all`
#[utoipa::path(
    post,
    path = "/user/get-all",
    tag = "user",
    request_body = FindUserDto,
    responses(
        (status = 200, description = "User list")
    )
)]
pub async fn get_all(
    State(state): State<AppState>,
    Json(dto): Json<FindUserDto>,
) -> BeResult<BaseResponse<Vec<Value>>> {
    let t = Instant::now();
    let size = dto.find.base.size;
    let (data, total) = svc(&state).get_all(&dto).await?;
    let pagination = make_pagination(size, total);
    Ok(BaseResponse::paginated(data, pagination, t.elapsed()))
}

/// Get a single user by `_id`.
///
/// `GET /user/get-one?id=<id>`
#[utoipa::path(
    get,
    path = "/user/get-one",
    tag = "user",
    params(("id" = String, Query, description = "User _id")),
    responses(
        (status = 200, description = "User found"),
        (status = 404, description = "User not found")
    )
)]
pub async fn get_one(
    State(state): State<AppState>,
    Query(params): Query<IdQuery>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state).get_by_id(&params.id).await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

/// Get a user by username (path param).
///
/// `GET /user/{username}`
#[utoipa::path(
    get,
    path = "/user/{username}",
    tag = "user",
    params(("username" = String, Path, description = "Username")),
    responses(
        (status = 200, description = "User found"),
        (status = 404, description = "User not found")
    )
)]
pub async fn get_by_username(
    State(state): State<AppState>,
    Path(username): Path<String>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state).get_by_username(&username).await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

/// Check email uniqueness.
///
/// `GET /user/check-email?email=<email>`
///
/// Returns `{"status": true}` if the email already exists, `{"status": false}` if free.
#[utoipa::path(
    get,
    path = "/user/check-email",
    tag = "user",
    params(("email" = String, Query, description = "Email to check")),
    responses((status = 200, description = "Uniqueness check result"))
)]
pub async fn check_email(
    State(state): State<AppState>,
    Query(params): Query<UniqueCheckQuery>,
) -> BeResult<BaseResponse<UniqueCheckResponse>> {
    let t = Instant::now();
    let email = params.email.ok_or_else(|| BeError::validation("email is required"))?;
    let is_unique = svc(&state).check_unique("email", &email).await?;
    Ok(BaseResponse::new(
        UniqueCheckResponse { status: !is_unique },
        t.elapsed(),
    ))
}

/// Check username uniqueness.
///
/// `GET /user/check-username?username=<username>`
#[utoipa::path(
    get,
    path = "/user/check-username",
    tag = "user",
    params(("username" = String, Query, description = "Username to check")),
    responses((status = 200, description = "Uniqueness check result"))
)]
pub async fn check_username(
    State(state): State<AppState>,
    Query(params): Query<UniqueCheckQuery>,
) -> BeResult<BaseResponse<UniqueCheckResponse>> {
    let t = Instant::now();
    let username = params
        .username
        .ok_or_else(|| BeError::validation("username is required"))?;
    let is_unique = svc(&state).check_unique("username", &username).await?;
    Ok(BaseResponse::new(
        UniqueCheckResponse { status: !is_unique },
        t.elapsed(),
    ))
}

/// Check phone uniqueness.
///
/// `GET /user/check-phone?phone=<phone>`
#[utoipa::path(
    get,
    path = "/user/check-phone",
    tag = "user",
    params(("phone" = String, Query, description = "Phone to check")),
    responses((status = 200, description = "Uniqueness check result"))
)]
pub async fn check_phone(
    State(state): State<AppState>,
    Query(params): Query<UniqueCheckQuery>,
) -> BeResult<BaseResponse<UniqueCheckResponse>> {
    let t = Instant::now();
    let phone = params.phone.ok_or_else(|| BeError::validation("phone is required"))?;
    let is_unique = svc(&state).check_unique("phone", &phone).await?;
    Ok(BaseResponse::new(
        UniqueCheckResponse { status: !is_unique },
        t.elapsed(),
    ))
}

/// Admin reset password.
///
/// `POST /user/reset-password`
#[utoipa::path(
    post,
    path = "/user/reset-password",
    tag = "user",
    request_body = inline(serde_json::Value),
    responses(
        (status = 200, description = "Password reset"),
        (status = 404, description = "User not found")
    )
)]
pub async fn reset_password(
    State(state): State<AppState>,
    Json(dto): Json<ResetPasswordDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    svc(&state).reset_password(&dto).await?;
    Ok(BaseResponse::new(
        serde_json::json!({ "message": "Password reset successfully" }),
        t.elapsed(),
    ))
}

// ---------------------------------------------------------------------------
// Authenticated handlers
// ---------------------------------------------------------------------------

/// Authenticated user changes their own password.
///
/// `POST /user/settings/change-password`  (requires Bearer token)
#[utoipa::path(
    post,
    path = "/user/settings/change-password",
    tag = "user",
    security(("bearer_auth" = [])),
    request_body = inline(serde_json::Value),
    responses(
        (status = 200, description = "Password changed"),
        (status = 401, description = "Authentication error")
    )
)]
pub async fn change_password(
    State(state): State<AppState>,
    _claims: JwtBearer,
    Json(dto): Json<ChangePasswordDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    svc(&state).change_password(&dto).await?;
    Ok(BaseResponse::new(
        serde_json::json!({ "message": "Password changed successfully" }),
        t.elapsed(),
    ))
}

/// Authenticated user updates their own profile.
///
/// `PUT /user/settings/update-profile`  (requires Bearer token)
#[utoipa::path(
    put,
    path = "/user/settings/update-profile",
    tag = "user",
    security(("bearer_auth" = [])),
    request_body = inline(serde_json::Value),
    responses(
        (status = 200, description = "Profile updated"),
        (status = 401, description = "Authentication error")
    )
)]
pub async fn update_profile(
    State(state): State<AppState>,
    _claims: JwtBearer,
    Json(dto): Json<UpdateUserDto>,
) -> BeResult<BaseResponse<Value>> {
    let t = Instant::now();
    let data = svc(&state).update_profile(dto).await?;
    Ok(BaseResponse::new(data, t.elapsed()))
}

// ---------------------------------------------------------------------------
// Query param helpers
// ---------------------------------------------------------------------------

#[derive(Deserialize)]
pub(crate) struct IdQuery {
    pub id: String,
}

#[derive(Deserialize)]
pub(crate) struct UniqueCheckQuery {
    pub email: Option<String>,
    pub username: Option<String>,
    pub phone: Option<String>,
}

#[derive(Serialize)]
pub(crate) struct UniqueCheckResponse {
    /// `true` = already exists, `false` = available (mirrors Python)
    pub status: bool,
}
