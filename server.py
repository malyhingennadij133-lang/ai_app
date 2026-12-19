from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from google.genai import types
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

class MessageItem(BaseModel):
    role: str
    text: str

class ChatRequest(BaseModel):
    message: str
    history: list[MessageItem] = []

@app.get("/")
def health_check():
    return {"status": "ok"}

@app.post("/")
@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    contents = [
        types.Content(role=m.role, parts=[types.Part.from_text(text=m.text)])
        for m in req.history
    ]
    contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=req.message)])
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
    )
    return {"reply": response.text}
