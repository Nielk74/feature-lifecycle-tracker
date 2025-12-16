"""Search and filtering service."""

from typing import List, Optional
from ..models.lifecycle import LifecycleState


class SearchService:
    """Service for searching and filtering lifecycles."""

    @staticmethod
    def search(
        lifecycles: List[LifecycleState],
        query: str = "",
        status_filter: Optional[str] = None,
        assignee_filter: Optional[str] = None,
    ) -> List[LifecycleState]:
        """Search and filter lifecycles."""
        results = lifecycles

        # Text search
        if query:
            query_lower = query.lower()
            results = [
                lc
                for lc in results
                if query_lower in lc.jira_ticket.key.lower()
                or query_lower in lc.jira_ticket.summary.lower()
                or query_lower in lc.jira_ticket.description.lower()
            ]

        # Status filter
        if status_filter:
            results = [lc for lc in results if lc.jira_ticket.status.value == status_filter]

        # Assignee filter
        if assignee_filter:
            results = [lc for lc in results if lc.jira_ticket.assignee == assignee_filter]

        return results
