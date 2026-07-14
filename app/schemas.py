from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime

# --- Authentication Schemas ---

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    user_id: int
    name: str
    email: EmailStr
    is_admin: int
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None
    is_admin: Optional[int] = None

# --- Feature Schemas ---

# 1. Question Answering
class QnARequest(BaseModel):
    question: str = Field(..., min_length=5, max_length=1000)

class QnAResponse(BaseModel):
    answer: str
    explanation: str
    interesting_fact: str
    related_topics: List[str]

# 2. Concept Explanation
class ExplainRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)

class ExplainResponse(BaseModel):
    definition: str
    simple_explanation: str
    example: str
    formula: Optional[str] = None
    common_mistakes: str
    summary: str

# 3. Quiz Generation
class QuizRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    difficulty: str = Field(default="Intermediate")  # Beginner, Intermediate, Advanced
    num_questions: int = Field(default=5, ge=1, le=10)

class QuizQuestionOut(BaseModel):
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str  # 'A', 'B', 'C', 'D'
    explanation: Optional[str] = None

class QuizResponse(BaseModel):
    questions: List[QuizQuestionOut]

# 4. Text Summarization
class SummaryRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=10000)

class SummaryResponse(BaseModel):
    summary: str
    bullet_points: List[str]
    keywords: List[str]
    revision_notes: str

# 5. Personalized Learning Roadmap
class RoadmapRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    current_level: str = Field(..., description="e.g., Absolute Beginner, Intermediate")
    goal: str = Field(..., description="e.g., Get a job, build a full-stack project")

class RoadmapResponse(BaseModel):
    beginner: str
    intermediate: str
    advanced: str
    weekly_plan: str
    projects: List[str]
    books: List[str]
    youtube_channels: List[str]
    practice_websites: List[str]
    estimated_timeline: str

# --- Query History Schemas ---

class HistoryDetailOut(BaseModel):
    query_id: int
    query_type: str
    query_text: str
    created_at: datetime
    response_data: Optional[dict] = None

    class Config:
        from_attributes = True

# --- Admin Analytics ---
class UserAdminOut(BaseModel):
    user_id: int
    name: str
    email: str
    is_admin: int
    created_at: datetime
    queries_count: int

    class Config:
        from_attributes = True

class AdminAnalyticsOut(BaseModel):
    total_users: int
    total_queries: int
    queries_by_type: dict
    recent_users: List[UserOut]
