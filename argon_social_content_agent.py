#!/usr/bin/env python3
import json
from pathlib import Path

LEDGER = Path.home() / ".argon_social_ledger.json"
def load():
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {"posts": [], "earnings": []}
def save(d):
    LEDGER.write_text(json.dumps(d, indent=2))

print("Argon Social & Creator Ledger ready. Commands: draft <platform> <topic> | earn <platform> <amount> <curr> | status | exit")
while True:
    try:
        parts = input("argon> ").strip().split()
    except (EOFError, KeyboardInterrupt):
        break
    if not parts: continue
    cmd = parts[0].lower()
    d = load()
    if cmd == "exit": break
    elif cmd == "draft" and len(parts) >= 3:
        d["posts"].append({"platform": parts[1], "topic": " ".join(parts[2:])})
        save(d); print("Queued draft.")
    elif cmd == "earn" and len(parts) >= 4:
        d["earnings"].append({"platform": parts[1], "amount": float(parts[2]), "currency": parts[3].upper()})
        save(d); print("Logged earning.")
    elif cmd == "status":
        print(f"Drafts: {len(d['posts'])} | Earning logs: {len(d['earnings'])}")
        for e in d["earnings"][-5:]: print("  -", e)
    else:
        print("Use: draft <platform> <topic> | earn <platform> <amount> <curr> | status | exit")
