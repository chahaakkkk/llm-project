import os
from google import genai

def get_gemini_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Please set your GEMINI_API_KEY environment variable.")
    return genai.Client(api_key=api_key)

def query_gemini(client, system_instruction:str, prompt: str) -> str:
    try:
        response = client.models.generate_content(
            model = "gemini-2.5-flash",
            contents = prompt,
            config ={"system_instruction": system_instruction}

        )
        return response.text
    except Exception as e:
        return f"Error calling Gemini: {str(e)}"
    
    