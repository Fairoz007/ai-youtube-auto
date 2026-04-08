import os
import uuid
import requests
from ..config import settings

def generate_voice(script: str, voice_type: str) -> str:
    """
    Generates narration audio file from a script.
    
    This is a placeholder for XTTS / Coqui TTS or similar high-quality narrators.
    Returns path to the generated MP3 file.
    """
    audio_filename = f"{uuid.uuid4()}.mp3"
    audio_path = os.path.join(settings.AUDIO_DIR, audio_filename)
    
    # Placeholder: Integration with local Coqui TTS API / XTTS
    # In a real environment, you'd call a local or remote microservice
    # Example for Coqui TTS local CLI or API:
    # try:
    #     command = f'tts --text "{script}" --model_name "tts_models/en/vctk/vits" --out_path {audio_path}'
    #     os.system(command)
    # except Exception as e:
    #     print(f"Error generating voice: {e}")
    
    # FOR MVP: Using a dummy or simple fallback if available
    # Here we simulate the generation
    print(f"Generating voice for script with type '{voice_type}'...")
    
    # In practice, you might use gTTS as a fallback or return an error if TTS is not setup.
    from gtts import gTTS
    try:
        tts = gTTS(text=script, lang='en')
        tts.save(audio_path)
    except Exception as e:
        print(f"TTS Error: {e}")
        # Create silent file if all fails to prevent render crash
        import subprocess
        subprocess.run(['ffmpeg', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', '10', '-q:a', '9', '-acodec', 'libmp3lame', audio_path], check=True)
        
    return audio_path

def get_audio_duration(audio_path: str) -> float:
    """
    Returns duration of audio file in seconds using FFmpeg.
    """
    import subprocess
    import json
    
    cmd = [
        'ffprobe', '-v', 'quiet', '-print_format', 'json', 
        '-show_format', '-show_streams', audio_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    data = json.loads(result.stdout)
    return float(data['format']['duration'])
