import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from schemas import ChatRequest, ChatResponse, QuizRequest, QuizResponse, SummarizeRequest, SummarizeResponse, PathRequest, PathResponse
from ai_service import AIService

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

current_dir = os.path.dirname(os.path.abspath(__file__))

@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(current_dir, "index.html"))

@app.get("/style.css")
async def serve_style():
    return FileResponse(os.path.join(current_dir, "style.css"))

@app.get("/app.js")
async def serve_app():
    return FileResponse(os.path.join(current_dir, "app.js"))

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
