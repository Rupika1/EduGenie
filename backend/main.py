import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.schemas import ChatRequest, ChatResponse, QuizRequest, QuizResponse, SummarizeRequest, SummarizeResponse, PathRequest, PathResponse
from backend.ai_service import AIService

app = FastAPI(
    title="EduGenie API",
    description="AI-powered Educational Assistant backend services",
    version="1.0.0"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        response = await AIService.get_chat_response(request.message, request.complexity)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/quiz/generate", response_model=QuizResponse)
async def generate_quiz_endpoint(request: QuizRequest):
    try:
        response = await AIService.generate_quiz(request.topic, request.num_questions)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/summarize", response_model=SummarizeResponse)
async def summarize_endpoint(request: SummarizeRequest):
    try:
        response = await AIService.summarize_text(request.text, request.summary_type)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/recommend-path", response_model=PathResponse)
async def recommend_path_endpoint(request: PathRequest):
    try:
        response = await AIService.recommend_path(request.subject)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Setup Static Files serving for the frontend
current_dir = os.path.dirname(os.path.abspath(__file__))
frontend_dir = os.path.join(os.path.dirname(current_dir), "frontend")

# Ensure the frontend directory exists so mounting doesn't crash on startup
os.makedirs(frontend_dir, exist_ok=True)

app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
