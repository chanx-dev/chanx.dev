mod chat_client;

use chat_client::{ChatClient, ChatIncoming, ChatMessage, ChatPayload};

#[tokio::main]
async fn main() -> chanx_client::Result<()> {
    let chat = ChatClient::connect("ws://localhost:8000", "lobby").await?;

    if let ChatIncoming::ChatNotification(n) = chat.receive().await? {
        println!("{}", n.payload.text);
    }

    chat.send(ChatMessage { payload: ChatPayload { text: "hi".into() } }).await
}
