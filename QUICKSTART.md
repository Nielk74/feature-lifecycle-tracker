# Quick Start Guide

## Running the Application

**Note**: Requires a real terminal (TTY) - won't work in non-interactive environments.

### Option 1: Using the run script (Recommended)
```bash
./run.sh
```

### Option 2: Using Python directly
```bash
source venv/bin/activate
python -m lifecycle_tracker.app
```

### Option 3: Using the installed command
```bash
source venv/bin/activate
lifecycle-tracker
```

## What You'll See

The application will launch with a **simple layout**:

### Tickets Window (Left Side)
- List of all JIRA tickets with status symbols
- Selected ticket highlighted with ►
- Shows: JIRA key, summary, current stage, deployment env

### Timeline Window (Right Side)
- Detailed lifecycle view for selected ticket
- Pipeline progression showing all stages
- Environment deployment grid
- Blockers and warnings if any

## Quick Navigation

1. **Navigate tickets**: Use `j/k` (vim-style) or `↑/↓` arrow keys
2. **Search**: Press `/` and enter search query
3. **Filter**: Press `f` to filter by status
4. **Refresh**: Press `r` to refresh data
5. **Help**: Press `?` for help
6. **Quit**: Press `q` to exit

## Mock Scenarios to Explore

The app includes 10 realistic scenarios:

1. **PROJ-100**: Complete lifecycle (deployed to STG) ✓
2. **PROJ-101**: Stuck in PR review (waiting for approvals) ⏳
3. **PROJ-102**: Failed build blocking merge ❌
4. **PROJ-103**: Released but not deployed yet 📦
5. **PROJ-104**: Deployed to DEV only 🚀
6. **PROJ-105**: Multiple branches for same ticket 🌿
7. **PROJ-106**: Failed deployment to UAT ⚠️
8. **PROJ-107**: Brand new ticket (no branches) 🆕
9. **PROJ-108**: Branch created, no PR yet 📝
10. **PROJ-109**: Fully deployed through all environments 🎉

## Pipeline Stages

The timeline view shows vertical progression:
```
● JIRA       → PROJ-100 (done)
● BRANCH     → feature/PROJ-100-oauth-auth
● PR         → [PROJ-100] Implement user... (Approvals: 2/2)
● BUILD      → #1000 (success) Tests: 150/150
● RELEASE    → v1.5.0
```

Each stage shows:
- Status symbol: ● (done) ◐ (in progress) ○ (pending) ✗ (failed)
- Color coding: green (success) yellow (in progress) red (failed)
- Key details for that stage

## Deployments

Shows deployment status across all environments:
```
DEV: ●  UAT: ●  REG: ●  STG: ●  PROD: ○
```

- ● = Successfully deployed
- ○ = Not deployed yet
- ✗ = Deployment failed

## Tips

- Try filtering by **status** (e.g., "Done", "In Progress")
- Search for **PROJ-102** to see a failed build
- Search for **PROJ-106** to see a failed deployment
- Press **?** for help inside the app
- Press **Ctrl+R** to refresh data

Enjoy tracking your feature lifecycles!
