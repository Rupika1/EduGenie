from app.ai_service import generate_json_async
from typing import Dict

async def generate_learning_roadmap(topic: str, current_level: str, goal: str) -> Dict:
    """
    Generate a personalized learning roadmap for a student.
    Returns a dictionary with keys: beginner, intermediate, advanced, weekly_plan, projects, books, youtube_channels, practice_websites, estimated_timeline.
    """
    prompt = f"""
    You are an expert curriculum designer and career advisor.
    Create a highly personalized learning roadmap for the following:
    - Topic to learn: "{topic}"
    - Current Level of the student: "{current_level}"
    - Student Goal: "{goal}"
    
    You must format your response as a JSON object with the following keys:
    1. "beginner": Core concepts and skills for the beginner stage.
    2. "intermediate": Key milestones and technologies for the intermediate stage.
    3. "advanced": Advanced techniques, tools, and systems for mastery.
    4. "weekly_plan": A suggested week-by-week plan detailing what to cover (e.g. Week 1: X, Week 2: Y).
    5. "projects": A list of 3 practical projects (one simple, one medium, one advanced) the student should build.
    6. "books": A list of 2-3 recommended books or reading resources.
    7. "youtube_channels": A list of 2-3 YouTube channels or online creators teaching this.
    8. "practice_websites": A list of 2-3 interactive websites or platforms for practical exercises.
    9. "estimated_timeline": Total estimated time to reach the goal (e.g. "3 months at 10 hours/week").

    Return ONLY a valid JSON object.
    """
    
    data = await generate_json_async(prompt)
    
    def ensure_list(val) -> list:
        if isinstance(val, list):
            return val
        if isinstance(val, str):
            return [v.strip() for v in val.split("\n") if v.strip()]
        return []
        
    return {
        "beginner": data.get("beginner", "Beginner syllabus not available."),
        "intermediate": data.get("intermediate", "Intermediate syllabus not available."),
        "advanced": data.get("advanced", "Advanced syllabus not available."),
        "weekly_plan": data.get("weekly_plan", "Weekly plan not available."),
        "projects": ensure_list(data.get("projects")),
        "books": ensure_list(data.get("books")),
        "youtube_channels": ensure_list(data.get("youtube_channels")),
        "practice_websites": ensure_list(data.get("practice_websites")),
        "estimated_timeline": data.get("estimated_timeline", "Timeline not available.")
    }
