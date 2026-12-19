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
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return {"reply": "На сервере Render не найден ключ GEMINI_API_KEY."}

    try:
        client = genai.Client(api_key=api_key)
        contents = [
            types.Content(role=m.role, parts=[types.Part.from_text(text=m.text)])
            for m in req.history
        ]
        contents.append(
            types.Content(role="user", parts=[types.Part.from_text(text=req.message)])
        )

        last_error = None
        for model_name in ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-3.0-flash"]:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                )
                return {"reply": response.text}
            except Exception as e:
                last_error = e

        return {"reply": f"Ошибка от Google: {last_error}"}
    except Exception as e:
        return {"reply": f"Внутренняя ошибка: {e}"}
