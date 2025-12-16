# Feature Lifecycle Tracker

A simple Terminal User Interface (TUI) application for tracking feature lifecycles across JIRA, Bitbucket, TeamCity, and Jenkins.

Built with **PyTermGUI** for a lightweight, straightforward terminal experience.

## Features

- **Simple two-window layout**: Ticket list on the left, timeline details on the right
- **Pipeline visualization**: Clear vertical display showing lifecycle progression (JIRA → Branches → PRs → Builds → Releases → Deployments)
- **Search & filtering**: Find tickets by JIRA key, summary, or status
- **Environment tracking**: See deployment status across DEV/UAT/REG/STG/PROD
- **Status indicators**: Color-coded symbols (●/◐/○/✗) for each stage
- **Mock data**: 10+ realistic scenarios covering various lifecycle states
- **Vim-style navigation**: j/k for up/down, simple keyboard shortcuts

## Lifecycle Flow

```
JIRA Ticket → Branch → Pull Request → Build → Release → Deploy (DEV → UAT → REG → STG)
```

## Installation

### Prerequisites

- Python 3.10 or higher

### Install Dependencies

```bash
# Install from requirements.txt
pip install -r requirements.txt

# Or install as a package
pip install -e .
```

### Dependencies

- `pytermgui>=7.0.0` - Simple TUI framework
- `pydantic>=2.0.0` - Data validation

## Usage

### Run the Application

```bash
# Run as module
python -m lifecycle_tracker.app

# Or if installed as package
lifecycle-tracker
```

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `q` | Quit application |
| `j/k` or `↑/↓` | Navigate ticket list up/down |
| `/` | Search for tickets |
| `f` | Filter by status |
| `r` | Refresh data |
| `?` | Show help |

## Architecture

### Project Structure

```
lifecycle/
├── src/
│   └── lifecycle_tracker/
│       ├── app.py                  # Main PyTermGUI application
│       ├── models/                 # Data models (Pydantic)
│       │   ├── enums.py            # Status enums
│       │   ├── jira.py             # JIRA models
│       │   ├── bitbucket.py        # Branch/PR models
│       │   ├── teamcity.py         # Build/Release models
│       │   ├── jenkins.py          # Deployment models
│       │   └── lifecycle.py        # Lifecycle aggregation
│       ├── mock_data/              # Mock data generation
│       │   ├── generator.py        # 10 realistic scenarios
│       │   └── data_store.py       # In-memory store
│       └── services/               # Business logic
│           ├── lifecycle_service.py
│           └── search_service.py
└── tests/                          # Test suite
```

### Mock Data Scenarios

The application includes 10 realistic mock scenarios:

1. **Complete lifecycle** - JIRA ticket deployed through STG
2. **PR in review** - Builds passing, waiting for approvals
3. **Failed build** - Build failures blocking PR merge
4. **Released but not deployed** - Release created, no deployments yet
5. **DEV only** - Deployed to DEV environment only
6. **Multiple branches** - Same ticket with multiple branches/PRs
7. **Failed deployment** - Deployment failure blocking progress
8. **New ticket** - Just created, no branches yet
9. **Branch without PR** - Development in progress
10. **Fully deployed** - Deployed through all environments including PROD

## Integration with Real APIs

The application is designed for easy integration with real APIs:

### Replace Mock Data Store

1. **JIRA API**: Replace `InMemoryDataStore` with `JiraAPIClient`
2. **Bitbucket API**: Add `BitbucketAPIClient` for branches and PRs
3. **TeamCity API**: Implement `TeamCityAPIClient` for builds and releases
4. **Jenkins API**: Create `JenkinsAPIClient` for deployments

### Example Integration

```python
# In data_store.py
class APIDataStore:
    def __init__(self):
        self.jira_client = JiraAPIClient(url=JIRA_URL, token=JIRA_TOKEN)
        self.bitbucket_client = BitbucketAPIClient(url=BB_URL, token=BB_TOKEN)
        self.teamcity_client = TeamCityAPIClient(url=TC_URL, token=TC_TOKEN)
        self.jenkins_client = JenkinsAPIClient(url=JEN_URL, token=JEN_TOKEN)

    def get_lifecycle_by_jira_key(self, jira_key: str) -> LifecycleState:
        # Fetch from real APIs
        ticket = self.jira_client.get_ticket(jira_key)
        branches = self.bitbucket_client.get_branches(jira_key)
        # ... etc
```

## Status Color Coding

- 🟢 **Green**: Success, Done, Merged, Approved
- 🔴 **Red**: Failed, Declined, Abandoned
- 🟡 **Yellow**: In Progress, Running
- 🔵 **Blue**: Backlog, Todo
- ⚪ **Gray**: Pending, None, Cancelled

## Features in Detail

### Search & Filter

- **Text search**: Search by JIRA key, summary, or description
- **Status filter**: Filter by ticket status (Backlog, In Progress, Done, etc.)
- **Assignee filter**: Filter by assigned developer

### Timeline View

Horizontal pipeline showing:
- **JIRA**: Ticket status, assignee, priority
- **Branches**: Branch name, status, commit info
- **Pull Requests**: PR status, approvals, reviewers
- **Builds**: Build status, test results
- **Release**: Version, release date
- **Deployments**: Environment grid with deployment status

### Environment Grid

2x2 grid showing deployment status for:
- DEV (Development)
- UAT (User Acceptance Testing)
- REG (Regression)
- STG (Staging)

## Contributing

This is a standalone TUI application. To extend:

1. Add new widgets in `widgets/`
2. Create additional screens in `screens/`
3. Extend models in `models/`
4. Add business logic in `services/`

## License

MIT License

## Author

Built with Textual - Modern Python TUI framework
