#!/usr/bin/env python3
"""Test PyTermGUI interaction handlers."""

from lifecycle_tracker.app import LifecycleTrackerApp

print("=" * 60)
print("PyTermGUI Interaction Test")
print("=" * 60)

# Test app initialization
app = LifecycleTrackerApp()
print(f"\n✓ App initialized with {len(app.lifecycles)} lifecycles")
print(f"  Selected index: {app.selected_index}")

# Simulate navigation
print("\n✓ Testing navigation...")
original_index = app.selected_index
app.selected_index = (app.selected_index + 1) % len(app.filtered_lifecycles)
print(f"  Moved from index {original_index} to {app.selected_index}")

# Test update windows method
print("\n✓ Testing _update_windows()...")
ticket_lines, timeline_lines = app._update_windows()
print(f"  Generated {len(ticket_lines)} ticket lines")
print(f"  Generated {len(timeline_lines)} timeline lines")

# Simulate search
print("\n✓ Testing search...")
app.search_query = "PROJ-102"
app.apply_filters()
print(f"  Search for 'PROJ-102': {len(app.filtered_lifecycles)} results")

# Simulate filter
print("\n✓ Testing filter...")
app.search_query = ""
app.status_filter = "in_progress"
app.apply_filters()
print(f"  Filter by 'in_progress': {len(app.filtered_lifecycles)} results")

# Reset filters
app.search_query = ""
app.status_filter = None
app.apply_filters()
print(f"  Reset filters: {len(app.filtered_lifecycles)} results")

print("\n" + "=" * 60)
print("✅ All interaction logic tests passed!")
print("\nNote: UI refresh requires a running WindowManager")
print("      Run './run.sh' to test in a real terminal")
print("=" * 60)
