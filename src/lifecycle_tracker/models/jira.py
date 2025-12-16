"""JIRA ticket models."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from .enums import JiraStatus


class JiraTicket(BaseModel):
    """JIRA ticket/issue."""
    id: str
    key: str  # e.g., "PROJ-123"
    summary: str
    description: str
    status: JiraStatus
    assignee: Optional[str] = None
    reporter: str
    created_at: datetime
    updated_at: datetime
    story_points: Optional[int] = None
    priority: str = "Medium"
    labels: list[str] = Field(default_factory=list)
