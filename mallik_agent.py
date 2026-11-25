#!/usr/bin/env python3
import datetime
import json
import os
import pathlib
import time
import urllib.error
import urllib.request

AGENT_VERSION = "2.4"
BASE_DIR = pathlib.Path.home() / "sikshya-global-ai"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

def load_env(env_path: pathlib.Path) -> dict:
    env = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env

def check_local_llm() -> str:
    for url in ("[http://127.0.0.1:11434/api/tags](http://127.0.0.1:11434/api/tags)", "[http://127.0.0.1:8080/health](http://127.0.0.1:8080/health)"):
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return f"ONLINE ({url})"
        except Exception:
            continue
    return "OFFLINE"

def probe_gemini_with_backoff(api_key: str) -> str:
    if not api_key:
        return "SKIPPED (no GEMINI_API_KEY in .env)"
    url = f"[https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=](https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=){api_key}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": "Reply with OK"}]}]
    }).encode("utf-8")
    delays = [2, 4, 8]
    for attempt, delay in enumerate(delays, start=1):
        req = urllib.request.Request(
            url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    return f"ONLINE (attempt {attempt})"
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print(f"[WARN] HTTP 429 Too Many Requests (attempt {attempt}/{len(delays)}), backing off {delay}s...")
                time.sleep(delay)
            else:
                return f"HTTP_ERROR_{e.code}"
        except Exception as e:
            return f"UNREACHABLE ({e})"
    return "RATE_LIMITED_429_AFTER_RETRIES"

def main():
    now = datetime.datetime.now().astimezone()
    env = load_env(BASE_DIR / ".env")
    local_status = check_local_llm()
    cloud_status = probe_gemini_with_backoff(env.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY", ""))

    py_files = sorted([p.name for p in BASE_DIR.glob("*.py")])
    html_files = sorted([p.name for p in BASE_DIR.glob("*.html")])

    report_lines = [
        f"=== MALLIK AGENT v{AGENT_VERSION} | 7G & LLM HARNESS REPORT ===",
        f"Timestamp : {now.strftime('%Y-%m-%d %H:%M:%S %Z')}",
        f"Workspace : {BASE_DIR}",
        f"Local LLM : {local_status}",
        f"Cloud API : {cloud_status}",
        f"Env Keys  : MALLIK_GROUP_API_KEY={'SET' if env.get('MALLIK_GROUP_API_KEY') else 'MISSING'}, "
        f"GEMINI_API_KEY={'SET' if env.get('GEMINI_API_KEY') else 'MISSING'}, "
        f"OPENAI_API_KEY={'SET' if env.get('OPENAI_API_KEY') else 'MISSING'}",
        f"Python    : {', '.join(py_files) if py_files else 'none'}",
        f"Web/7G    : {', '.join(html_files) if html_files else 'check project subdir'}",
        "==========================================================",
    ]
    report_text = "\n".join(report_lines)
    out_file = REPORT_DIR / f"report_7g_{now.strftime('%Y%m%d')}.txt"
    out_file.write_text(report_text + "\n", encoding="utf-8")
    print(report_text)
    print(f"[SAVED] {out_file}")

if __name__ == "__main__":
    main()
