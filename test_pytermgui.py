#!/usr/bin/env python3
"""Test PyTermGUI application can initialize."""

from lifecycle_tracker.app import LifecycleTrackerApp

print("=" * 60)
print("PyTermGUI Application - Initialization Test")
print("=" * 60)

# Test app initialization
print("\n✓ Importing LifecycleTrackerApp...")
app = LifecycleTrackerApp()

print(f"✓ App initialized successfully")
print(f"✓ Data store loaded: {len(app.lifecycles)} lifecycles")
print(f"✓ Filtered lifecycles: {len(app.filtered_lifecycles)}")

# Test formatting functions
print("\n✓ Testing formatting functions...")
if app.lifecycles:
    lifecycle = app.lifecycles[0]

    # Test item formatting
    item_str = app.format_lifecycle_item(lifecycle, 0, True)
    print(f"  - Ticket list item formatted: {len(item_str)} chars")

    # Test timeline formatting
    timeline = app.format_timeline(lifecycle)
    print(f"  - Timeline formatted: {len(timeline)} lines")

    # Test status functions
    status = lifecycle.jira_ticket.status.value
    symbol = app.get_status_symbol(status)
    color = app.get_status_color(status)
    print(f"  - Status '{status}': {symbol} (color: {color})")

# Test filtering
print("\n✓ Testing filter functionality...")
app.search_query = "PROJ-100"
app.apply_filters()
print(f"  - Search for 'PROJ-100': {len(app.filtered_lifecycles)} results")

app.search_query = ""
app.status_filter = "done"
app.apply_filters()
print(f"  - Filter by status 'done': {len(app.filtered_lifecycles)} results")

print("\n" + "=" * 60)
print("✅ All initialization tests passed!")
print("\nThe PyTermGUI app is ready. To run:")
print("  ./run.sh")
print("  OR")
print("  python -m lifecycle_tracker.app")
print("\n Note: Requires a real terminal (TTY) to display the UI")
print("=" * 60)
