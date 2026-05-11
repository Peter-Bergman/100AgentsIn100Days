from agent import process_user_input
import asyncio
from dataclasses import dataclass
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import time
import uuid
import uvicorn


class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    n: Optional[int] = 1

class ChatCompletionResponseMessage(BaseModel):
    role: str
    content: str

class ChatCompletionChoice(BaseModel):
    index: int
    message: ChatCompletionResponseMessage
    finish_reason: str = "stop"

class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatCompletionChoice]


app = FastAPI()

@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(request: ChatCompletionRequest):
    # response_text = "Hey! I'm not listening to you! I'm just so excited to put pixels on the screen!"
    response_text = process_user_input(request.messages[-1].content)
    return ChatCompletionResponse(
        id=f"chatcmpl-{uuid.uuid4().hex[:8]}",
        created=int(time.time()),
        model=request.model,
        choices=[
            ChatCompletionChoice(
                index=0,
                message=ChatCompletionResponseMessage(role="assistant", content=response_text)
            )
        ]
    )

@app.get("/v1/models")
async def get_models():
    print(f"Returning models {int(time.time())}")
    return {
        "object": "list",
        "data": [
            {
            "id": "my-tinkering-model",
            "object": "model",
            "created": 1234567890,
            "owned_by": "you"
            }
        ]
    }

async def main():
    config = uvicorn.Config(app, host="0.0.0.0", port=8000)
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    asyncio.run(main())
