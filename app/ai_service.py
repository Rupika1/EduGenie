import json
import google.generativeai as genai
from app.config import settings

def configure_gemini():
    """Configure the Google Generative AI client using settings."""
    api_key = settings.GEMINI_API_KEY
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        raise ValueError(
            "Gemini API key is missing or not configured. "
            "Please add your GEMINI_API_KEY to the .env file."
        )
    genai.configure(api_key=api_key)

async def generate_text_async(prompt: str, model_name: str = "gemini-1.5-flash") -> str:
    """
    Generate text asynchronously using Google Gemini.
    """
    configure_gemini()
    model = genai.GenerativeModel(model_name)
    response = await model.generate_content_async(prompt)
    if not response.text:
        raise Exception("Gemini returned an empty response.")
    return response.text

async def generate_json_async(prompt: str, model_name: str = "gemini-1.5-flash") -> dict:
    """
    Generate JSON content asynchronously by setting the response MIME type.
    """
    configure_gemini()
    model = genai.GenerativeModel(model_name)
    
    # Configure generation for JSON mode
    generation_config = {
        "response_mime_type": "application/json"
    }
    
    response = await model.generate_content_async(
        prompt, 
        generation_config=generation_config
    )
    
    try:
        data = json.loads(response.text)
        return data
    except json.JSONDecodeError as e:
        # Fallback parsing in case of subtle formatting issues
        cleaned_text = response.text.strip()
        if cleaned_text.startswith("```json"):
            cleaned_text = cleaned_text[7:]
        if cleaned_text.endswith("```"):
            cleaned_text = cleaned_text[:-3]
        
        try:
            return json.loads(cleaned_text.strip())
        except Exception:
            raise Exception(f"Failed to parse Gemini output as JSON. Original error: {str(e)}. Output was: {response.text}")
