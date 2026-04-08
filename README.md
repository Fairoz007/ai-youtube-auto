# StoryShorts AI

Welcome to **StoryShorts AI**, an automated engine for creating YouTube Shorts / faceless story videos.

This application automates the entire process of video creation:
1.  **Script Generation**: Using Ollama (Llama 3 or similar).
2.  **Voice Generation**: Text-to-Speech (TTS) for narration.
3.  **Subtitle Generation**: Automatic subtitles using Faster-Whisper.
4.  **Video Assembly**: Trimming/looping background videos, overlaying subtitles, mixing narration, and adding background music.
5.  **YouTube Upload**: Automated upload to YouTube using the Data API.

## Tech Stack

- **Backend**: Python 3.11+ with FastAPI.
- **Database**: SQLModel with SQLite.
- **Background Jobs**: Celery with Redis.
- **Rendering Engine**: FFmpeg.
- **ML Services**: Faster-Whisper, Ollama.
- **Frontend**: Jinja Templates + Tailwind CSS.

## Getting Started

### Prerequisites

- **FFmpeg**: Required for video and audio processing.
- **Redis**: Required for the background job queue.
- **Ollama**: Running locally for script generation.

### Installation

1.  **Clone the repository**: (This directory)
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Setup environment**:
    ```bash
    cp .env.example .env
    ```
    (Update the `.env` file with your credentials)

4.  **Run Redis**:
    (e.g., `redis-server`)

5.  **Run Celery worker**:
    ```bash
    celery -A app.workers.worker worker --loglevel=info
    ```

6.  **Run the application**:
    ```bash
    uvicorn app.main:app --reload
    ```

## Usage

1.  Upload a collection of background videos to `/storage/videos/` and categorize them.
2.  Add background music to `/storage/music/`.
3.  Create a new project from the Dashboard.
4.  Select a story type, category, and voice.
5.  Generate the script and render the video.
6.  Upload to YouTube!

## Project Structure

- `app/`: FastAPI application code.
- `storage/`: Directory for media assets (videos, audio, output).
- `requirements.txt`: Python package dependencies.