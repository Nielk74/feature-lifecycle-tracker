"""TeamCity build and release models."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from .enums import BuildStatus


class TeamCityBuild(BaseModel):
    """TeamCity build."""
    id: str
    build_number: str
    pr_id: Optional[str] = None  # Link to PR
    branch_name: str
    status: BuildStatus
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    triggered_by: str
    commit_sha: str
    test_count: Optional[int] = None
    test_passed: Optional[int] = None
    test_failed: Optional[int] = None
    build_type: str = "pr"  # "pr" or "release"


class TeamCityRelease(BaseModel):
    """TeamCity release version."""
    id: str
    version: str  # e.g., "1.2.3"
    build_id: str
    created_at: datetime
    created_by: str
    jira_keys: list[str]  # Multiple tickets in this release
    release_notes: str = ""
