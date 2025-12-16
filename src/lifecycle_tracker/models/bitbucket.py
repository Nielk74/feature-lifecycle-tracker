"""Bitbucket branch and pull request models."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from .enums import BranchStatus, PRStatus


class Branch(BaseModel):
    """Git branch."""
    id: str
    name: str
    jira_key: str  # Link to JIRA ticket
    created_at: datetime
    created_by: str
    status: BranchStatus
    last_commit_sha: Optional[str] = None
    last_commit_message: Optional[str] = None
    last_commit_at: Optional[datetime] = None


class PullRequest(BaseModel):
    """Bitbucket pull request."""
    id: str
    title: str
    branch_id: str  # Link to branch
    source_branch: str
    target_branch: str = "main"
    status: PRStatus
    author: str
    created_at: datetime
    updated_at: datetime
    merged_at: Optional[datetime] = None
    reviewers: list[str] = Field(default_factory=list)
    approvals: int = 0
    required_approvals: int = 2
    description: str = ""
    build_id: Optional[str] = None  # Link to TeamCity build
