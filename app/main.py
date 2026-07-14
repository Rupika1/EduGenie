from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from app.database import engine, Base
from app.routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    App lifespan context manager.
    Triggers DB tables generation on application startup.
    """
    # Create SQLite database tables automatically
    Base.metadata.create_all(bind=engine)
    yield
    # Perform cleanups on shutdown if required

app = FastAPI(
    title="EduGenie - AI Powered Educational Assistant",
    description="A production-ready full-stack educational helper utilizing Gemini AI.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for APIs
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Resolve directories dynamically relative to this file
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
static_dir = os.path.join(project_root, "static")
css_dir = os.path.join(static_dir, "css")
js_dir = os.path.join(static_dir, "js")
images_dir = os.path.join(static_dir, "images")

# Ensure static directories exist
for directory in [static_dir, css_dir, js_dir, images_dir]:
    os.makedirs(directory, exist_ok=True)

# Mount static folder for CSS, JS, and Images assets
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Include Application routes
app.include_router(router)
