"""Business logic for lifecycle state computations."""

from typing import List
from ..models.lifecycle import LifecycleState
from ..models.enums import (
    LifecycleStage,
    JiraStatus,
    PRStatus,
    BuildStatus,
    DeploymentStatus,
)


class LifecycleService:
    """Business logic for lifecycle state computations."""

    @staticmethod
    def get_lifecycle_health(lifecycle: LifecycleState) -> str:
        """Determine overall health of a lifecycle."""
        if lifecycle.is_blocked:
            return "blocked"

        # Check if progressing normally
        if lifecycle.current_stage == LifecycleStage.DEPLOYMENT:
            latest_env = lifecycle.latest_deployment_env
            if latest_env == "STG":
                return "healthy"
            elif latest_env in ["DEV", "UAT"]:
                return "progressing"

        if lifecycle.current_stage == LifecycleStage.JIRA:
            if lifecycle.jira_ticket.status in [JiraStatus.BACKLOG, JiraStatus.TODO]:
                return "not_started"

        return "in_progress"

    @staticmethod
    def get_blockers(lifecycle: LifecycleState) -> List[str]:
        """Get list of blocking issues."""
        blockers = []

        # Check failed builds
        for build in lifecycle.builds:
            if build.status == BuildStatus.FAILED:
                blockers.append(f"Build {build.build_number} failed")

        # Check failed deployments
        for deployment in lifecycle.deployments:
            if deployment.status == DeploymentStatus.FAILED:
                blockers.append(
                    f"Deployment to {deployment.environment.value.upper()} failed"
                )

        # Check PR approval status
        for pr in lifecycle.pull_requests:
            if pr.status == PRStatus.OPEN and pr.approvals < pr.required_approvals:
                blockers.append(
                    f"PR needs {pr.required_approvals - pr.approvals} more approval(s)"
                )

        return blockers

    @staticmethod
    def get_next_action(lifecycle: LifecycleState) -> str:
        """Suggest next action for the lifecycle."""
        stage = lifecycle.current_stage

        if stage == LifecycleStage.JIRA:
            if not lifecycle.branches:
                return "Create branch to start development"
            return "Branch exists, create pull request"

        if stage == LifecycleStage.BRANCH:
            if not lifecycle.pull_requests:
                return "Create pull request"
            return "Wait for PR review"

        if stage == LifecycleStage.PR:
            pr = lifecycle.pull_requests[0]
            if pr.approvals < pr.required_approvals:
                return f"Need {pr.required_approvals - pr.approvals} more approval(s)"
            if not lifecycle.builds:
                return "Trigger build"
            build = lifecycle.builds[-1]
            if build.status == BuildStatus.SUCCESS:
                return "Merge PR"
            elif build.status == BuildStatus.FAILED:
                return "Fix build failures"
            return "Wait for build to complete"

        if stage == LifecycleStage.BUILD:
            if not lifecycle.release:
                return "Create release"
            return "Deploy to DEV"

        if stage == LifecycleStage.RELEASE:
            return "Deploy to DEV"

        if stage == LifecycleStage.DEPLOYMENT:
            latest_env = lifecycle.latest_deployment_env
            if latest_env == "DEV":
                return "Deploy to UAT"
            elif latest_env == "UAT":
                return "Deploy to REG"
            elif latest_env == "REG":
                return "Deploy to STG"
            elif latest_env == "STG":
                return "Ready for production"

        return "Unknown"
