from app.ai_service import generate_json_async
from typing import List, Dict

async def generate_quiz_questions(topic: str, difficulty: str, num_questions: int) -> List[Dict]:
    """
    Generate multiple-choice questions (MCQs) for a quiz on a given topic and difficulty.
    Returns a list of dictionaries matching the database model for Quizzes.
    """
    prompt = f"""
    You are an expert exam designer. Create a multiple-choice quiz on the topic:
    "{topic}"
    
    Specifications:
    - Difficulty level: {difficulty}
    - Total questions to generate: {num_questions}
    - Make questions challenging but fair, based on the difficulty level.
    
    You must format your response as a JSON array of objects. Each object must have exactly the following structure:
    {{
        "question": "The quiz question text.",
        "options": [
            "Option A text",
            "Option B text",
            "Option C text",
            "Option D text"
        ],
        "answer": "A",
        "explanation": "Detailed explanation of why this answer is correct."
    }}
    
    Important: The "options" list must contain exactly 4 options. 
    The "answer" must be a single character: either "A", "B", "C", or "D" corresponding to the options index 0, 1, 2, or 3 respectively.

    Return ONLY the JSON array.
    """
    
    raw_data = await generate_json_async(prompt)
    
    # Ensure it's a list
    if not isinstance(raw_data, list):
        if isinstance(raw_data, dict) and "questions" in raw_data:
            raw_data = raw_data["questions"]
        else:
            raise Exception("Gemini did not return a list of questions.")
            
    processed_questions = []
    for item in raw_data:
        options = item.get("options", [])
        if not isinstance(options, list) or len(options) < 4:
            # Pad options if less than 4
            options = (options + ["Option 1", "Option 2", "Option 3", "Option 4"])[:4]
            
        correct_char = str(item.get("answer", "A")).strip().upper()
        if correct_char not in ["A", "B", "C", "D"]:
            # Check if correct_char matches the content of any option
            if correct_char in options:
                idx = options.index(correct_char)
                correct_char = ["A", "B", "C", "D"][idx]
            else:
                correct_char = "A"
                
        processed_questions.append({
            "question": item.get("question", "Sample Question?"),
            "option_a": options[0],
            "option_b": options[1],
            "option_c": options[2],
            "option_d": options[3],
            "correct_answer": correct_char,
            "explanation": item.get("explanation", "No explanation provided.")
        })
        
    return processed_questions
