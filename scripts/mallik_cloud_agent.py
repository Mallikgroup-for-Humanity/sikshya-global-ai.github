import os
import requests
from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
repo = os.environ.get("REPO_NAME", "")
issue_num = os.environ.get("ISSUE_NUMBER", "")
token = os.environ.get("GITHUB_TOKEN", "")

SYSTEM_PROMPT = """
You are the Autonomous Operations & Engineering Agent for Mallik Group (Mallikgroup-for-Humanity).
Respond concisely with actionable technical solutions, code patches, or project updates.
"""

if issue_num:
    prompt = f"New Issue in {repo}:\nTitle: {os.environ.get('ISSUE_TITLE')}\nDetails: {os.environ.get('ISSUE_BODY')}"
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"{SYSTEM_PROMPT}\n\n{prompt}"
    )
    url = f"https://api.github.com/repos/{repo}/issues/{issue_num}/comments"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    requests.post(url, headers=headers, json={"body": response.text})
else:
    print("Scheduled heartbeat check complete for", repo)
