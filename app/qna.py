import json
from app.ai_service import generate_json_async

async def get_educational_qna(question: str) -> dict:
    """
    Generate a complete Q&A response for educational questions.
    Returns a dictionary with keys: answer, explanation, interesting_fact, related_topics.
    """
    prompt = f"""
    You are a friendly, highly intelligent educational tutor.
    Address the following question/topic:
    "{question}"
    
    You must format your response as a JSON object with the following keys:
    1. "answer": The direct, clear, and accurate answer to the question.
    2. "explanation": A thorough, easy-to-follow explanation that breaks down the concepts.
    3. "interesting_fact": A fun, engaging, or surprising fact about this topic to stimulate curiosity.
    4. "related_topics": A list of 3-4 related educational topics/keywords the user should search or learn next.

    Return ONLY a valid JSON object.
    """
    
    data = await generate_json_async(prompt)
    
    # Validation and default values fallback
    return {
        "answer": data.get("answer", "Answer not available."),
        "explanation": data.get("explanation", "Explanation not available."),
        "interesting_fact": data.get("interesting_fact", "No interesting facts available for this topic."),
        "related_topics": data.get("related_topics", [])
    }
