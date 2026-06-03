import os
from dotenv import load_dotenv

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel

import google.generativeai as genai

load_dotenv()

# ===== GEMINI SETUP =====
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("Missing GEMINI_API_KEY in .env")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-1.5-flash-002")

# ===== FASTAPI APP =====
app = FastAPI(title="Gemini AI Agent")

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


class ChatRequest(BaseModel):
    question: str
    mode: str = "general"


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@app.post("/ask")
async def ask_ai(data: ChatRequest):

    prompts = {
        "general": "You are a helpful assistant.",
        "coding": "You are a senior software engineer.",
        "creative": "You are a creative writer.",
        "research": "You give short and accurate research answers."
    }

    question = data.question.strip()

    if not question:
        return JSONResponse(
            status_code=400,
            content={"answer": "Please enter a question."},
        )

    system_prompt = prompts.get(data.mode, prompts["general"])

    full_prompt = f"{system_prompt}\n\nUser question: {question}"

    try:
        response = model.generate_content(full_prompt)
        answer = response.text
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={"answer": f"AI request failed: {exc}"},
        )

    return {
        "answer": answer
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)