from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class JobCreate(BaseModel):
    source: str = Field(min_length=1, max_length=200)
    source_url: HttpUrl
    title: str = Field(min_length=1, max_length=500)
    company: str = Field(min_length=1, max_length=300)
    location: Optional[str] = None
    remote: bool = False
    employment_type: Optional[str] = None
    salary_min: Optional[int] = Field(default=None, ge=0)
    salary_max: Optional[int] = Field(default=None, ge=0)
    description: Optional[str] = None
    requirements: List[str] = []
    posted_at: Optional[datetime] = None


class JobResponse(JobCreate):
    id: str
    dedupe_key: str
    discovered_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
