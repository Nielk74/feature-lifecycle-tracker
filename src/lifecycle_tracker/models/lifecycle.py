"""Lifecycle aggregation model."""

from typing import Optional
from pydantic import BaseModel, Field
from .jira import JiraTicket
from .bitbucket import Branch, PullRequest
from .teamcity import TeamCityBuild, TeamCityRelease
from .jenkins import JenkinsDeployment
from .enums import LifecycleStage, BuildStatus, DeploymentStatus


class LifecycleState(BaseModel):
    """Aggregated view of a feature's complete lifecycle."""

    jira_ticket: JiraTicket
    branches: list[Branch] = Field(default_factory=list)
    pull_requests: list[PullRequest] = Field(default_factory=list)
    builds: list[TeamCityBuild] = Field(default_factory=list)
    release: Optional[TeamCityRelease] = None
    deployments: list[JenkinsDeployment] = Field(default_factory=list)

    @property
    def current_stage(self) -> LifecycleStage:
        """Determine the furthest stage reached in the lifecycle."""
        if self.deployments:
            return LifecycleStage.DEPLOYMENT
        if self.release:
            return LifecycleStage.RELEASE
        if self.builds:
            return LifecycleStage.BUILD
        if self.pull_requests:
            return LifecycleStage.PR
        if self.branches:
            return LifecycleStage.BRANCH
        return LifecycleStage.JIRA

    @property
    def latest_deployment_env(self) -> Optional[str]:
        """Get the latest environment deployed to (highest in progression)."""
        if not self.deployments:
            return None

        # Filter successful deployments only
        successful_deployments = [
            d for d in self.deployments
            if d.status == DeploymentStatus.SUCCESS
        ]
        if not successful_deployments:
            return None

        # Environment progression order
        env_order = ["dev", "uat", "reg", "stg", "prod"]
        deployed_envs = [d.environment.value for d in successful_deployments]

        # Find the highest environment in the progression
        for env in reversed(env_order):
            if env in deployed_envs:
                return env.upper()

        return None

    @property
    def is_blocked(self) -> bool:
        """Check if lifecycle is blocked by failures."""
        # Check for failed builds
        for build in self.builds:
            if build.status == BuildStatus.FAILED:
                return True

        # Check for failed deployments
        for deployment in self.deployments:
            if deployment.status == DeploymentStatus.FAILED:
                return True

        return False
