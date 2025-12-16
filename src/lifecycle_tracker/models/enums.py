"""Enumerations for lifecycle states."""

from enum import Enum


class JiraStatus(str, Enum):
    """JIRA ticket status."""
    BACKLOG = "backlog"
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"
    CLOSED = "closed"


class BranchStatus(str, Enum):
    """Git branch status."""
    ACTIVE = "active"
    MERGED = "merged"
    ABANDONED = "abandoned"


class PRStatus(str, Enum):
    """Pull request status."""
    OPEN = "open"
    APPROVED = "approved"
    MERGED = "merged"
    DECLINED = "declined"


class BuildStatus(str, Enum):
    """TeamCity build status."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DeploymentStatus(str, Enum):
    """Jenkins deployment status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"


class Environment(str, Enum):
    """Deployment environments."""
    DEV = "dev"
    UAT = "uat"
    REG = "reg"
    STG = "stg"
    PROD = "prod"


class LifecycleStage(str, Enum):
    """Stages in the feature lifecycle."""
    JIRA = "jira"
    BRANCH = "branch"
    PR = "pr"
    BUILD = "build"
    RELEASE = "release"
    DEPLOYMENT = "deployment"
