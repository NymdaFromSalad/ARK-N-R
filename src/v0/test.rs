use actix_web::{web, HttpResponse, Responder, get};
use serde_json::json;

#[get("")]
async fn test(
    _req: actix_web::HttpRequest,
) -> impl Responder {
    HttpResponse::Ok().json(json!({"status": "ok"}))
}

pub fn init(cfg: &mut web::ServiceConfig) {
    cfg.service(test);
}