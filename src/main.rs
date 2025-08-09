mod v0;

use actix_web::{App, HttpServer, middleware::Logger};

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    env_logger::init();

    HttpServer::new(move || {
        App::new()
            .wrap(Logger::default())
            .configure(v0::init)
    })
    .bind(("0.0.0.0", 8080))?
    .run()
    .await
}