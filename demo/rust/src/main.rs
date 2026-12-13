use chanx::asyncapi::{AsyncApi, Info};
use chanx::{Conn, Context, Engine, Message};
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize, JsonSchema)]
struct ChatPayload {
    text: String,
}

/// Send a message to the room
#[derive(Message)]
#[message(action = "chat")]
struct ChatMessage {
    payload: ChatPayload,
}

#[derive(Message)]
#[message(action = "chat_notification")]
struct ChatNotification {
    payload: ChatPayload,
}

struct ChatConsumer;

#[chanx::consumer]
impl ChatConsumer {
    #[groups]
    fn groups(&self, conn: &Conn) -> Vec<String> { vec![format!("room.{}", conn.param("room"))] }

    #[ws_handler(replies(ChatNotification))]
    async fn chat(&self, ctx: &Context, m: ChatMessage) -> chanx::Result<()> {
        ctx.broadcast(ChatNotification { payload: m.payload }).await
    }
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let engine = Engine::new();
    engine.route("/ws/chat/{room}", ChatConsumer)?;
    let docs = AsyncApi::new(&engine, Info::new("Chat", "1.0.0"));
    let app = axum::Router::new()
        .merge(chanx_axum::router(&engine))
        .merge(chanx_axum::docs(docs, "/asyncapi"));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:8000").await?;
    axum::serve(listener, app).await?;
    Ok(())
}
