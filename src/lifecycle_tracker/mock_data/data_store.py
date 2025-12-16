"""In-memory data storage for lifecycle tracker."""

from typing import List, Optional
from ..models.lifecycle import LifecycleState
from .generator import MockDataGenerator


class InMemoryDataStore:
    """In-memory storage for mock lifecycle data."""

    def __init__(self):
        self.lifecycles: List[LifecycleState] = []
        self._initialize_data()

    def _initialize_data(self):
        """Load mock data on initialization."""
        generator = MockDataGenerator()
        self.lifecycles = generator.generate_dataset()

    def get_all_lifecycles(self) -> List[LifecycleState]:
        """Get all lifecycle states."""
        return self.lifecycles

    def get_lifecycle_by_jira_key(self, jira_key: str) -> Optional[LifecycleState]:
        """Get specific lifecycle by JIRA key."""
        for lifecycle in self.lifecycles:
            if lifecycle.jira_ticket.key == jira_key:
                return lifecycle
        return None

    def search_lifecycles(
        self,
        query: str = "",
        status_filter: Optional[str] = None,
        assignee_filter: Optional[str] = None,
    ) -> List[LifecycleState]:
        """Search and filter lifecycles."""
        results = self.lifecycles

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
