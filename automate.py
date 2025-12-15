import csv
import requests
import json
import os
from dateutil.parser import parse
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv

# -------------------------
# Load environment variables
# -------------------------
load_dotenv()
JIRA_URL = os.getenv('URL')                 
EMAIL = os.getenv('EMAIL')                  
API_TOKEN = os.getenv('API_TOKEN')          
PROJECT_KEY = "KAN"                         

auth = HTTPBasicAuth(EMAIL, API_TOKEN)
headers = {"Accept": "application/json", "Content-Type": "application/json"}

# -------------------------
# Cache accountId for emails
# -------------------------
account_cache = {}
def get_account_id(email):
    if email in account_cache:
        return account_cache[email]

    r = requests.get(
        f"{JIRA_URL}/rest/api/3/user/search",
        headers=headers,
        auth=auth,
        params={"query": email}
    )
    users = r.json()
    if not users:
        raise Exception(f"No Jira user found for {email}")
    account_id = users[0]["accountId"]
    account_cache[email] = account_id
    return account_id

# -------------------------
# Create Jira issue
# -------------------------
def create_issue(summary, description, assignee_email, start_date, end_date, progress):
    account_id = get_account_id(assignee_email)
    adf_description = {
        "type": "doc",
        "version": 1,
        "content": [
            {"type": "paragraph", "content": [{"type": "text", "text": description}]},
            {"type": "paragraph", "content": [{"type": "text", "text": f"Task created: {start_date}"}]},
            {"type": "paragraph", "content": [{"type": "text", "text": f"Task completed: {end_date}"}]},
            {"type": "paragraph", "content": [{"type": "text", "text": f"Progress: {progress}%"}]}
        ]
    }

    payload = {
        "fields": {
            "project": {"key": PROJECT_KEY},
            "summary": summary,
            "description": adf_description,
            "issuetype": {"name": "Task"},
            "assignee": {"accountId": account_id}
        }
    }

    r = requests.post(
        f"{JIRA_URL}/rest/api/3/issue",
        headers=headers,
        auth=auth,
        data=json.dumps(payload)
    )
    if r.status_code in (200, 201):
        return r.json()["key"]
    else:
        print("Issue creation failed:", r.text)
        return None

# -------------------------
# Transition issue to Done
# -------------------------
def transition_to_done(issue_key):
    r = requests.get(f"{JIRA_URL}/rest/api/3/issue/{issue_key}/transitions",
                     headers=headers, auth=auth)
    transitions = r.json().get("transitions", [])
    
    done_transition = next((t for t in transitions if t["name"].lower() == "done"), None)
    if not done_transition:
        print(f"No 'Done' transition found for {issue_key}")
        return False
    
    payload = {"transition": {"id": done_transition["id"]}}
    r = requests.post(f"{JIRA_URL}/rest/api/3/issue/{issue_key}/transitions",
                      headers=headers, auth=auth, data=json.dumps(payload))
    if r.status_code in (200, 204):
        print(f"{issue_key} moved to Done")
        return True
    else:
        print(f"Failed to transition {issue_key}: {r.text}")
        return False

# -------------------------
# Log work in ADF format
# -------------------------
def log_work(issue_key, start_date, end_date, assignee_email):
    start = parse(start_date)
    end = parse(end_date)
    days = (end - start).days + 1
    hours = max(1, days * 2)  # Example: 2h per day
    started_ts = start.strftime("%Y-%m-%dT10:00:00.000+0500")

    comment_adf = {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "paragraph",
                "content": [
                    {"type": "text", "text": f"Work logged by {assignee_email} for {hours}h"}
                ]
            }
        ]
    }

    payload = {
        "timeSpent": f"{hours}h",
        "started": started_ts,
        "comment": comment_adf
    }

    r = requests.post(
        f"{JIRA_URL}/rest/api/3/issue/{issue_key}/worklog",
        headers=headers,
        auth=auth,
        data=json.dumps(payload)
    )

    if r.status_code not in (200, 201):
        print(f"Worklog failed for {issue_key}:", r.text)
    return hours

# -------------------------
# Main automation
# -------------------------
with open("data.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        issue_summary = row['task_name']  # Only task name
        issue_description = row.get("description", "") + "\n" + row.get("notes", "")
        start_date = row["start_date"]
        end_date = row["end_date"]
        assignee_email = row["assignee_email"]
        progress = row.get("progress", "100")  # Past tasks are 100%

        # Create Jira issue
        issue_key = create_issue(issue_summary, issue_description, assignee_email, start_date, end_date, progress)
        if not issue_key:
            continue

        # Transition to Done
        transition_to_done(issue_key)

        # Log work
        hours_logged = log_work(issue_key, start_date, end_date, assignee_email)

        print(f"Created {issue_key} | Logged {hours_logged}h | {assignee_email} | Progress: {progress}%")
