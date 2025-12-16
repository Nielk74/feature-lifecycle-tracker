"""Generate realistic mock data for lifecycle tracker."""

from datetime import datetime, timedelta
import random
from typing import List
from ..models.jira import JiraTicket
from ..models.bitbucket import Branch, PullRequest
from ..models.teamcity import TeamCityBuild, TeamCityRelease
from ..models.jenkins import JenkinsDeployment
from ..models.lifecycle import LifecycleState
from ..models.enums import (
    JiraStatus,
    BranchStatus,
    PRStatus,
    BuildStatus,
    DeploymentStatus,
    Environment,
)


class MockDataGenerator:
    """Generate realistic mock data covering various lifecycle states."""

    def __init__(self, seed: int = 42):
        random.seed(seed)
        self.ticket_counter = 100
        self.build_counter = 1000
        self.deployment_counter = 5000

    def generate_dataset(self) -> List[LifecycleState]:
        """Generate a diverse set of lifecycle states."""
        lifecycles = []

        # Scenario 1: Complete lifecycle (JIRA -> STG)
        lifecycles.append(self._create_complete_lifecycle())

        # Scenario 2: Stuck in PR review (builds passing)
        lifecycles.append(self._create_pr_review_lifecycle())

        # Scenario 3: Failed build blocking PR merge
        lifecycles.append(self._create_failed_build_lifecycle())

        # Scenario 4: Released but not deployed
        lifecycles.append(self._create_released_not_deployed_lifecycle())

        # Scenario 5: Deployed to DEV only
        lifecycles.append(self._create_dev_only_lifecycle())

        # Scenario 6: Multiple branches/PRs for same ticket
        lifecycles.append(self._create_multiple_branches_lifecycle())

        # Scenario 7: Failed deployment blocking progress
        lifecycles.append(self._create_failed_deployment_lifecycle())

        # Scenario 8: Just created, no branches yet
        lifecycles.append(self._create_new_ticket_lifecycle())

        # Scenario 9: Branch created but no PR
        lifecycles.append(self._create_branch_no_pr_lifecycle())

        # Scenario 10: Deployed through all environments
        lifecycles.append(self._create_fully_deployed_lifecycle())

        return lifecycles

    def _create_complete_lifecycle(self) -> LifecycleState:
        """JIRA -> Branch -> PR -> Build -> Release -> Deployed to STG."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Implement user authentication feature",
            description="Add OAuth2 authentication with Google and GitHub providers",
            status=JiraStatus.DONE,
            assignee="alice.developer",
            reporter="bob.manager",
            created_at=now - timedelta(days=14),
            updated_at=now - timedelta(days=1),
            story_points=8,
            priority="High",
            labels=["authentication", "security"],
        )

        branch = Branch(
            id=f"branch_{jira_key}",
            name=f"feature/{jira_key}-oauth-auth",
            jira_key=jira_key,
            created_at=now - timedelta(days=12),
            created_by="alice.developer",
            status=BranchStatus.MERGED,
            last_commit_sha="a1b2c3d4",
            last_commit_message="Add OAuth2 providers",
            last_commit_at=now - timedelta(days=2),
        )

        pr = PullRequest(
            id=f"pr_{jira_key}",
            title=f"[{jira_key}] Implement user authentication",
            branch_id=branch.id,
            source_branch=branch.name,
            status=PRStatus.MERGED,
            author="alice.developer",
            created_at=now - timedelta(days=10),
            updated_at=now - timedelta(days=2),
            merged_at=now - timedelta(days=2),
            reviewers=["charlie.senior", "diana.lead"],
            approvals=2,
            description="Implements OAuth2 with Google and GitHub",
        )

        build = TeamCityBuild(
            id=f"build_{self.build_counter}",
            build_number=f"#{self.build_counter}",
            pr_id=pr.id,
            branch_name=branch.name,
            status=BuildStatus.SUCCESS,
            started_at=now - timedelta(days=10, hours=2),
            finished_at=now - timedelta(days=10, hours=1, minutes=45),
            duration_seconds=900,
            triggered_by="alice.developer",
            commit_sha=branch.last_commit_sha,
            test_count=150,
            test_passed=150,
            test_failed=0,
            build_type="pr",
        )
        self.build_counter += 1

        release = TeamCityRelease(
            id=f"release_1.5.0",
            version="1.5.0",
            build_id=build.id,
            created_at=now - timedelta(days=2),
            created_by="bob.manager",
            jira_keys=[jira_key],
            release_notes="Added OAuth2 authentication",
        )

        deployments = [
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter}",
                job_name="deploy-to-dev",
                build_number=100,
                release_version="1.5.0",
                environment=Environment.DEV,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(days=2, hours=1),
                finished_at=now - timedelta(days=2, hours=0, minutes=50),
                duration_seconds=600,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://dev.example.com",
            ),
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter + 1}",
                job_name="deploy-to-uat",
                build_number=101,
                release_version="1.5.0",
                environment=Environment.UAT,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(days=1, hours=12),
                finished_at=now - timedelta(days=1, hours=11, minutes=45),
                duration_seconds=900,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://uat.example.com",
            ),
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter + 2}",
                job_name="deploy-to-reg",
                build_number=102,
                release_version="1.5.0",
                environment=Environment.REG,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(hours=18),
                finished_at=now - timedelta(hours=17, minutes=40),
                duration_seconds=1200,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://reg.example.com",
            ),
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter + 3}",
                job_name="deploy-to-stg",
                build_number=103,
                release_version="1.5.0",
                environment=Environment.STG,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(hours=6),
                finished_at=now - timedelta(hours=5, minutes=30),
                duration_seconds=1800,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://stg.example.com",
            ),
        ]
        self.deployment_counter += 4

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch],
            pull_requests=[pr],
            builds=[build],
            release=release,
            deployments=deployments,
        )

    def _create_pr_review_lifecycle(self) -> LifecycleState:
        """Stuck in PR review with builds passing."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Add dark mode theme toggle",
            description="Implement dark mode UI theme with user preference storage",
            status=JiraStatus.IN_REVIEW,
            assignee="bob.developer",
            reporter="alice.manager",
            created_at=now - timedelta(days=8),
            updated_at=now - timedelta(hours=3),
            story_points=5,
            priority="Medium",
            labels=["ui", "enhancement"],
        )

        branch = Branch(
            id=f"branch_{jira_key}",
            name=f"feature/{jira_key}-dark-mode",
            jira_key=jira_key,
            created_at=now - timedelta(days=6),
            created_by="bob.developer",
            status=BranchStatus.ACTIVE,
            last_commit_sha="b2c3d4e5",
            last_commit_message="Add theme toggle component",
            last_commit_at=now - timedelta(hours=4),
        )

        pr = PullRequest(
            id=f"pr_{jira_key}",
            title=f"[{jira_key}] Add dark mode theme toggle",
            branch_id=branch.id,
            source_branch=branch.name,
            status=PRStatus.OPEN,
            author="bob.developer",
            created_at=now - timedelta(days=5),
            updated_at=now - timedelta(hours=3),
            reviewers=["alice.developer", "charlie.senior", "diana.lead"],
            approvals=1,
            required_approvals=2,
            description="Adds dark mode with localStorage persistence",
        )

        build = TeamCityBuild(
            id=f"build_{self.build_counter}",
            build_number=f"#{self.build_counter}",
            pr_id=pr.id,
            branch_name=branch.name,
            status=BuildStatus.SUCCESS,
            started_at=now - timedelta(hours=4, minutes=30),
            finished_at=now - timedelta(hours=4, minutes=15),
            duration_seconds=900,
            triggered_by="bob.developer",
            commit_sha=branch.last_commit_sha,
            test_count=120,
            test_passed=120,
            test_failed=0,
            build_type="pr",
        )
        self.build_counter += 1

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch],
            pull_requests=[pr],
            builds=[build],
        )

    def _create_failed_build_lifecycle(self) -> LifecycleState:
        """Failed build blocking PR merge."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Fix payment processing bug",
            description="Resolve issue with duplicate payment charges",
            status=JiraStatus.IN_PROGRESS,
            assignee="charlie.developer",
            reporter="customer.support",
            created_at=now - timedelta(days=3),
            updated_at=now - timedelta(hours=1),
            story_points=3,
            priority="Critical",
            labels=["bug", "payments"],
        )

        branch = Branch(
            id=f"branch_{jira_key}",
            name=f"bugfix/{jira_key}-payment-duplicate",
            jira_key=jira_key,
            created_at=now - timedelta(days=2),
            created_by="charlie.developer",
            status=BranchStatus.ACTIVE,
            last_commit_sha="c3d4e5f6",
            last_commit_message="Add idempotency key check",
            last_commit_at=now - timedelta(hours=2),
        )

        pr = PullRequest(
            id=f"pr_{jira_key}",
            title=f"[{jira_key}] Fix payment processing bug",
            branch_id=branch.id,
            source_branch=branch.name,
            status=PRStatus.OPEN,
            author="charlie.developer",
            created_at=now - timedelta(days=1),
            updated_at=now - timedelta(hours=1),
            reviewers=["diana.lead"],
            approvals=0,
            required_approvals=1,
            description="Prevents duplicate charges with idempotency keys",
        )

        build = TeamCityBuild(
            id=f"build_{self.build_counter}",
            build_number=f"#{self.build_counter}",
            pr_id=pr.id,
            branch_name=branch.name,
            status=BuildStatus.FAILED,
            started_at=now - timedelta(hours=2, minutes=15),
            finished_at=now - timedelta(hours=2),
            duration_seconds=900,
            triggered_by="charlie.developer",
            commit_sha=branch.last_commit_sha,
            test_count=180,
            test_passed=175,
            test_failed=5,
            build_type="pr",
        )
        self.build_counter += 1

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch],
            pull_requests=[pr],
            builds=[build],
        )

    def _create_released_not_deployed_lifecycle(self) -> LifecycleState:
        """Released but not yet deployed."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Add export to CSV functionality",
            description="Allow users to export data tables to CSV format",
            status=JiraStatus.DONE,
            assignee="diana.developer",
            reporter="product.manager",
            created_at=now - timedelta(days=10),
            updated_at=now - timedelta(hours=12),
            story_points=5,
            priority="Medium",
            labels=["feature", "export"],
        )

        branch = Branch(
            id=f"branch_{jira_key}",
            name=f"feature/{jira_key}-csv-export",
            jira_key=jira_key,
            created_at=now - timedelta(days=8),
            created_by="diana.developer",
            status=BranchStatus.MERGED,
            last_commit_sha="d4e5f6g7",
            last_commit_message="Implement CSV export",
            last_commit_at=now - timedelta(days=1),
        )

        pr = PullRequest(
            id=f"pr_{jira_key}",
            title=f"[{jira_key}] Add export to CSV functionality",
            branch_id=branch.id,
            source_branch=branch.name,
            status=PRStatus.MERGED,
            author="diana.developer",
            created_at=now - timedelta(days=6),
            updated_at=now - timedelta(days=1),
            merged_at=now - timedelta(days=1),
            reviewers=["alice.senior", "bob.lead"],
            approvals=2,
            description="CSV export with configurable column selection",
        )

        build = TeamCityBuild(
            id=f"build_{self.build_counter}",
            build_number=f"#{self.build_counter}",
            pr_id=pr.id,
            branch_name=branch.name,
            status=BuildStatus.SUCCESS,
            started_at=now - timedelta(days=6, hours=2),
            finished_at=now - timedelta(days=6, hours=1, minutes=45),
            duration_seconds=900,
            triggered_by="diana.developer",
            commit_sha=branch.last_commit_sha,
            test_count=95,
            test_passed=95,
            test_failed=0,
            build_type="pr",
        )
        self.build_counter += 1

        release = TeamCityRelease(
            id=f"release_1.6.0",
            version="1.6.0",
            build_id=build.id,
            created_at=now - timedelta(hours=12),
            created_by="product.manager",
            jira_keys=[jira_key],
            release_notes="Added CSV export functionality",
        )

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch],
            pull_requests=[pr],
            builds=[build],
            release=release,
        )

    def _create_dev_only_lifecycle(self) -> LifecycleState:
        """Deployed to DEV only."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Update notification email templates",
            description="Refresh email templates with new branding",
            status=JiraStatus.DONE,
            assignee="emily.developer",
            reporter="marketing.team",
            created_at=now - timedelta(days=7),
            updated_at=now - timedelta(hours=18),
            story_points=3,
            priority="Low",
            labels=["email", "branding"],
        )

        branch = Branch(
            id=f"branch_{jira_key}",
            name=f"feature/{jira_key}-email-templates",
            jira_key=jira_key,
            created_at=now - timedelta(days=5),
            created_by="emily.developer",
            status=BranchStatus.MERGED,
            last_commit_sha="e5f6g7h8",
            last_commit_message="Update email templates",
            last_commit_at=now - timedelta(days=1, hours=6),
        )

        pr = PullRequest(
            id=f"pr_{jira_key}",
            title=f"[{jira_key}] Update notification email templates",
            branch_id=branch.id,
            source_branch=branch.name,
            status=PRStatus.MERGED,
            author="emily.developer",
            created_at=now - timedelta(days=3),
            updated_at=now - timedelta(days=1, hours=6),
            merged_at=now - timedelta(days=1, hours=6),
            reviewers=["alice.developer"],
            approvals=1,
            description="New email templates matching brand guidelines",
        )

        build = TeamCityBuild(
            id=f"build_{self.build_counter}",
            build_number=f"#{self.build_counter}",
            pr_id=pr.id,
            branch_name=branch.name,
            status=BuildStatus.SUCCESS,
            started_at=now - timedelta(days=3, hours=2),
            finished_at=now - timedelta(days=3, hours=1, minutes=50),
            duration_seconds=600,
            triggered_by="emily.developer",
            commit_sha=branch.last_commit_sha,
            test_count=45,
            test_passed=45,
            test_failed=0,
            build_type="pr",
        )
        self.build_counter += 1

        release = TeamCityRelease(
            id=f"release_1.6.1",
            version="1.6.1",
            build_id=build.id,
            created_at=now - timedelta(days=1),
            created_by="emily.developer",
            jira_keys=[jira_key],
            release_notes="Updated email templates",
        )

        deployment = JenkinsDeployment(
            id=f"deploy_{self.deployment_counter}",
            job_name="deploy-to-dev",
            build_number=200,
            release_version="1.6.1",
            environment=Environment.DEV,
            status=DeploymentStatus.SUCCESS,
            started_at=now - timedelta(hours=20),
            finished_at=now - timedelta(hours=19, minutes=50),
            duration_seconds=600,
            deployed_by="jenkins-auto",
            commit_sha=branch.last_commit_sha,
            deployment_url="https://dev.example.com",
        )
        self.deployment_counter += 1

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch],
            pull_requests=[pr],
            builds=[build],
            release=release,
            deployments=[deployment],
        )

    def _create_multiple_branches_lifecycle(self) -> LifecycleState:
        """Multiple branches/PRs for same ticket."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Refactor database connection pooling",
            description="Improve connection pool management and error handling",
            status=JiraStatus.IN_PROGRESS,
            assignee="frank.developer",
            reporter="ops.team",
            created_at=now - timedelta(days=15),
            updated_at=now - timedelta(hours=6),
            story_points=13,
            priority="High",
            labels=["refactoring", "database", "performance"],
        )

        # First branch (abandoned approach)
        branch1 = Branch(
            id=f"branch_{jira_key}_v1",
            name=f"feature/{jira_key}-pooling-v1",
            jira_key=jira_key,
            created_at=now - timedelta(days=12),
            created_by="frank.developer",
            status=BranchStatus.ABANDONED,
            last_commit_sha="f6g7h8i9",
            last_commit_message="Initial pooling attempt",
            last_commit_at=now - timedelta(days=8),
        )

        # Second branch (current active)
        branch2 = Branch(
            id=f"branch_{jira_key}_v2",
            name=f"feature/{jira_key}-pooling-v2",
            jira_key=jira_key,
            created_at=now - timedelta(days=7),
            created_by="frank.developer",
            status=BranchStatus.ACTIVE,
            last_commit_sha="g7h8i9j0",
            last_commit_message="Refactored connection manager",
            last_commit_at=now - timedelta(hours=8),
        )

        # PR for second branch
        pr = PullRequest(
            id=f"pr_{jira_key}_v2",
            title=f"[{jira_key}] Refactor database connection pooling (v2)",
            branch_id=branch2.id,
            source_branch=branch2.name,
            status=PRStatus.OPEN,
            author="frank.developer",
            created_at=now - timedelta(days=5),
            updated_at=now - timedelta(hours=6),
            reviewers=["alice.senior", "bob.lead", "charlie.dba"],
            approvals=1,
            required_approvals=2,
            description="Complete refactor using improved pooling strategy",
        )

        build = TeamCityBuild(
            id=f"build_{self.build_counter}",
            build_number=f"#{self.build_counter}",
            pr_id=pr.id,
            branch_name=branch2.name,
            status=BuildStatus.SUCCESS,
            started_at=now - timedelta(hours=8, minutes=30),
            finished_at=now - timedelta(hours=8, minutes=15),
            duration_seconds=900,
            triggered_by="frank.developer",
            commit_sha=branch2.last_commit_sha,
            test_count=210,
            test_passed=210,
            test_failed=0,
            build_type="pr",
        )
        self.build_counter += 1

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch1, branch2],
            pull_requests=[pr],
            builds=[build],
        )

    def _create_failed_deployment_lifecycle(self) -> LifecycleState:
        """Failed deployment blocking progress."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Add new analytics dashboard",
            description="Create dashboard for tracking user engagement metrics",
            status=JiraStatus.DONE,
            assignee="grace.developer",
            reporter="analytics.team",
            created_at=now - timedelta(days=9),
            updated_at=now - timedelta(hours=4),
            story_points=8,
            priority="High",
            labels=["analytics", "dashboard"],
        )

        branch = Branch(
            id=f"branch_{jira_key}",
            name=f"feature/{jira_key}-analytics-dashboard",
            jira_key=jira_key,
            created_at=now - timedelta(days=7),
            created_by="grace.developer",
            status=BranchStatus.MERGED,
            last_commit_sha="h8i9j0k1",
            last_commit_message="Add analytics dashboard",
            last_commit_at=now - timedelta(days=2),
        )

        pr = PullRequest(
            id=f"pr_{jira_key}",
            title=f"[{jira_key}] Add new analytics dashboard",
            branch_id=branch.id,
            source_branch=branch.name,
            status=PRStatus.MERGED,
            author="grace.developer",
            created_at=now - timedelta(days=5),
            updated_at=now - timedelta(days=2),
            merged_at=now - timedelta(days=2),
            reviewers=["diana.lead", "frank.senior"],
            approvals=2,
            description="Interactive dashboard with real-time metrics",
        )

        build = TeamCityBuild(
            id=f"build_{self.build_counter}",
            build_number=f"#{self.build_counter}",
            pr_id=pr.id,
            branch_name=branch.name,
            status=BuildStatus.SUCCESS,
            started_at=now - timedelta(days=5, hours=2),
            finished_at=now - timedelta(days=5, hours=1, minutes=40),
            duration_seconds=1200,
            triggered_by="grace.developer",
            commit_sha=branch.last_commit_sha,
            test_count=135,
            test_passed=135,
            test_failed=0,
            build_type="pr",
        )
        self.build_counter += 1

        release = TeamCityRelease(
            id=f"release_1.7.0",
            version="1.7.0",
            build_id=build.id,
            created_at=now - timedelta(days=2),
            created_by="grace.developer",
            jira_keys=[jira_key],
            release_notes="New analytics dashboard",
        )

        deployments = [
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter}",
                job_name="deploy-to-dev",
                build_number=300,
                release_version="1.7.0",
                environment=Environment.DEV,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(days=1, hours=20),
                finished_at=now - timedelta(days=1, hours=19, minutes=50),
                duration_seconds=600,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://dev.example.com",
            ),
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter + 1}",
                job_name="deploy-to-uat",
                build_number=301,
                release_version="1.7.0",
                environment=Environment.UAT,
                status=DeploymentStatus.FAILED,
                started_at=now - timedelta(hours=12),
                finished_at=now - timedelta(hours=11, minutes=55),
                duration_seconds=300,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://uat.example.com",
            ),
        ]
        self.deployment_counter += 2

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch],
            pull_requests=[pr],
            builds=[build],
            release=release,
            deployments=deployments,
        )

    def _create_new_ticket_lifecycle(self) -> LifecycleState:
        """Just created ticket with no branches yet."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Implement rate limiting for API endpoints",
            description="Add rate limiting to prevent API abuse and ensure fair usage",
            status=JiraStatus.TODO,
            assignee="henry.developer",
            reporter="security.team",
            created_at=now - timedelta(hours=6),
            updated_at=now - timedelta(hours=6),
            story_points=5,
            priority="High",
            labels=["api", "security", "performance"],
        )

        return LifecycleState(jira_ticket=jira)

    def _create_branch_no_pr_lifecycle(self) -> LifecycleState:
        """Branch created but no PR yet."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Add pagination to search results",
            description="Implement server-side pagination for better performance",
            status=JiraStatus.IN_PROGRESS,
            assignee="iris.developer",
            reporter="product.manager",
            created_at=now - timedelta(days=4),
            updated_at=now - timedelta(hours=2),
            story_points=3,
            priority="Medium",
            labels=["search", "performance"],
        )

        branch = Branch(
            id=f"branch_{jira_key}",
            name=f"feature/{jira_key}-pagination",
            jira_key=jira_key,
            created_at=now - timedelta(days=2),
            created_by="iris.developer",
            status=BranchStatus.ACTIVE,
            last_commit_sha="i9j0k1l2",
            last_commit_message="WIP: Add pagination logic",
            last_commit_at=now - timedelta(hours=3),
        )

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch],
        )

    def _create_fully_deployed_lifecycle(self) -> LifecycleState:
        """Deployed through all environments including PROD."""
        now = datetime.now()
        jira_key = f"PROJ-{self.ticket_counter}"
        self.ticket_counter += 1

        jira = JiraTicket(
            id=f"jira_{jira_key}",
            key=jira_key,
            summary="Fix critical security vulnerability",
            description="Patch SQL injection vulnerability in user input",
            status=JiraStatus.CLOSED,
            assignee="jack.developer",
            reporter="security.audit",
            created_at=now - timedelta(days=21),
            updated_at=now - timedelta(days=1),
            story_points=8,
            priority="Critical",
            labels=["security", "bug", "hotfix"],
        )

        branch = Branch(
            id=f"branch_{jira_key}",
            name=f"hotfix/{jira_key}-sql-injection",
            jira_key=jira_key,
            created_at=now - timedelta(days=20),
            created_by="jack.developer",
            status=BranchStatus.MERGED,
            last_commit_sha="j0k1l2m3",
            last_commit_message="Fix SQL injection vulnerability",
            last_commit_at=now - timedelta(days=19),
        )

        pr = PullRequest(
            id=f"pr_{jira_key}",
            title=f"[{jira_key}] Fix critical security vulnerability",
            branch_id=branch.id,
            source_branch=branch.name,
            status=PRStatus.MERGED,
            author="jack.developer",
            created_at=now - timedelta(days=20),
            updated_at=now - timedelta(days=19),
            merged_at=now - timedelta(days=19),
            reviewers=["security.lead", "diana.lead"],
            approvals=2,
            description="URGENT: Security patch for SQL injection",
        )

        build = TeamCityBuild(
            id=f"build_{self.build_counter}",
            build_number=f"#{self.build_counter}",
            pr_id=pr.id,
            branch_name=branch.name,
            status=BuildStatus.SUCCESS,
            started_at=now - timedelta(days=20, hours=1),
            finished_at=now - timedelta(days=20, hours=0, minutes=45),
            duration_seconds=900,
            triggered_by="jack.developer",
            commit_sha=branch.last_commit_sha,
            test_count=200,
            test_passed=200,
            test_failed=0,
            build_type="pr",
        )
        self.build_counter += 1

        release = TeamCityRelease(
            id=f"release_1.4.5",
            version="1.4.5",
            build_id=build.id,
            created_at=now - timedelta(days=19),
            created_by="security.lead",
            jira_keys=[jira_key],
            release_notes="SECURITY: Critical SQL injection patch",
        )

        deployments = [
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter}",
                job_name="deploy-to-dev",
                build_number=400,
                release_version="1.4.5",
                environment=Environment.DEV,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(days=19, hours=2),
                finished_at=now - timedelta(days=19, hours=1, minutes=50),
                duration_seconds=600,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://dev.example.com",
            ),
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter + 1}",
                job_name="deploy-to-uat",
                build_number=401,
                release_version="1.4.5",
                environment=Environment.UAT,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(days=18, hours=12),
                finished_at=now - timedelta(days=18, hours=11, minutes=45),
                duration_seconds=900,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://uat.example.com",
            ),
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter + 2}",
                job_name="deploy-to-reg",
                build_number=402,
                release_version="1.4.5",
                environment=Environment.REG,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(days=17, hours=18),
                finished_at=now - timedelta(days=17, hours=17, minutes=40),
                duration_seconds=1200,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://reg.example.com",
            ),
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter + 3}",
                job_name="deploy-to-stg",
                build_number=403,
                release_version="1.4.5",
                environment=Environment.STG,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(days=16, hours=6),
                finished_at=now - timedelta(days=16, hours=5, minutes=30),
                duration_seconds=1800,
                deployed_by="jenkins-auto",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://stg.example.com",
            ),
            JenkinsDeployment(
                id=f"deploy_{self.deployment_counter + 4}",
                job_name="deploy-to-prod",
                build_number=404,
                release_version="1.4.5",
                environment=Environment.PROD,
                status=DeploymentStatus.SUCCESS,
                started_at=now - timedelta(days=15, hours=12),
                finished_at=now - timedelta(days=15, hours=11, minutes=20),
                duration_seconds=2400,
                deployed_by="ops.lead",
                commit_sha=branch.last_commit_sha,
                deployment_url="https://example.com",
            ),
        ]
        self.deployment_counter += 5

        return LifecycleState(
            jira_ticket=jira,
            branches=[branch],
            pull_requests=[pr],
            builds=[build],
            release=release,
            deployments=deployments,
        )
