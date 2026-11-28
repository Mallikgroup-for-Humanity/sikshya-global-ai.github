#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "=================================================="
echo "  ARGON AUTONOMOUS AGENT - ONE-TIME FULL SETUP"
echo "=================================================="

if [ ! -d ".git" ]; then
  echo "❌ Error: Run this script inside your repository folder (e.g., cd ~/sikshya-global-ai)"
  exit 1
fi

REPO_URL=$(git remote get-url mallikgroup 2>/dev/null || git remote get-url origin 2>/dev/null || true)
REPO_SLUG=$(echo "$REPO_URL" | sed -E 's#(git@github.com:|https://github.com/)##; s#\.git$##')

if [ -z "$REPO_SLUG" ]; then
  read -p "Enter GitHub repo (e.g., Mallikgroup-for-Humanity/sikshya-global-ai): " REPO_SLUG
fi

DEFAULT_BRANCH=$(git symbolic-ref --short HEAD 2>/dev/null || echo "main")
REMOTE_NAME=$(git remote | grep -E '^(mallikgroup|origin)$' | head -n 1)
REMOTE_NAME=${REMOTE_NAME:-origin}

echo "✓ Target Repo:   $REPO_SLUG"
echo "✓ Git Remote:    $REMOTE_NAME ($DEFAULT_BRANCH)"

gh repo set-default "$REPO_SLUG" >/dev/null 2>&1 || true

if [ -z "$GEMINI_API_KEY" ]; then
  for ENV_FILE in ".env" "$HOME/.env" "$HOME/mallik_kb_agent/.env"; do
    if [ -f "$ENV_FILE" ]; then
      KEY_VAL=$(grep -E '^GEMINI_API_KEY=' "$ENV_FILE" | head -n 1 | cut -d '=' -f2- | tr -d '"' | tr -d "'")
      if [ -n "$KEY_VAL" ]; then
        GEMINI_API_KEY="$KEY_VAL"
        echo "✓ Loaded GEMINI_API_KEY from $ENV_FILE"
        break
      fi
    fi
  done
fi

if [ -z "$GEMINI_API_KEY" ]; then
  read -s -p "Paste your GEMINI_API_KEY (hidden): " GEMINI_API_KEY
  echo ""
fi

if [ -z "$GEMINI_API_KEY" ]; then
  echo "❌ Error: GEMINI_API_KEY cannot be empty."
  exit 1
fi

printf '%s' "$GEMINI_API_KEY" | gh secret set GEMINI_API_KEY --repo "$REPO_SLUG"
echo "✓ Uploaded GEMINI_API_KEY secret to GitHub Actions"

gh api -X PUT "repos/$REPO_SLUG/actions/permissions/workflow" \
  -f default_workflow_permissions=write \
  -F can_approve_pull_request_reviews=true >/dev/null 2>&1 || true

mkdir -p .github/workflows scripts

cat << 'EOF' > .github/workflows/argon-agent.yml
name: Argon Autonomous Agent

on:
  issues:
    types: [opened, labeled]
  workflow_dispatch:
    inputs:
      task:
        description: "Direct task instruction for Argon Agent"
        required: true
        default: "Audit repository health and improve documentation"

permissions:
  contents: write
  pull-requests: write
  issues: write

jobs:
  argon-autonomous-worker:
    if: github.actor != 'argon-agent[bot]'
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Repository
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install Dependencies
        run: pip install --quiet google-genai

      - name: Execute Argon Autonomous Agent
        env:
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          ISSUE_NUMBER: ${{ github.event.issue.number }}
          ISSUE_TITLE: ${{ github.event.issue.title }}
          ISSUE_BODY: ${{ github.event.issue.body }}
          DISPATCH_TASK: ${{ github.event.inputs.task }}
          REPO_NAME: ${{ github.repository }}
          BASE_BRANCH: ${{ github.event.repository.default_branch }}
        run: python3 scripts/argon_agent.py
EOF

cat << 'EOF' > scripts/argon_agent.py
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
EOF

python3 -m py_compile scripts/argon_agent.py
echo "✓ Verified scripts/argon_agent.py syntax"

git add .github/workflows/argon-agent.yml scripts/argon_agent.py
git commit -m "feat: deploy Argon autonomous coding agent" || echo "✓ Files already committed"
git push "$REMOTE_NAME" "$DEFAULT_BRANCH"
echo "✓ Pushed Argon Agent workflow to $REPO_SLUG ($DEFAULT_BRANCH)"

echo "Triggering live test issue for Argon Agent..."
gh issue create \
  --repo "$REPO_SLUG" \
  --title "[Argon Test] Add system health check utility" \
  --body "Create a lightweight health check module returning service status and timestamp."

echo "=================================================="
echo "  ✅ ARGON AGENT DEPLOYED & RUNNING!"
echo "  Check progress with: gh run watch --repo $REPO_SLUG"
echo "=================================================="
