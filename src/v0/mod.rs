mod test;
mod ws;

use actix_web::web;

pub fn init(cfg: &mut web::ServiceConfig) {
    cfg.service(web::scope("/").configure(test::init));
    cfg.service(web::scope("/ws").configure(ws::init));
}