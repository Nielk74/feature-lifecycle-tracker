"""Main PyTermGUI application for lifecycle tracker."""

import re
from pathlib import Path
from itertools import zip_longest
import argparse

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

    def _status_palette(self, status: str) -> tuple[str, str]:
        """Return symbol and color for a lifecycle status."""

        symbol = self.get_status_symbol(status)
        color = self.get_status_color(status)
        return symbol, color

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
        status_sym, status_color = self._status_palette(ticket.status.value)

        prefix = "❯" if selected else " "
        summary = ticket.summary[:48] + "…" if len(ticket.summary) > 48 else ticket.summary
        stage = lifecycle.current_stage.value.upper()
        env = (lifecycle.latest_deployment_env or "---").upper()

        line = (
            f" {prefix} [{status_color}]{status_sym}[/] "
            f"[bold]{ticket.key:<10}[/]  {summary:<50}  "
            f"[bright_black]Stage[/] {stage:<12} "
            f"[bright_black]Env[/] {env:<4}"
        )

        if selected:
            return f"[reverse]{line}[/]"
        return line

    def format_timeline(self, lifecycle):
        """Format the timeline view for a lifecycle."""
        if not lifecycle:
            return ["", "  Select a ticket from the list to view its lifecycle", ""]

        ticket = lifecycle.jira_ticket
        lines = [""]

        lines.append(
            f"  [bold cyan]JIRA[/] [white]{ticket.key}[/] · {ticket.summary}"
        )
        lines.append(
            "  "
            + f"[{self.get_status_color(ticket.status.value)}]{self.get_status_symbol(ticket.status.value)}[/]"
            + f" Status: {ticket.status.value.upper()}  "
            + f"Assignee: {ticket.assignee or 'Unassigned'}  Priority: {ticket.priority}"
        )
        lines.append("  [bright_black]─" * 60)

        lines.append("  [bold]Pipeline[/]")

        jira_sym, jira_color = self._status_palette(ticket.status.value)
        lines.append(f"  [{jira_color}]{jira_sym}[/] JIRA       → {ticket.key} ({ticket.status.value})")

        if lifecycle.branches:
            branch = lifecycle.branches[0]
            branch_sym, branch_color = self._status_palette(branch.status.value)
            extra = f" (+{len(lifecycle.branches)-1} more)" if len(lifecycle.branches) > 1 else ""
            lines.append(f"  [{branch_color}]{branch_sym}[/] BRANCH     → {branch.name[:30]}...{extra}")
        else:
            lines.append("  [bright-black]○[/] BRANCH     → No branches yet")

        if lifecycle.pull_requests:
            pr = lifecycle.pull_requests[0]
            pr_sym, pr_color = self._status_palette(pr.status.value)
            lines.append(
                f"  [{pr_color}]{pr_sym}[/] PR         → {pr.title[:30]}... "
                f"(Approvals: {pr.approvals}/{pr.required_approvals})"
            )
        else:
            lines.append("  [bright-black]○[/] PR         → No pull requests")

        if lifecycle.builds:
            build = lifecycle.builds[-1]
            build_sym, build_color = self._status_palette(build.status.value)
            test_info = f"Tests: {build.test_passed}/{build.test_count}" if build.test_count else ""
            lines.append(
                f"  [{build_color}]{build_sym}[/] BUILD      → {build.build_number} ({build.status.value}) {test_info}"
            )
        else:
            lines.append("  [bright-black]○[/] BUILD      → No builds")

        if lifecycle.release:
            lines.append(f"  [green]●[/] RELEASE    → v{lifecycle.release.version}")
        else:
            lines.append("  [bright-black]○[/] RELEASE    → Not released")

        lines.append("")
        lines.append("  [bold]Deployments[/]")
        if lifecycle.deployments:
            env_status = {"dev": "○", "uat": "○", "reg": "○", "stg": "○", "prod": "○"}
            for deployment in lifecycle.deployments:
                env = deployment.environment.value
                sym, color = self._status_palette(deployment.status.value)
                env_status[env] = f"[{color}]{sym}[/]"

            lines.append(
                "  "
                + "  ".join(
                    [
                        f"DEV {env_status['dev']}",
                        f"UAT {env_status['uat']}",
                        f"REG {env_status['reg']}",
                        f"STG {env_status['stg']}",
                        f"PROD {env_status.get('prod', '[bright-black]○[/]')}",
                    ]
                )
            )
        else:
            lines.append("  [bright-black]No deployments yet")

        if lifecycle.is_blocked:
            lines.append("")
            lines.append("  [bold red]⚠ BLOCKED[/]")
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

    # --- Snapshot rendering helpers -------------------------------------------------

    @staticmethod
    def _visible_len(text: str) -> int:
        """Length of text without pytermgui markup tags."""

        markup = re.compile(r"\[/?[^\]]+\]")
        return len(markup.sub("", text))

    @staticmethod
    def _strip_markup(text: str) -> str:
        """Remove pytermgui markup tags from text."""

        markup = re.compile(r"\[/?[^\]]+\]")
        return markup.sub("", text)

    @classmethod
    def _pad_markup(cls, text: str, width: int) -> str:
        """Pad text while accounting for markup tags."""

        padding = max(0, width - cls._visible_len(text))
        return text + (" " * padding)

    @classmethod
    def _box(cls, title: str, lines: list[str], width: int) -> list[str]:
        """Wrap lines in a simple box for snapshot output."""

        inner_width = max(width, cls._visible_len(title))
        top = "┌" + ("─" * (inner_width + 2)) + "┐"
        title_line = f"│ {cls._pad_markup(title, inner_width)} │"
        divider = "├" + ("─" * (inner_width + 2)) + "┤"
        content = [f"│ {cls._pad_markup(line, inner_width)} │" for line in lines]
        bottom = "└" + ("─" * (inner_width + 2)) + "┘"
        return [top, title_line, divider, *content, bottom]

    @classmethod
    def _combine_boxes(
        cls, left: list[str], right: list[str], gap: str = "  "
    ) -> list[str]:
        """Combine two boxed regions side by side."""

        left_width = max(len(line) for line in left) if left else 0
        right_width = max(len(line) for line in right) if right else 0

        combined: list[str] = []
        for l_line, r_line in zip_longest(left, right, fillvalue=""):
            combined.append(f"{l_line.ljust(left_width)}{gap}{r_line.ljust(right_width)}")
        return combined

    def render_snapshot(self, columns: int | None = None, rows: int | None = None) -> str:
        """Render a non-interactive snapshot of the TUI layout.

        Args:
            columns: Optional fixed width for the snapshot output. Lines will be
                padded or trimmed to this width to emulate a fixed-size terminal.
            rows: Optional fixed height. The snapshot will be padded with blank
                lines or trimmed to fit the target row count.
        """

        # Ensure filters are applied before rendering
        self.apply_filters()

        ticket_lines, timeline_lines = self._update_windows()

        ticket_width = max(self._visible_len(line) for line in ticket_lines) if ticket_lines else 0
        timeline_width = max(self._visible_len(line) for line in timeline_lines) if timeline_lines else 0

        # Keep widths reasonably readable for the snapshot output
        ticket_width = min(ticket_width, 90)
        timeline_width = min(timeline_width, 110)

        header_width = ticket_width + timeline_width + 6

        header_box = self._box("Dashboard", self._build_header(), header_width)
        footer_box = self._box("Shortcuts", self._build_footer(), header_width)

        tickets_box = self._box("Tickets", ticket_lines, ticket_width)
        timeline_box = self._box("Lifecycle Timeline", timeline_lines, timeline_width)

        middle = self._combine_boxes(tickets_box, timeline_box)

        lines = [*header_box, *middle, *footer_box]

        if columns:
            lines = [line[:columns].ljust(columns) for line in lines]

        if rows:
            lines = (lines + ["" for _ in range(rows)])[:rows]

        return "\n".join(lines)

    def save_screenshot(
        self,
        target: Path,
        columns: int = 120,
        rows: int | None = 42,
        background: str = "#0b0e14",
        foreground: str = "#e5e9f0",
    ) -> None:
        """Render a fixed-size snapshot to a PNG image.

        Falls back to a lightweight built-in bitmap font when Pillow is not
        available so screenshots can still be produced in restricted
        environments.
        """

        snapshot = self.render_snapshot(columns=columns, rows=rows)
        text_lines = snapshot.splitlines()

        try:
            from PIL import Image, ImageDraw, ImageFont  # type: ignore

            font = self._load_default_font(ImageFont)

            sample_box = font.getbbox("M")
            char_width = sample_box[2] - sample_box[0]
            char_height = sample_box[3] - sample_box[1]

            padding = 16
            width = char_width * columns + padding * 2
            height = char_height * (rows if rows else len(text_lines)) + padding * 2

            image = Image.new("RGB", (width, height), color=background)
            draw = ImageDraw.Draw(image)

            clean_lines = [self._strip_markup(line).ljust(columns) for line in text_lines]
            for i, line in enumerate(clean_lines):
                draw.text((padding, padding + i * char_height), line, font=font, fill=foreground)

            target.parent.mkdir(parents=True, exist_ok=True)
            image.save(target, format="PNG")
            return
        except Exception:
            # Pillow is unavailable; use a minimal monochrome writer instead.
            pass

        clean_lines = [self._strip_markup(line).ljust(columns) for line in text_lines]
        ascii_lines = self._translate_for_ascii(clean_lines)
        self._save_monochrome_png(
            lines=ascii_lines,
            target=target,
            columns=columns,
            rows=rows,
            background=background,
            foreground=foreground,
        )

    @staticmethod
    def _load_default_font(ImageFont):
        try:
            return ImageFont.truetype("DejaVuSansMono.ttf", 16)
        except OSError:
            return ImageFont.load_default()

    @staticmethod
    def _translate_for_ascii(lines: list[str]) -> list[str]:
        replacements = str.maketrans(
            {
                "┌": "+",
                "┐": "+",
                "└": "+",
                "┘": "+",
                "├": "+",
                "┤": "+",
                "┬": "+",
                "┴": "+",
                "┼": "+",
                "┆": "|",
                "│": "|",
                "─": "-",
                "━": "-",
                "┃": "|",
                "╭": "+",
                "╮": "+",
                "╯": "+",
                "╰": "+",
                "◐": "o",
                "○": "o",
                "●": "*",
                "•": "*",
                "✗": "x",
                "✓": "v",
                "❯": ">",
                "→": ">",
            }
        )

        return [line.translate(replacements).upper() for line in lines]

    @staticmethod
    def _save_monochrome_png(
        lines: list[str],
        target: Path,
        columns: int,
        rows: int | None,
        background: str,
        foreground: str,
    ) -> None:
        import struct
        import zlib

        font = _FALLBACK_FONT
        char_height = len(next(iter(font.values())))
        char_width = len(next(iter(font.values()))[0])

        total_rows = rows if rows is not None else len(lines)
        normalized = [(line[:columns]).ljust(columns) for line in (lines + [""] * total_rows)[:total_rows]]

        padding = 6
        width_px = columns * char_width + padding * 2
        height_px = total_rows * char_height + padding * 2

        bg = _hex_to_rgb(background)
        fg = _hex_to_rgb(foreground)

        # Build pixel buffer
        pixels = [[bg for _ in range(width_px)] for _ in range(height_px)]

        for row_index, line in enumerate(normalized):
            for col_index, char in enumerate(line):
                glyph = font.get(char, font.get("?"))
                x_offset = padding + col_index * char_width
                y_offset = padding + row_index * char_height
                for y, glyph_row in enumerate(glyph):
                    for x, pixel in enumerate(glyph_row):
                        if pixel == "#":
                            pixels[y_offset + y][x_offset + x] = fg

        def pack_chunk(tag: bytes, data: bytes) -> bytes:
            return struct.pack(
                ">I", len(data)
            ) + tag + data + struct.pack(
                ">I", zlib.crc32(tag + data) & 0xFFFFFFFF
            )

        raw_data = bytearray()
        for row in pixels:
            raw_data.append(0)  # filter type 0
            for r, g, b in row:
                raw_data.extend([r, g, b])

        ihdr = struct.pack(
            ">IIBBBBB",
            width_px,
            height_px,
            8,  # bit depth
            2,  # color type RGB
            0,
            0,
            0,
        )

        png = b"\x89PNG\r\n\x1a\n"
        png += pack_chunk(b"IHDR", ihdr)
        png += pack_chunk(b"IDAT", zlib.compress(bytes(raw_data), level=9))
        png += pack_chunk(b"IEND", b"")

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(png)

    def _build_ticket_lines(self):
        """Build the ticket list content."""

        lines = [
            " [bright_black]KEY        SUMMARY                                            STAGE          ENV[/]",
            " [bright_black]─" * 75,
        ]

        for i, lifecycle in enumerate(self.filtered_lifecycles):
            lines.append(self.format_lifecycle_item(lifecycle, i, i == self.selected_index))

        if len(self.filtered_lifecycles) == 0:
            lines.append("  No tickets found")

        return lines

    def _build_header(self):
        """Header bar with counts and filters."""

        total = len(self.lifecycles)
        visible = len(self.filtered_lifecycles)
        search = self.search_query or "None"
        status = self.status_filter or "All"

        return [
            " [bold cyan]Feature Lifecycle Tracker[/]  [bright_black]Modern grid inspired by lazygit/nvim[/]",
            f" [bright_black]Tickets:[/] {visible}/{total}   [bright_black]Search:[/] {search}   [bright_black]Status:[/] {status}",
        ]

    def _build_footer(self):
        """Footer with keyboard shortcuts."""

        return [
            " [bright_black]q[/] Quit   [bright_black]j/k[/] Move   [bright_black]/[/] Search   [bright_black]f[/] Filter   [bright_black]r[/] Refresh   [bright_black]?[/] Help",
        ]

    def _update_windows(self):
        """Update window contents with current data."""

        ticket_lines = self._build_ticket_lines()

        selected_lifecycle = (
            self.filtered_lifecycles[self.selected_index] if self.filtered_lifecycles else None
        )
        timeline_lines = self.format_timeline(selected_lifecycle)

        return ticket_lines, timeline_lines

    def create_ui(self):
        """Create the main UI."""
        with ptg.WindowManager() as manager:
            # Store manager reference
            self.manager = manager

            # Define layout: header, tickets/timeline row, footer
            layout = manager.layout
            layout.add_slot("Header", height=4)
            layout.add_break()
            layout.add_slot("Tickets", width=0.42)
            layout.add_slot("Timeline")
            layout.add_break()
            layout.add_slot("Footer", height=3)
            layout.apply()

            # Get initial content
            ticket_lines, timeline_lines = self._update_windows()

            self.header_window = ptg.Window(
                *self._build_header(),
                box="ROUNDED",
            )
            self.header_window.set_title("[bold]Dashboard[/]")

            # Ticket list window (left side)
            self.ticket_window = ptg.Window(
                *ticket_lines,
                box="DOUBLE",
            )
            self.ticket_window.set_title("[bold]Tickets[/]")

            # Timeline window (right side)
            self.timeline_window = ptg.Window(
                *timeline_lines,
                box="DOUBLE",
            )
            self.timeline_window.set_title("[bold]Lifecycle Timeline[/]")

            self.footer_window = ptg.Window(
                *self._build_footer(),
                box="ROUNDED",
            )
            self.footer_window.set_title("[bold]Shortcuts[/]")

            # Add windows to manager using defined layout
            manager.add(self.header_window)
            manager.add(self.ticket_window)
            manager.add(self.timeline_window)
            manager.add(self.footer_window)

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
                # Cycle through useful canned searches to keep the flow quick
                if not self.search_query:
                    self.search_query = "auth"
                elif self.search_query == "auth":
                    self.search_query = "failed"
                elif self.search_query == "failed":
                    self.search_query = "PROJ-10"
                else:
                    self.search_query = ""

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
        self.header_window.set_widgets(self._build_header())
        self.footer_window.set_widgets(self._build_footer())

        selected = (
            self.filtered_lifecycles[self.selected_index] if self.filtered_lifecycles else None
        )
        selection_title = f" · {selected.jira_ticket.key}" if selected else ""
        search_status = f" [Search: {self.search_query}]" if self.search_query else ""
        self.timeline_window.set_title(
            f"[bold]Lifecycle Timeline{selection_title}{search_status}[/]"
        )

    def run(self):
        """Run the application."""
        self.create_ui()


def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    if len(color) != 6:
        raise ValueError(f"Invalid color value: {color}")
    return tuple(int(color[i : i + 2], 16) for i in (0, 2, 4))


_FALLBACK_FONT: dict[str, list[str]] = {
    " ": [
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
    ],
    "!": [
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "     ",
        "  #  ",
    ],
    "#": [
        " # # ",
        "#####",
        " # # ",
        " # # ",
        "#####",
        " # # ",
        "     ",
    ],
    "*": [
        " # # ",
        "#####",
        " ### ",
        "#####",
        " # # ",
        "     ",
        "     ",
    ],
    "+": [
        "     ",
        "  #  ",
        "  #  ",
        "#####",
        "  #  ",
        "  #  ",
        "     ",
    ],
    "-": [
        "     ",
        "     ",
        "#####",
        "     ",
        "     ",
        "     ",
        "     ",
    ],
    ".": [
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "  #  ",
    ],
    "/": [
        "    #",
        "   # ",
        "  #  ",
        "  #  ",
        " #   ",
        "#    ",
        "     ",
    ],
    "0": [
        " ### ",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        " ### ",
    ],
    "1": [
        "  #  ",
        " ##  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        " ### ",
    ],
    "2": [
        " ### ",
        "#   #",
        "    #",
        "   # ",
        "  #  ",
        " #   ",
        "#####",
    ],
    "3": [
        " ### ",
        "#   #",
        "    #",
        " ### ",
        "    #",
        "#   #",
        " ### ",
    ],
    "4": [
        "#   #",
        "#   #",
        "#   #",
        "#####",
        "    #",
        "    #",
        "    #",
    ],
    "5": [
        "#####",
        "#    ",
        "#    ",
        "#### ",
        "    #",
        "#   #",
        " ### ",
    ],
    "6": [
        " ### ",
        "#   #",
        "#    ",
        "#### ",
        "#   #",
        "#   #",
        " ### ",
    ],
    "7": [
        "#####",
        "    #",
        "   # ",
        "  #  ",
        " #   ",
        " #   ",
        " #   ",
    ],
    "8": [
        " ### ",
        "#   #",
        "#   #",
        " ### ",
        "#   #",
        "#   #",
        " ### ",
    ],
    "9": [
        " ### ",
        "#   #",
        "#   #",
        " ####",
        "    #",
        "#   #",
        " ### ",
    ],
    ":": [
        "     ",
        "  #  ",
        "     ",
        "     ",
        "  #  ",
        "     ",
        "     ",
    ],
    ";": [
        "     ",
        "  #  ",
        "     ",
        "     ",
        "  #  ",
        "  #  ",
        " #   ",
    ],
    "<": [
        "   # ",
        "  #  ",
        " #   ",
        "#    ",
        " #   ",
        "  #  ",
        "   # ",
    ],
    "=": [
        "     ",
        "#####",
        "     ",
        "#####",
        "     ",
        "     ",
        "     ",
    ],
    ">": [
        " #   ",
        "  #  ",
        "   # ",
        "    #",
        "   # ",
        "  #  ",
        " #   ",
    ],
    "?": [
        " ### ",
        "#   #",
        "    #",
        "   # ",
        "  #  ",
        "     ",
        "  #  ",
    ],
    "@": [
        " ### ",
        "#   #",
        "# ###",
        "# ###",
        "# ###",
        "#    ",
        " ### ",
    ],
    "[": [
        " ### ",
        " #   ",
        " #   ",
        " #   ",
        " #   ",
        " #   ",
        " ### ",
    ],
    "\\": [
        "#    ",
        " #   ",
        " #   ",
        "  #  ",
        "  #  ",
        "   # ",
        "    #",
    ],
    "]": [
        " ### ",
        "   # ",
        "   # ",
        "   # ",
        "   # ",
        "   # ",
        " ### ",
    ],
    "^": [
        "  #  ",
        " # # ",
        "#   #",
        "     ",
        "     ",
        "     ",
        "     ",
    ],
    "_": [
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "#####",
    ],
    "|": [
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
    ],
    ",": [
        "     ",
        "     ",
        "     ",
        "     ",
        "  #  ",
        "  #  ",
        " #   ",
    ],
    "'": [
        "  #  ",
        "  #  ",
        "   # ",
        "     ",
        "     ",
        "     ",
        "     ",
    ],
    "\"": [
        " # # ",
        " # # ",
        "  #  ",
        "     ",
        "     ",
        "     ",
        "     ",
    ],
    "(": [
        "   # ",
        "  #  ",
        " #   ",
        " #   ",
        " #   ",
        "  #  ",
        "   # ",
    ],
    ")": [
        " #   ",
        "  #  ",
        "   # ",
        "   # ",
        "   # ",
        "  #  ",
        " #   ",
    ],
    "A": [
        " ### ",
        "#   #",
        "#   #",
        "#####",
        "#   #",
        "#   #",
        "#   #",
    ],
    "B": [
        "#### ",
        "#   #",
        "#   #",
        "#### ",
        "#   #",
        "#   #",
        "#### ",
    ],
    "C": [
        " ### ",
        "#   #",
        "#    ",
        "#    ",
        "#    ",
        "#   #",
        " ### ",
    ],
    "D": [
        "#### ",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        "#### ",
    ],
    "E": [
        "#####",
        "#    ",
        "#    ",
        "###  ",
        "#    ",
        "#    ",
        "#####",
    ],
    "F": [
        "#####",
        "#    ",
        "#    ",
        "###  ",
        "#    ",
        "#    ",
        "#    ",
    ],
    "G": [
        " ### ",
        "#   #",
        "#    ",
        "# ###",
        "#   #",
        "#   #",
        " ### ",
    ],
    "H": [
        "#   #",
        "#   #",
        "#   #",
        "#####",
        "#   #",
        "#   #",
        "#   #",
    ],
    "I": [
        " ### ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        " ### ",
    ],
    "J": [
        "  ###",
        "   # ",
        "   # ",
        "   # ",
        "   # ",
        "#  # ",
        " ##  ",
    ],
    "K": [
        "#   #",
        "#  # ",
        "# #  ",
        "##   ",
        "# #  ",
        "#  # ",
        "#   #",
    ],
    "L": [
        "#    ",
        "#    ",
        "#    ",
        "#    ",
        "#    ",
        "#    ",
        "#####",
    ],
    "M": [
        "#   #",
        "## ##",
        "# # #",
        "# # #",
        "#   #",
        "#   #",
        "#   #",
    ],
    "N": [
        "#   #",
        "##  #",
        "# # #",
        "#  ##",
        "#   #",
        "#   #",
        "#   #",
    ],
    "O": [
        " ### ",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        " ### ",
    ],
    "P": [
        "#### ",
        "#   #",
        "#   #",
        "#### ",
        "#    ",
        "#    ",
        "#    ",
    ],
    "Q": [
        " ### ",
        "#   #",
        "#   #",
        "#   #",
        "# # #",
        "#  # ",
        " ## #",
    ],
    "R": [
        "#### ",
        "#   #",
        "#   #",
        "#### ",
        "# #  ",
        "#  # ",
        "#   #",
    ],
    "S": [
        " ### ",
        "#   #",
        "#    ",
        " ### ",
        "    #",
        "#   #",
        " ### ",
    ],
    "T": [
        "#####",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
    ],
    "U": [
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        " ### ",
    ],
    "V": [
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        "#   #",
        " # # ",
        "  #  ",
    ],
    "W": [
        "#   #",
        "#   #",
        "#   #",
        "# # #",
        "# # #",
        "## ##",
        "#   #",
    ],
    "X": [
        "#   #",
        "#   #",
        " # # ",
        "  #  ",
        " # # ",
        "#   #",
        "#   #",
    ],
    "Y": [
        "#   #",
        "#   #",
        " # # ",
        "  #  ",
        "  #  ",
        "  #  ",
        "  #  ",
    ],
    "Z": [
        "#####",
        "    #",
        "   # ",
        "  #  ",
        " #   ",
        "#    ",
        "#####",
    ],
}


def main():
    """Entry point for the application."""
    app = LifecycleTrackerApp()

    parser = argparse.ArgumentParser(description="Lifecycle Tracker TUI")
    parser.add_argument(
        "--snapshot",
        type=str,
        help="Write a static snapshot of the UI to the given file path",
    )
    parser.add_argument(
        "--screenshot",
        type=str,
        help="Write a fixed-size PNG of the UI to the given file path",
    )
    parser.add_argument(
        "--cols",
        type=int,
        default=120,
        help="Width in columns for snapshot/screenshot outputs",
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=42,
        help="Height in rows for snapshot/screenshot outputs",
    )
    args = parser.parse_args()

    if args.snapshot:
        target = Path(args.snapshot)
        target.parent.mkdir(parents=True, exist_ok=True)
        snapshot = app.render_snapshot(columns=args.cols, rows=args.rows)
        target.write_text(snapshot, encoding="utf-8")
        print(f"Snapshot written to {target.resolve()}")
    elif args.screenshot:
        target = Path(args.screenshot)
        app.save_screenshot(target=target, columns=args.cols, rows=args.rows)
        print(f"Screenshot written to {target.resolve()}")
    else:
        app.run()


if __name__ == "__main__":
    main()
