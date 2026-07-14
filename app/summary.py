from app.ai_service import generate_json_async
from typing import Dict

async def summarize_educational_text(text: str) -> Dict:
    """
    Summarize a long educational text into key segments.
    Returns a dictionary with keys: summary, bullet_points, keywords, revision_notes.
    """
    prompt = f"""
    You are an expert summarizer of educational content.
    Summarize the following text:
    ---
    {text}
    ---
    
    You must format your response as a JSON object with the following keys:
    1. "summary": A concise paragraph summarizing the entire text.
    2. "bullet_points": A list of 4-6 key takeaways or main points.
    3. "keywords": A list of 5-8 important terms or concepts mentioned.
    4. "revision_notes": A short set of high-yield study notes or quick revision takeaways based on the text.

    Return ONLY a valid JSON object.
    """
    
    data = await generate_json_async(prompt)
    
    # Format and fallback checks
    bullet_points = data.get("bullet_points", [])
    if isinstance(bullet_points, str):
        bullet_points = [bullet_points]
        
    keywords = data.get("keywords", [])
    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(",")]
        
    return {
        "summary": data.get("summary", "Summary not available."),
        "bullet_points": bullet_points,
        "keywords": keywords,
        "revision_notes": data.get("revision_notes", "Revision notes not available.")
    }
