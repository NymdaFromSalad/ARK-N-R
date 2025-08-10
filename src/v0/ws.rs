use actix::{Actor, StreamHandler};
use actix_web::{web, get, HttpRequest, HttpResponse, Error};
use actix_web_actors::ws;
use actix::ActorContext;

/// WebSocket actor
struct MyWs;

impl Actor for MyWs {
    type Context = ws::WebsocketContext<Self>;
}

/// Handle messages from client
impl StreamHandler<Result<ws::Message, ws::ProtocolError>> for MyWs {
    fn handle(&mut self, msg: Result<ws::Message, ws::ProtocolError>, ctx: &mut Self::Context) {
        match msg {
            Ok(ws::Message::Ping(msg)) => ctx.pong(&msg),
            Ok(ws::Message::Text(text)) => {
                println!("Got message from client: {}", text);
                ctx.text(format!("Echo: {}", text));
            }
            Ok(ws::Message::Binary(bin)) => ctx.binary(bin),
            Ok(ws::Message::Close(reason)) => {
                match reason {
                    Some(close_reason) => {
                        println!(
                            "Client disconnected, code: {:?}, description: {:?}",
                            close_reason.code,
                            close_reason.description
                        );
                        ctx.close(Some(close_reason));
                    }
                    None => {
                        println!("Client disconnected without reason");
                        ctx.close(None);
                    }
                }
                ctx.stop();
            }
            _ => {}
        }
    }
}

#[get("")]
async fn ws_handler(req: HttpRequest, stream: web::Payload) -> Result<HttpResponse, Error> {
    let resp = ws::start(MyWs {}, &req, stream);
    println!("New WebSocket connection");
    resp
}

pub fn init(cfg: &mut web::ServiceConfig) {
    cfg.service(ws_handler);
}
    