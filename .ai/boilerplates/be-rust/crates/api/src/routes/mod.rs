pub mod auth;
pub mod user;

use axum::{response::Html, routing::get, Json, Router};
use utoipa::OpenApi;

use crate::state::AppState;
use be_dto::{user::UpdateUserDto, user::CreateUserDto, user::FindUserDto};
use be_dto::auth::{
    AuthDto
};

// ---------------------------------------------------------------------------
// OpenAPI spec definition
// ---------------------------------------------------------------------------

#[derive(OpenApi)]
#[openapi(
    info(
        title = "Be Boilerplate API",
        version = "0.1.0"
    ),
    paths(
        health_check,
        user::add,
        user::update,
        user::delete_user,
        user::get_all,
        user::get_one,
        user::get_by_username,
        user::check_email,
        user::check_username,
        user::check_phone,
        user::reset_password,
        user::change_password,
        user::update_profile,
        auth::login,
        auth::logout,
        auth::validate,
        auth::refresh,
    ),
    tags(
        (name = "health"),
        (name = "user"),
        (name = "auth"),
    ),
    components(
        schemas(CreateUserDto, UpdateUserDto, FindUserDto, AuthDto)
    )
)]
pub struct ApiDoc;

// ---------------------------------------------------------------------------
// Router
// ---------------------------------------------------------------------------

pub fn build_router() -> Router<AppState> {
    Router::new()
        .route("/api-docs/openapi.json", get(openapi_json))
        .route("/swagger-ui", get(swagger_ui))
        .route("/health", get(health_check))
        .merge(user::router())
        .merge(auth::router())
}

// ---------------------------------------------------------------------------
// Handlers
// ---------------------------------------------------------------------------

async fn openapi_json() -> Json<utoipa::openapi::OpenApi> {
    Json(ApiDoc::openapi())
}

async fn swagger_ui() -> Html<&'static str> {
    Html(r##"<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>be API — Swagger UI</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
  <style>body { margin: 0; }</style>
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    window.onload = function() {
      SwaggerUIBundle({
        url: "/api-docs/openapi.json",
        dom_id: "#swagger-ui",
        presets: [SwaggerUIBundle.presets.apis],
        layout: "BaseLayout",
        deepLinking: true,
        displayRequestDuration: true,
        filter: true,
      });
    };
  </script>
</body>
</html>"##)
}

/// Health check — returns OK jika server berjalan.
#[utoipa::path(
    get,
    path = "/health",
    tag = "health",
    responses(
        (status = 200, description = "Server is running", body = String)
    )
)]
pub async fn health_check() -> &'static str {
    "OK"
}
