import json
import os
import re
import subprocess
from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

issue_num = os.environ.get("ISSUE_NUMBER", "").strip()
issue_title = os.environ.get("ISSUE_TITLE", "").strip()
issue_body = os.environ.get("ISSUE_BODY", "").strip()
dispatch_task = os.environ.get("DISPATCH_TASK", "").strip()
repo_name = os.environ["REPO_NAME"]
base_branch = os.environ.get("BASE_BRANCH") or "main"

if issue_num:
    task_summary = f"Issue #{issue_num}: {issue_title}\n\n{issue_body}"
    branch_name = f"argon/issue-{issue_num}"
else:
    task_summary = f"Manual Dispatch Task:\n{dispatch_task}"
    branch_name = "argon/auto-task"

context_files = {}
for root, dirs, files in os.walk("."):
    dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules", ".github", "venv", ".venv"}]
    for fname in sorted(files):
        if fname.startswith(".env"):
            continue
        if fname.endswith((".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".css", ".json", ".md", ".yml", ".yaml", ".sh")):
            fpath = os.path.join(root, fname).lstrip("./")
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read()
                if len(content) <= 10000:
                    context_files[fpath] = content
            except Exception:
                pass

prompt = f"""
You are Argon, an anonymous autonomous Principal Software Engineer working for Mallik Group ({repo_name}).
Analyze the task below and produce complete, production-ready code changes to solve it cleanly.

Task:
{task_summary}

Repository Files (JSON map of relative_path -> content):
{json.dumps(context_files, indent=2)}

Return ONLY valid JSON matching this schema:
{{
  "pr_title": "Concise Pull Request title",
  "pr_body": "Detailed technical summary of the changes made by Argon",
  "comment_reply": "Short status update comment to post on the issue",
  "files": [
    {{
      "path": "relative/path/to/file",
      "content": "complete updated file content"
    }}
  ]
}}
"""

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
    config={"response_mime_type": "application/json"},
)

raw_text = response.text.strip().strip(chr(96)).removeprefix("json").strip()
plan = json.loads(raw_text)

files_to_write = plan.get("files", [])
if not files_to_write:
    print("Argon determined no file edits were needed.")
    raise SystemExit(0)

subprocess.run(["git", "config", "user.name", "argon-agent[bot]"], check=True)
subprocess.run(["git", "config", "user.email", "argon-agent[bot]@users.noreply.github.com"], check=True)
subprocess.run(["git", "checkout", "-B", branch_name], check=True)

for item in files_to_write:
    rel_path = item["path"].lstrip("/")
    if ".." in rel_path.split("/") or rel_path.startswith(".env"):
        continue
    parent = os.path.dirname(rel_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(rel_path, "w", encoding="utf-8") as f:
        f.write(item["content"])

subprocess.run(["git", "add", "."], check=True)
commit_msg = f"feat(argon): resolve #{issue_num}" if issue_num else "feat(argon): automated task update"
subprocess.run(["git", "commit", "-m", commit_msg], check=True)
subprocess.run(["git", "push", "-u", "origin", branch_name, "--force"], check=True)

pr_title = plan.get("pr_title") or f"[Argon] {issue_title[:60] or 'Autonomous Update'}"
closes_tag = f"\n\nCloses #{issue_num}" if issue_num else ""
pr_body = f"🤖 **Autonomous Pull Request by Argon Agent**\n\n{plan.get('pr_body', '')}{closes_tag}".strip()

pr_proc = subprocess.run(
    ["gh", "pr", "create", "--base", base_branch, "--head", branch_name, "--title", pr_title, "--body", pr_body],
    capture_output=True,
    text=True,
)
pr_url = pr_proc.stdout.strip()
print("Created PR:", pr_url)

if issue_num:
    reply = plan.get("comment_reply") or "Argon Agent has implemented the requested changes."
    comment_body = f"🤖 **Argon Autonomous Agent**\n\n{reply}\n\n🔗 **Pull Request:** {pr_url}"
    subprocess.run(["gh", "issue", "comment", issue_num, "--body", comment_body], check=False)
