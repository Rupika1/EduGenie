import json
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import List, Dict, Any
import os

from app.database import get_db
from app.models import User, UserQuery, AIResponse, Quiz, Summary, LearningPath
from app.schemas import (
    UserCreate, UserLogin, UserOut, Token,
    QnARequest, QnAResponse,
    ExplainRequest, ExplainResponse,
    QuizRequest, QuizResponse, QuizQuestionOut,
    SummaryRequest, SummaryResponse,
    RoadmapRequest, RoadmapResponse,
    HistoryDetailOut, UserAdminOut, AdminAnalyticsOut
)
from app.utils import verify_password, get_password_hash, create_access_token
from app.auth import get_current_user, get_current_admin
from app.qna import get_educational_qna
from app.explanation import get_concept_explanation
from app.quiz import generate_quiz_questions
from app.summary import summarize_educational_text
from app.learning_path import generate_learning_roadmap

router = APIRouter()

# Resolve templates directory
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates_dir = os.path.join(project_root, "templates")
templates = Jinja2Templates(directory=templates_dir)

# Helper function to check if user is logged in (silent)
def get_user_optional(request: Request, db: Session) -> Optional[User]:
    token = request.cookies.get("access_token")
    if not token:
        return None
    if token.startswith("Bearer "):
        token = token.replace("Bearer ", "")
    from app.utils import decode_access_token
    payload = decode_access_token(token)
    if not payload:
        return None
    user_id = payload.get("user_id")
    if not user_id:
        return None
    return db.query(User).filter(User.user_id == user_id).first()


# ========================================================
# HTML VIEW ROUTES
# ========================================================

@router.get("/", response_class=HTMLResponse)
async def view_index(request: Request, db: Session = Depends(get_db)):
    user = get_user_optional(request, db)
    if user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/login", response_class=HTMLResponse)
async def view_login(request: Request, db: Session = Depends(get_db)):
    user = get_user_optional(request, db)
    if user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/register", response_class=HTMLResponse)
async def view_register(request: Request, db: Session = Depends(get_db)):
    user = get_user_optional(request, db)
    if user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse("register.html", {"request": request})

@router.get("/dashboard", response_class=HTMLResponse)
async def view_dashboard(request: Request, db: Session = Depends(get_db)):
    # Enforce authentication for view
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    user = get_user_optional(request, db)
    if not user:
        response = RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
        response.delete_cookie("access_token")
        return response
        
    return templates.TemplateResponse("dashboard.html", {"request": request, "user": user})


# ========================================================
# AUTHENTICATION API ROUTES
# ========================================================

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(user_in: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email is already registered."
        )
    
    # Check if it's the very first user; if so, make them an admin
    total_users = db.query(User).count()
    is_admin = 1 if total_users == 0 else 0
    
    hashed_password = get_password_hash(user_in.password)
    new_user = User(
        name=user_in.name,
        email=user_in.email,
        password_hash=hashed_password,
        is_admin=is_admin
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Registration successful", "user": {"email": new_user.email, "name": new_user.name}}

@router.post("/login")
async def login_user(response: Response, user_in: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_in.email).first()
    if not user or not verify_password(user_in.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
        
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.user_id, "is_admin": user.is_admin}
    )
    
    # Set JWT token as HTTPOnly cookie
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=7200, # 2 hours
        samesite="lax",
        secure=False  # Set to True in production with HTTPS
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "user_id": user.user_id,
            "name": user.name,
            "email": user.email,
            "is_admin": user.is_admin
        }
    }

@router.post("/logout")
async def logout_user(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Successfully logged out"}


# ========================================================
# AI SERVICES (PROTECTED API ENDPOINTS)
# ========================================================

@router.post("/ask", response_model=QnAResponse)
async def ask_question(
    req: QnARequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # Call AI service
        qna_data = await get_educational_qna(req.question)
        
        # Save query to history
        db_query = UserQuery(
            user_id=current_user.user_id,
            query_type="qna",
            query_text=req.question
        )
        db.add(db_query)
        db.commit()
        db.refresh(db_query)
        
        # Save AI Response detail
        db_response = AIResponse(
            query_id=db_query.query_id,
            response_text=json.dumps(qna_data),
            model_used="gemini-1.5-flash"
        )
        db.add(db_response)
        db.commit()
        
        return qna_data
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Q&A Generation failed: {str(e)}"
        )

@router.post("/explain", response_model=ExplainResponse)
async def explain_concept(
    req: ExplainRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        explanation_data = await get_concept_explanation(req.topic)
        
        # Save query
        db_query = UserQuery(
            user_id=current_user.user_id,
            query_type="explain",
            query_text=req.topic
        )
        db.add(db_query)
        db.commit()
        db.refresh(db_query)
        
        # Save AI response
        db_response = AIResponse(
            query_id=db_query.query_id,
            response_text=json.dumps(explanation_data),
            model_used="gemini-1.5-flash"
        )
        db.add(db_response)
        db.commit()
        
        return explanation_data
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Concept Explanation failed: {str(e)}"
        )

@router.post("/quiz", response_model=QuizResponse)
async def create_quiz(
    req: QuizRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # Generate raw questions from Gemini
        questions = await generate_quiz_questions(
            topic=req.topic,
            difficulty=req.difficulty,
            num_questions=req.num_questions
        )
        
        # Save query
        db_query = UserQuery(
            user_id=current_user.user_id,
            query_type="quiz",
            query_text=f"Topic: {req.topic} | Difficulty: {req.difficulty} | Count: {req.num_questions}"
        )
        db.add(db_query)
        db.commit()
        db.refresh(db_query)
        
        # Save to Quiz table
        quiz_items = []
        for q in questions:
            db_quiz = Quiz(
                query_id=db_query.query_id,
                question=q["question"],
                option_a=q["option_a"],
                option_b=q["option_b"],
                option_c=q["option_c"],
                option_d=q["option_d"],
                correct_answer=q["correct_answer"],
                explanation=q["explanation"]
            )
            db.add(db_quiz)
            quiz_items.append(db_quiz)
            
        db.commit()
        
        return {"questions": questions}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Quiz Generation failed: {str(e)}"
        )

@router.post("/summarize", response_model=SummaryResponse)
async def summarize_text(
    req: SummaryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        summary_data = await summarize_educational_text(req.text)
        
        # Truncate text for title of query
        short_title = req.text[:60] + "..." if len(req.text) > 60 else req.text
        
        # Save query
        db_query = UserQuery(
            user_id=current_user.user_id,
            query_type="summary",
            query_text=short_title
        )
        db.add(db_query)
        db.commit()
        db.refresh(db_query)
        
        # Save detail to Summary table
        db_summary = Summary(
            query_id=db_query.query_id,
            summary_text=summary_data["summary"],
            keywords=",".join(summary_data["keywords"]),
            bullet_points="\n".join(summary_data["bullet_points"]),
            revision_notes=summary_data["revision_notes"]
        )
        db.add(db_summary)
        db.commit()
        
        return summary_data
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Summarization failed: {str(e)}"
        )

@router.post("/roadmap", response_model=RoadmapResponse)
async def create_roadmap(
    req: RoadmapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        roadmap_data = await generate_learning_roadmap(
            topic=req.topic,
            current_level=req.current_level,
            goal=req.goal
        )
        
        # Save query
        query_text = f"Topic: {req.topic} | Level: {req.current_level} | Goal: {req.goal}"
        db_query = UserQuery(
            user_id=current_user.user_id,
            query_type="roadmap",
            query_text=query_text
        )
        db.add(db_query)
        db.commit()
        db.refresh(db_query)
        
        # Save learning roadmap table details
        db_roadmap = LearningPath(
            query_id=db_query.query_id,
            topic=req.topic,
            difficulty_level=req.current_level,
            recommended_resources=json.dumps({
                "books": roadmap_data["books"],
                "youtube_channels": roadmap_data["youtube_channels"],
                "practice_websites": roadmap_data["practice_websites"]
            }),
            timeline=roadmap_data["estimated_timeline"],
            stages_data=json.dumps({
                "beginner": roadmap_data["beginner"],
                "intermediate": roadmap_data["intermediate"],
                "advanced": roadmap_data["advanced"],
                "weekly_plan": roadmap_data["weekly_plan"],
                "projects": roadmap_data["projects"]
            })
        )
        db.add(db_roadmap)
        db.commit()
        
        return roadmap_data
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Roadmap Generation failed: {str(e)}"
        )


# ========================================================
# QUERY HISTORY API ROUTES
# ========================================================

@router.get("/history", response_model=List[HistoryDetailOut])
async def get_history(
    query_type: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        q = db.query(UserQuery).filter(UserQuery.user_id == current_user.user_id)
        
        # Filter by type
        if query_type:
            q = q.filter(UserQuery.query_type == query_type)
            
        # Search content
        if search:
            q = q.filter(UserQuery.query_text.ilike(f"%{search}%"))
            
        # Order by newest
        queries = q.order_by(UserQuery.created_at.desc()).all()
        
        results = []
        for query in queries:
            response_data = None
            
            # Format outputs depending on query type to return to frontend
            if query.query_type == "qna" and query.ai_response:
                response_data = json.loads(query.ai_response.response_text)
            elif query.query_type == "explain" and query.ai_response:
                response_data = json.loads(query.ai_response.response_text)
            elif query.query_type == "quiz" and query.quizzes:
                response_data = {
                    "questions": [{
                        "question": qz.question,
                        "option_a": qz.option_a,
                        "option_b": qz.option_b,
                        "option_c": qz.option_c,
                        "option_d": qz.option_d,
                        "correct_answer": qz.correct_answer,
                        "explanation": qz.explanation
                    } for qz in query.quizzes]
                }
            elif query.query_type == "summary" and query.summary:
                response_data = {
                    "summary": query.summary.summary_text,
                    "keywords": query.summary.keywords.split(",") if query.summary.keywords else [],
                    "bullet_points": query.summary.bullet_points.split("\n") if query.summary.bullet_points else [],
                    "revision_notes": query.summary.revision_notes
                }
            elif query.query_type == "roadmap" and query.learning_path:
                resources = json.loads(query.learning_path.recommended_resources)
                stages = json.loads(query.learning_path.stages_data)
                response_data = {
                    "beginner": stages.get("beginner"),
                    "intermediate": stages.get("intermediate"),
                    "advanced": stages.get("advanced"),
                    "weekly_plan": stages.get("weekly_plan"),
                    "projects": stages.get("projects", []),
                    "books": resources.get("books", []),
                    "youtube_channels": resources.get("youtube_channels", []),
                    "practice_websites": resources.get("practice_websites", []),
                    "estimated_timeline": query.learning_path.timeline
                }
                
            results.append({
                "query_id": query.query_id,
                "query_type": query.query_type,
                "query_text": query.query_text,
                "created_at": query.created_at,
                "response_data": response_data
            })
            
        return results
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Retrieving history failed: {str(e)}"
        )

@router.delete("/history/{query_id}")
async def delete_history_item(
    query_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(UserQuery).filter(
        UserQuery.query_id == query_id,
        UserQuery.user_id == current_user.user_id
    ).first()
    
    if not query:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="History item not found or you don't have access."
        )
        
    try:
        db.delete(query)
        db.commit()
        return {"message": "History item successfully deleted."}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete history item: {str(e)}"
        )


# ========================================================
# ADMIN PANEL ROUTES
# ========================================================

@router.get("/admin/users", response_model=List[UserAdminOut])
async def get_admin_users(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    try:
        users = db.query(User).all()
        results = []
        for u in users:
            query_count = db.query(UserQuery).filter(UserQuery.user_id == u.user_id).count()
            results.append({
                "user_id": u.user_id,
                "name": u.name,
                "email": u.email,
                "is_admin": u.is_admin,
                "created_at": u.created_at,
                "queries_count": query_count
            })
        return results
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve user accounts: {str(e)}"
        )

@router.delete("/admin/users/{user_id}")
async def delete_admin_user(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    if user_id == current_admin.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot delete your own admin account."
        )
        
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )
        
    try:
        db.delete(user)
        db.commit()
        return {"message": f"Successfully deleted user '{user.name}'."}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete user account: {str(e)}"
        )

@router.get("/admin/analytics", response_model=AdminAnalyticsOut)
async def get_admin_analytics(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    try:
        total_users = db.query(User).count()
        total_queries = db.query(UserQuery).count()
        
        # Count queries by type
        types = ['qna', 'explain', 'quiz', 'summary', 'roadmap']
        queries_by_type = {}
        for t in types:
            queries_by_type[t] = db.query(UserQuery).filter(UserQuery.query_type == t).count()
            
        # Get 5 most recent registrations
        recent_users = db.query(User).order_by(User.created_at.desc()).limit(5).all()
        
        return {
            "total_users": total_users,
            "total_queries": total_queries,
            "queries_by_type": queries_by_type,
            "recent_users": recent_users
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate system analytics: {str(e)}"
        )
