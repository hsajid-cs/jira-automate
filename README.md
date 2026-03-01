# JIRA Automation Script

Automate JIRA issue creation and worklog entries from CSV data.

## Features

- Bulk create JIRA issues from CSV file
- Automatically assign issues to team members
- Log work hours based on task duration
- Load credentials securely from environment variables

## Prerequisites

- Python 3.7+
- JIRA account with API access
- Valid JIRA API token

## Installation

1. Clone the repository:
```bash
git clone [<repository-url>](https://github.com/hsajid-cs/jira-automate.git)
cd jira-automate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:

Create a `.env` file in the project root with the following:
```env
API_TOKEN=your_jira_api_token
EMAIL=your_email@example.com
ISSUE_KEY=your_project_key
URL=https://your-domain.atlassian.net
```

## Usage

### Test Connection

Test your JIRA connection:
```bash
python test.py
```

### Run Automation

Process tasks from `data.csv`:
```bash
python automate.py
```

## CSV Format

The `data.csv` file should contain the following columns:

| Column | Description |
|--------|-------------|
| task_name | Name of the task |
| description | Task description |
| notes | Additional notes |
| start_date | Start date (YYYY-MM-DD) |
| end_date | End date (YYYY-MM-DD) |
| assignee_email | Email of assignee |
| progress | Progress percentage (0-100) |

## How It Works

1. Reads task data from `data.csv`
2. Resolves JIRA account IDs from email addresses
3. Creates or assigns JIRA issues
4. Logs work hours based on task duration
5. Adds detailed comments with task information

## Security

- Never commit your `.env` file
- Keep your API token secure
- Add `.env` to `.gitignore`

## License

MIT
