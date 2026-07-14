from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    is_admin = Column(Integer, default=0) # 0 for regular user, 1 for admin
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    queries = relationship("UserQuery", back_populates="user", cascade="all, delete-orphan")

class UserQuery(Base):
    __tablename__ = "user_queries"

    query_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    query_type = Column(String, nullable=False)  # 'qna', 'explain', 'quiz', 'summary', 'roadmap'
    query_text = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="queries")
    ai_response = relationship("AIResponse", uselist=False, back_populates="query", cascade="all, delete-orphan")
    quizzes = relationship("Quiz", back_populates="query", cascade="all, delete-orphan")
    summary = relationship("Summary", uselist=False, back_populates="query", cascade="all, delete-orphan")
    learning_path = relationship("LearningPath", uselist=False, back_populates="query", cascade="all, delete-orphan")

class AIResponse(Base):
    __tablename__ = "ai_responses"

    response_id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("user_queries.query_id", ondelete="CASCADE"), unique=True, nullable=False)
    response_text = Column(Text, nullable=False)
    model_used = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    query = relationship("UserQuery", back_populates="ai_response")

class Quiz(Base):
    __tablename__ = "quizzes"

    quiz_id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("user_queries.query_id", ondelete="CASCADE"), nullable=False)
    question = Column(Text, nullable=False)
    option_a = Column(String, nullable=False)
    option_b = Column(String, nullable=False)
    option_c = Column(String, nullable=False)
    option_d = Column(String, nullable=False)
    correct_answer = Column(String, nullable=False)  # 'A', 'B', 'C', 'D'
    explanation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    query = relationship("UserQuery", back_populates="quizzes")

class Summary(Base):
    __tablename__ = "summaries"

    summary_id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("user_queries.query_id", ondelete="CASCADE"), unique=True, nullable=False)
    summary_text = Column(Text, nullable=False)
    keywords = Column(Text, nullable=False)  # Comma-separated or serialized
    revision_notes = Column(Text, nullable=True)
    bullet_points = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    query = relationship("UserQuery", back_populates="summary")

class LearningPath(Base):
    __tablename__ = "learning_paths"

    path_id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("user_queries.query_id", ondelete="CASCADE"), unique=True, nullable=False)
    topic = Column(String, nullable=False)
    difficulty_level = Column(String, nullable=False)
    recommended_resources = Column(Text, nullable=False)  # JSON or plain text description
    timeline = Column(String, nullable=False)
    stages_data = Column(Text, nullable=True) # Full details including weekly plans, projects etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    query = relationship("UserQuery", back_populates="learning_path")
