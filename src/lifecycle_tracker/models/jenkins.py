"""Jenkins deployment models."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from .enums import DeploymentStatus, Environment


class JenkinsDeployment(BaseModel):
    """Jenkins deployment job."""
    id: str
    job_name: str
    build_number: int
    release_version: str  # Links to TeamCity release
    environment: Environment
    status: DeploymentStatus
    started_at: datetime
    finished_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    deployed_by: str
    commit_sha: str
    deployment_url: Optional[str] = None
