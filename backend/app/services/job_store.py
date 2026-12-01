import hashlib
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit

from sqlalchemy import select

from app.models.job import Job


def canonicalize_url(url: str) -> str:
    parts = urlsplit(str(url).strip())
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), parts.query, ""))


def make_dedupe_key(source: str, source_url: str) -> str:
    value = f"{source.strip().lower()}|{canonicalize_url(source_url)}"
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


async def upsert_job(db, data: dict) -> tuple[Job, bool]:
    source = str(data["source"]).strip()
    source_url = canonicalize_url(str(data["source_url"]))
    key = make_dedupe_key(source, source_url)
    result = await db.execute(select(Job).where(Job.dedupe_key == key))
    job = result.scalar_one_or_none()
    created = job is None
    if job is None:
        job = Job(dedupe_key=key, source=source, source_url=source_url)
        db.add(job)

    allowed = {
        "title", "company", "location", "remote", "employment_type",
        "salary_min", "salary_max", "description", "requirements", "posted_at",
    }
    for field in allowed:
        if field in data and data[field] is not None:
            setattr(job, field, data[field])
    job.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    if created:
        job.discovered_at = datetime.now(timezone.utc).replace(tzinfo=None)
    await db.commit()
    await db.refresh(job)
    return job, created
