from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.job import Job
from app.schemas.job import JobResponse

router = APIRouter()


@router.get("", response_model=List[JobResponse])
async def list_jobs(
    source: Optional[str] = None,
    remote: Optional[bool] = None,
    skill: Optional[str] = Query(
        default=None,
        description="Case-insensitive search in title, company, description, and requirements",
    ),
    limit: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(Job).order_by(Job.discovered_at.desc()).limit(limit)
    if source:
        query = query.where(Job.source.ilike(f"%{source}%"))
    if remote is not None:
        query = query.where(Job.remote == remote)
    if skill:
        needle = f"%{skill}%"
        query = query.where(
            Job.title.ilike(needle) | Job.company.ilike(needle) | Job.description.ilike(needle)
        )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
