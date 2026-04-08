import ollama
from ..config import settings
from typing import Optional

def generate_story_script(prompt: str, story_type: str, duration: int) -> str:
    """
    Generates a story script using the local Ollama API.
    """
    system_prompt = f"""
    You are a professional storyteller specializing in YouTube Shorts and TikTok viral stories.
    Create a compelling {story_type} story that lasts approximately {duration} seconds when spoken (about {duration * 2.5} words).
    
    Structure:
    1. Hook: Start with a strong opening line.
    2. Body: Build suspense or engagement.
    3. Ending: A twist, lesson, or cliffhanger.
    
    Output ONLY the story text, no titles or extra dialogue.
    """
    
    user_prompt = f"Topic: {prompt}" if prompt else f"Create a viral {story_type} story."
    
    try:
        response = ollama.chat(model=settings.OLLAMA_MODEL, messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt},
        ])
        return response['message']['content'].strip()
    except Exception as e:
        print(f"Error generating script: {e}")
        return f"Once upon a time in a {story_type} world... (Auto-generated placeholder due to error)"

def get_script_title(script: str) -> str:
    """
    Extracts a short title from the script.
    """
    try:
        response = ollama.chat(model=settings.OLLAMA_MODEL, messages=[
            {'role': 'user', 'content': f"Generate a 3-5 word catchy title for this story: {script[:200]}"},
        ])
        return response['message']['content'].strip().replace('"', '')
    except:
        return "New Viral Story"
