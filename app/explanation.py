from app.ai_service import generate_json_async

async def get_concept_explanation(topic: str) -> dict:
    """
    Explain a difficult educational topic in beginner-friendly language.
    Returns a dictionary with keys: definition, simple_explanation, example, formula, common_mistakes, summary.
    """
    prompt = f"""
    You are an expert teacher skilled at explaining complex topics to beginners.
    Explain the following topic:
    "{topic}"
    
    Guidelines:
    - Use simple, direct English.
    - Avoid technical jargon unless you define it immediately.
    - Be clear, supportive, and engaging.
    
    You must format your response as a JSON object with the following keys:
    1. "definition": A precise, simple definition of the topic.
    2. "simple_explanation": A thorough but easy-to-understand explanation using analogies or simple steps.
    3. "example": A concrete real-world example to illustrate the concept.
    4. "formula": Mathematical formula, structural notation, or code snippet (if applicable). Use "N/A" if not applicable.
    5. "common_mistakes": Common pitfalls or misunderstandings students have with this topic, and how to avoid them.
    6. "summary": A brief one-sentence summary of the core message.

    Return ONLY a valid JSON object.
    """
    
    data = await generate_json_async(prompt)
    
    return {
        "definition": data.get("definition", "Definition not available."),
        "simple_explanation": data.get("simple_explanation", "Explanation not available."),
        "example": data.get("example", "Example not available."),
        "formula": data.get("formula", "N/A"),
        "common_mistakes": data.get("common_mistakes", "No common mistakes recorded."),
        "summary": data.get("summary", "Summary not available.")
    }
