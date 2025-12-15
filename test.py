import requests
from requests.auth import HTTPBasicAuth
import json
import os
from dotenv import load_dotenv

load_dotenv()

JIRA_URL = os.getenv('URL')
EMAIL = os.getenv('EMAIL')
API_TOKEN = os.getenv('API_TOKEN')
PROJECT_KEY = "KAN"

auth = HTTPBasicAuth(EMAIL, API_TOKEN)
headers = {"Accept": "application/json", "Content-Type": "application/json"}

payload = {
    "fields": {
        "project": {"key": PROJECT_KEY},
        "summary": "Test issue from Python",
        "description": {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "This is a test issue to verify Jira API access."}
                    ]
                }
            ]
        },
        "issuetype": {"name": "Task"}
    }
}

r = requests.post(f"{JIRA_URL}/rest/api/3/issue", headers=headers, auth=auth, data=json.dumps(payload))

print(r.status_code)
print(r.text)
