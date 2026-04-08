from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field, Column, JSON

class SubtitleAsset(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    file_path: str  # Path to .srt file
    subtitle_json: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
