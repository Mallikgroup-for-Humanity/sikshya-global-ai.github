#!/usr/bin/env python3
# Copyright (c) 2026 Niraj Mallik (@nirajmallik143-hub) | MIT License
import sys
import os
import re
import time
import json
import sqlite3
import hashlib
import threading
import urllib.request

DB_PATH = os.path.expanduser("~/sikshya-global-ai/data/hyper_cache.db")
LOCAL_URL = "http://127.0.0.1:8080/v1/chat/completions"
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview")
SYS_PROMPT = "Return exact answer or code only. Maximum 2 sentences. Zero filler."


def _init_db() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS kv_cache (qhash TEXT PRIMARY KEY, prompt TEXT, answer TEXT, ts REAL)"
    )
    conn.commit()
    return conn


def _norm_hash(text: str) -> str:
    clean = re.sub(r"\s+", " ", text.strip().lower())
    return hashlib.blake2b(clean.encode("utf-8"), digest_size=16).hexdigest()


def _race_online(prompt: str, win_event: threading.Event, result_box: dict) -> None:
    if not GEMINI_KEY:
        return
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:streamGenerateContent?alt=sse&key={GEMINI_KEY}"
    payload = {
        "systemInstruction": {"parts": [{"text": SYS_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 120},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=4) as resp:
            chunks = []
            for raw in resp:
                if win_event.is_set() and result_box.get("winner") != "ONLINE":
                    return
                line = raw.decode("utf-8", errors="ignore").strip()
                if not line.startswith("data: "):
                    continue
                data = json.loads(line[6:])
                for p in data.get("candidates", [{}])[0].get("content", {}).get("parts", []):
                    tok = p.get("text", "")
                    if tok:
                        if not win_event.is_set():
                            result_box["winner"] = "ONLINE"
                            result_box["ttft_ms"] = (time.perf_counter() - result_box["t0"]) * 1000
                            win_event.set()
                        if result_box.get("winner") == "ONLINE":
                            sys.stdout.write(tok)
                            sys.stdout.flush()
                            chunks.append(tok)
            if result_box.get("winner") == "ONLINE":
                result_box["text"] = "".join(chunks)
    except Exception:
        pass


def _race_offline(prompt: str, win_event: threading.Event, result_box: dict) -> None:
    payload = {
        "model": "qwen2.5-local",
        "messages": [
            {"role": "system", "content": SYS_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 80,
        "cache_prompt": True,
        "stream": True,
    }
    req = urllib.request.Request(
        LOCAL_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            chunks = []
            for raw in resp:
                if win_event.is_set() and result_box.get("winner") != "OFFLINE":
                    return
                line = raw.decode("utf-8", errors="ignore").strip()
                if not line.startswith("data: ") or line == "data: [DONE]":
                    continue
                data = json.loads(line[6:])
                tok = data.get("choices", [{}])[0].get("delta", {}).get("content", "")
                if tok:
                    if not win_event.is_set():
                        result_box["winner"] = "OFFLINE"
                        result_box["ttft_ms"] = (time.perf_counter() - result_box["t0"]) * 1000
                        win_event.set()
                    if result_box.get("winner") == "OFFLINE":
                        sys.stdout.write(tok)
                        sys.stdout.flush()
                        chunks.append(tok)
            if result_box.get("winner") == "OFFLINE":
                result_box["text"] = "".join(chunks)
    except Exception:
        pass


def solve_under_1s(prompt: str) -> None:
    t0 = time.perf_counter()
    conn = _init_db()
    qhash = _norm_hash(prompt)

    # Tier 0: Sub-millisecond RAM/SQLite Instant Recall
    row = conn.execute("SELECT answer FROM kv_cache WHERE qhash = ?", (qhash,)).fetchone()
    if row:
        ms = (time.perf_counter() - t0) * 1000
        print(f"{row[0]}\n\n[TIER-0 INSTANT CACHE | {ms:.2f} ms]")
        return

    # Tier 1 & 2: Parallel Online + Offline Speculative Race
    win_event = threading.Event()
    result_box = {"t0": t0, "winner": None, "ttft_ms": 0.0, "text": ""}

    t_on = threading.Thread(target=_race_online, args=(prompt, win_event, result_box), daemon=True)
    t_off = threading.Thread(target=_race_offline, args=(prompt, win_event, result_box), daemon=True)
    t_on.start()
    t_off.start()

    win_event.wait(timeout=8.0)
    if result_box["winner"] == "ONLINE":
        t_on.join(timeout=6.0)
    elif result_box["winner"] == "OFFLINE":
        t_off.join(timeout=8.0)

    total_ms = (time.perf_counter() - t0) * 1000
    answer = result_box.get("text", "").strip()
    if answer:
        conn.execute(
            "INSERT OR REPLACE INTO kv_cache (qhash, prompt, answer, ts) VALUES (?, ?, ?, ?)",
            (qhash, prompt, answer, time.time()),
        )
        conn.commit()
        print(f"\n\n[{result_box['winner']} | First Token: {result_box['ttft_ms']:.0f} ms | Total: {total_ms:.0f} ms]")
    else:
        print("\n[ERROR: Start 'localai' in Termux or check internet]")


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]).strip()
    if q:
        solve_under_1s(q)
