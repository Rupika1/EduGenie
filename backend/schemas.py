from pydantic import BaseModel, Field
from typing import List, Optional

# Chat and Concept Simplifier
class ChatRequest(BaseModel):
    message: str = Field(..., description="The user's query or concept they want explained")
    complexity: str = Field("default", description="Complexity level: '5-year-old', 'high-school', 'college', 'professional', or 'default'")

class ChatResponse(BaseModel):
    reply: str
    additional_context: Optional[List[str]] = None

# Quiz Generation
class QuizQuestion(BaseModel):
    id: int
    question: str
    options: List[str]
    correct_answer: str
    explanation: str

class QuizRequest(BaseModel):
    topic: str
    num_questions: int = 5

class QuizResponse(BaseModel):
    topic: str
    questions: List[QuizQuestion]

# Summarization
class SummarizeRequest(BaseModel):
    text: str
    summary_type: str = Field("short", description="summary type: 'bullet-points', 'short', 'detailed'")

class SummarizeResponse(BaseModel):
    summary: str
    word_count_original: int
    word_count_summary: int

# Learning Path Recommendation
class PathModule(BaseModel):
    title: str
    duration: str
    topics: List[str]
    study_tips: str
    resources: List[str]

class PathLevel(BaseModel):
    level: str  # Beginner, Intermediate, Advanced
    description: str
    modules: List[PathModule]

class PathRequest(BaseModel):
    subject: str

class PathResponse(BaseModel):
    subject: str
    difficulty_levels: List[PathLevel]
