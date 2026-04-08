from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field

class AudioAsset(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    file_path: str
    duration: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
