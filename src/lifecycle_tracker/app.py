"""Main PyTermGUI application for lifecycle tracker."""

import pytermgui as ptg
from .mock_data.data_store import InMemoryDataStore
from .models.enums import LifecycleStage


class LifecycleTrackerApp:
    """Feature Lifecycle Tracker TUI Application."""

    def __init__(self):
        self.data_store = InMemoryDataStore()
        self.lifecycles = self.data_store.get_all_lifecycles()
        self.selected_index = 0
        self.search_query = ""
        self.status_filter = None
        self.filtered_lifecycles = self.lifecycles.copy()

    def get_status_symbol(self, status):
        """Get symbol for status."""
        status_map = {
            "success": "●",
            "done": "●",
            "merged": "●",
            "approved": "●",
            "failed": "✗",
            "declined": "✗",
            "abandoned": "✗",
            "running": "◐",
            "in_progress": "◐",
            "in_review": "◐",
            "active": "◐",
            "open": "◐",
            "pending": "○",
            "backlog": "○",
            "todo": "○",
            "none": "○",
        }
        return status_map.get(status, "○")

    def get_status_color(self, status):
        """Get color for status."""
        color_map = {
            "success": "green",
            "done": "green",
            "merged": "green",
            "approved": "green",
            "failed": "red",
            "declined": "red",
            "abandoned": "red",
            "running": "yellow",
            "in_progress": "yellow",
            "in_review": "magenta",
            "active": "cyan",
            "open": "cyan",
            "pending": "bright-black",
            "backlog": "blue",
            "todo": "cyan",
        }
        return color_map.get(status, "white")

    def format_lifecycle_item(self, lifecycle, index, selected):
        """Format a lifecycle item for display."""
        ticket = lifecycle.jira_ticket
        status_sym = self.get_status_symbol(ticket.status.value)
        status_color = self.get_status_color(ticket.status.value)

        # Highlight if selected
        prefix = "►" if selected else " "
        bg = "@60" if selected else ""

        summary = ticket.summary[:50] + "..." if len(ticket.summary) > 50 else ticket.summary
        stage = lifecycle.current_stage.value.upper()
        env = lifecycle.latest_deployment_env or "---"

        return f"{bg}{prefix} [{status_color}]{status_sym}[/] {ticket.key:12} {summary:52} | {stage:10} | {env:4}"

    def format_timeline(self, lifecycle):
        """Format the timeline view for a lifecycle."""
        if not lifecycle:
            return ["", "  Select a ticket from the list to view its lifecycle", ""]

        ticket = lifecycle.jira_ticket
        lines = []

        lines.append("")
        lines.append(f"  [bold cyan]JIRA: {ticket.key}[/]")
        lines.append(f"  {ticket.summary}")
        lines.append(f"  Status: [{self.get_status_color(ticket.status.value)}]{self.get_status_symbol(ticket.status.value)} {ticket.status.value.upper()}[/]")
        lines.append(f"  Assignee: {ticket.assignee or 'Unassigned'} | Priority: {ticket.priority}")
        lines.append("")

        # Timeline stages
        lines.append("  [bold]Lifecycle Pipeline:[/]")
        lines.append("")

        # JIRA
        jira_sym = self.get_status_symbol(ticket.status.value)
        jira_color = self.get_status_color(ticket.status.value)
        lines.append(f"  [{jira_color}]{jira_sym}[/] JIRA       → {ticket.key} ({ticket.status.value})")

        # Branches
        if lifecycle.branches:
            branch = lifecycle.branches[0]
            branch_sym = self.get_status_symbol(branch.status.value)
            branch_color = self.get_status_color(branch.status.value)
            extra = f" (+{len(lifecycle.branches)-1} more)" if len(lifecycle.branches) > 1 else ""
            lines.append(f"  [{branch_color}]{branch_sym}[/] BRANCH     → {branch.name[:30]}...{extra}")
        else:
            lines.append(f"  [bright-black]○[/] BRANCH     → No branches yet")

        # PRs
        if lifecycle.pull_requests:
            pr = lifecycle.pull_requests[0]
            pr_sym = self.get_status_symbol(pr.status.value)
            pr_color = self.get_status_color(pr.status.value)
            lines.append(f"  [{pr_color}]{pr_sym}[/] PR         → {pr.title[:30]}... (Approvals: {pr.approvals}/{pr.required_approvals})")
        else:
            lines.append(f"  [bright-black]○[/] PR         → No pull requests")

        # Builds
        if lifecycle.builds:
            build = lifecycle.builds[-1]
            build_sym = self.get_status_symbol(build.status.value)
            build_color = self.get_status_color(build.status.value)
            test_info = f"Tests: {build.test_passed}/{build.test_count}" if build.test_count else ""
            lines.append(f"  [{build_color}]{build_sym}[/] BUILD      → {build.build_number} ({build.status.value}) {test_info}")
        else:
            lines.append(f"  [bright-black]○[/] BUILD      → No builds")

        # Release
        if lifecycle.release:
            lines.append(f"  [green]●[/] RELEASE    → v{lifecycle.release.version}")
        else:
            lines.append(f"  [bright-black]○[/] RELEASE    → Not released")

        # Deployments
        lines.append("")
        lines.append("  [bold]Deployments:[/]")
        if lifecycle.deployments:
            env_status = {"dev": "○", "uat": "○", "reg": "○", "stg": "○", "prod": "○"}
            for deployment in lifecycle.deployments:
                env = deployment.environment.value
                sym = self.get_status_symbol(deployment.status.value)
                color = self.get_status_color(deployment.status.value)
                env_status[env] = f"[{color}]{sym}[/]"

            lines.append(f"  DEV: {env_status['dev']}  UAT: {env_status['uat']}  REG: {env_status['reg']}  STG: {env_status['stg']}  PROD: {env_status.get('prod', '[bright-black]○[/]')}")
        else:
            lines.append(f"  [bright-black]No deployments yet[/]")

        lines.append("")

        # Blockers
        if lifecycle.is_blocked:
            lines.append("  [bold red]⚠ BLOCKED:[/]")
            for build in lifecycle.builds:
                if build.status.value == "failed":
                    lines.append(f"    • Build {build.build_number} failed")
            for deployment in lifecycle.deployments:
                if deployment.status.value == "failed":
                    lines.append(f"    • Deployment to {deployment.environment.value.upper()} failed")
            lines.append("")

        return lines

    def apply_filters(self):
        """Apply search and filters."""
        results = self.lifecycles

        if self.search_query:
            query_lower = self.search_query.lower()
            results = [
                lc for lc in results
                if query_lower in lc.jira_ticket.key.lower()
                or query_lower in lc.jira_ticket.summary.lower()
            ]

        if self.status_filter:
            results = [lc for lc in results if lc.jira_ticket.status.value == self.status_filter]

        self.filtered_lifecycles = results
        if self.selected_index >= len(self.filtered_lifecycles):
            self.selected_index = max(0, len(self.filtered_lifecycles) - 1)

    def _update_windows(self):
        """Update window contents with current data."""
        # Update ticket list
        ticket_lines = []
        for i, lifecycle in enumerate(self.filtered_lifecycles):
            ticket_lines.append(self.format_lifecycle_item(lifecycle, i, i == self.selected_index))

        if not ticket_lines:
            ticket_lines = ["  No tickets found"]

        # Update timeline
        selected_lifecycle = self.filtered_lifecycles[self.selected_index] if self.filtered_lifecycles else None
        timeline_lines = self.format_timeline(selected_lifecycle)

        return ticket_lines, timeline_lines

    def create_ui(self):
        """Create the main UI."""
        with ptg.WindowManager() as manager:
            # Store manager reference
            self.manager = manager

            # Get initial content
            ticket_lines, timeline_lines = self._update_windows()

            # Ticket list window (left side)
            self.ticket_window = ptg.Window(
                *ticket_lines,
                box="DOUBLE",
                width=60,
            )
            self.ticket_window.set_title("[bold]Tickets[/]")

            # Timeline window (right side)
            self.timeline_window = ptg.Window(
                *timeline_lines,
                box="DOUBLE",
                width=80,
            )
            self.timeline_window.set_title("[bold]Lifecycle Timeline[/]")

            # Position windows side by side
            self.ticket_window.pos = (0, 0)
            self.timeline_window.pos = (62, 0)

            # Add windows to manager
            manager.add(self.ticket_window)
            manager.add(self.timeline_window)

            # Bindings
            def handle_quit(*args):
                manager.stop()

            def handle_down(*args):
                if self.filtered_lifecycles:
                    self.selected_index = (self.selected_index + 1) % len(self.filtered_lifecycles)
                    self.refresh_ui()

            def handle_up(*args):
                if self.filtered_lifecycles:
                    self.selected_index = (self.selected_index - 1) % len(self.filtered_lifecycles)
                    self.refresh_ui()

            def handle_search(*args):
                # For now, cycle through common searches
                if not self.search_query:
                    self.search_query = "PROJ-10"  # Search for PROJ-10x tickets
                elif self.search_query == "PROJ-10":
                    self.search_query = "auth"  # Search for "auth" in summary
                elif self.search_query == "auth":
                    self.search_query = "failed"  # Search for "failed"
                else:
                    self.search_query = ""  # Clear search

                self.apply_filters()
                self.refresh_ui()

                # Show search status in timeline window title
                search_status = f" [Search: {self.search_query}]" if self.search_query else ""
                self.timeline_window.set_title(f"[bold]Lifecycle Timeline{search_status}[/]")

            def handle_filter(*args):
                filters = ["All", "backlog", "todo", "in_progress", "in_review", "done", "closed"]
                choice = ptg.OptionMenu(filters).run()
                if choice:
                    self.status_filter = None if choice == "All" else choice
                    self.apply_filters()
                    self.refresh_ui()

            def handle_refresh(*args):
                self.data_store._initialize_data()
                self.lifecycles = self.data_store.get_all_lifecycles()
                self.apply_filters()
                self.refresh_ui()

            def handle_help(*args):
                help_text = [
                    "[bold]Keyboard Shortcuts:[/]",
                    "",
                    "  q     - Quit application",
                    "  j/k   - Navigate down/up",
                    "  ↑/↓   - Navigate up/down",
                    "  /     - Search tickets",
                    "  f     - Filter by status",
                    "  r     - Refresh data",
                    "  ?     - Show this help",
                    "",
                    "  Press any key to close this help",
                ]
                help_win = ptg.Window(*help_text, box="DOUBLE")
                help_win.set_title("[bold]Help[/]")
                manager.add(help_win)

            manager.bind("q", handle_quit)
            manager.bind("j", handle_down)
            manager.bind("k", handle_up)
            manager.bind(ptg.keys.DOWN, handle_down)
            manager.bind(ptg.keys.UP, handle_up)
            manager.bind("/", handle_search)
            manager.bind("f", handle_filter)
            manager.bind("r", handle_refresh)
            manager.bind("?", handle_help)

    def refresh_ui(self):
        """Refresh the UI with current data."""
        # Get updated content
        ticket_lines, timeline_lines = self._update_windows()

        # Update windows using proper API
        self.ticket_window.set_widgets(ticket_lines)
        self.timeline_window.set_widgets(timeline_lines)

    def run(self):
        """Run the application."""
        self.create_ui()


def main():
    """Entry point for the application."""
    app = LifecycleTrackerApp()
    app.run()


if __name__ == "__main__":
    main()
