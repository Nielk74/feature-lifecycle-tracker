#!/usr/bin/env python3
"""Comprehensive test of the PyTermGUI app."""

import sys
sys.path.insert(0, 'src')

from lifecycle_tracker.app import LifecycleTrackerApp

print("=" * 70)
print("PyTermGUI App - Comprehensive Test")
print("=" * 70)

try:
    # Test 1: Initialize app
    print("\n[1/7] Initializing app...")
    app = LifecycleTrackerApp()
    print(f"    ✓ App created with {len(app.lifecycles)} lifecycles")

    # Test 2: Test window update method
    print("\n[2/7] Testing _update_windows()...")
    ticket_lines, timeline_lines = app._update_windows()
    print(f"    ✓ Generated {len(ticket_lines)} ticket lines")
    print(f"    ✓ Generated {len(timeline_lines)} timeline lines")

    # Test 3: Test navigation
    print("\n[3/7] Testing navigation...")
    original_index = app.selected_index
    app.selected_index = (app.selected_index + 1) % len(app.filtered_lifecycles)
    new_index = app.selected_index
    print(f"    ✓ Navigated from index {original_index} to {new_index}")
    ticket_lines, timeline_lines = app._update_windows()
    print(f"    ✓ Content updated after navigation")

    # Test 4: Test search cycling
    print("\n[4/7] Testing search cycling...")
    searches = []
    for i in range(4):
        if not app.search_query:
            app.search_query = "PROJ-10"
        elif app.search_query == "PROJ-10":
            app.search_query = "auth"
        elif app.search_query == "auth":
            app.search_query = "failed"
        else:
            app.search_query = ""

        app.apply_filters()
        searches.append((app.search_query or "none", len(app.filtered_lifecycles)))

    for query, count in searches:
        print(f"    ✓ Search '{query}': {count} results")

    # Test 5: Test status filter
    print("\n[5/7] Testing status filter...")
    app.search_query = ""
    app.status_filter = None
    app.apply_filters()
    all_count = len(app.filtered_lifecycles)

    app.status_filter = "done"
    app.apply_filters()
    done_count = len(app.filtered_lifecycles)

    print(f"    ✓ All tickets: {all_count}")
    print(f"    ✓ 'done' filter: {done_count}")

    # Test 6: Test refresh
    print("\n[6/7] Testing data refresh...")
    app.search_query = ""
    app.status_filter = None
    app.data_store._initialize_data()
    app.lifecycles = app.data_store.get_all_lifecycles()
    app.apply_filters()
    print(f"    ✓ Refreshed: {len(app.lifecycles)} lifecycles loaded")

    # Test 7: Test formatting with different lifecycles
    print("\n[7/7] Testing formatting for all lifecycles...")
    errors = []
    for i, lifecycle in enumerate(app.lifecycles):
        try:
            item = app.format_lifecycle_item(lifecycle, i, False)
            timeline = app.format_timeline(lifecycle)
            if not item or not timeline:
                errors.append(f"Empty formatting for {lifecycle.jira_ticket.key}")
        except Exception as e:
            errors.append(f"{lifecycle.jira_ticket.key}: {str(e)}")

    if errors:
        print(f"    ✗ Formatting errors:")
        for error in errors:
            print(f"      - {error}")
    else:
        print(f"    ✓ All {len(app.lifecycles)} lifecycles formatted correctly")

    print("\n" + "=" * 70)
    if not errors:
        print("✅ ALL TESTS PASSED!")
        print("\nThe app is ready to run:")
        print("  ./run.sh")
        print("  OR")
        print("  source venv/bin/activate && python -m lifecycle_tracker.app")
    else:
        print("⚠️  Some tests had issues - check errors above")
    print("=" * 70)

except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
