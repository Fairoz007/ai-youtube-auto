from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field

class VideoAsset(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    file_path: str
    category: str  # horror, mystery, city-night, airplane, aesthetic, random
    duration: float
    usage_count: int = 0
    last_used_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
