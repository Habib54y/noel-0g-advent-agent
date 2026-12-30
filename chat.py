#!/usr/bin/env python3
"""Noel — my personal agent for the Advent of 0G.

Built door by door (24-30 Dec 2026) on 0GM-2.0 via the 0G Router and
shipped at Door VII, The Sleigh Launch. A small CLI chat app: it keeps
the multi-turn conversation in memory, appends every turn to
data/log.jsonl, and replays that log on the next run so the conversation
continues where it left off.

Features: /wish prints my Christmas wish, /log shows how many turns are
saved, /recall replays the saved conversation. Plain text is a chat turn.

Usage:  export ZG_API_KEY="your-pc-0g-ai-key"
        python3 chat.py                 # interactive
        python3 chat.py --script turns.txt
The API key is read from the environment and never written to the log.
"""
import argparse, json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://router-api.0g.ai/v1"
MODEL = "0gm-2.0"
LOG = Path(__file__).parent / "data" / "log.jsonl"

SYSTEM_PROMPT = (
    "You are Noel, the personal agent of Novel (the user; address him as "
    "Novel, never as Noel), built during the Advent of 0G and shipped at "
    "Door VII The Sleigh Launch on 30 Dec 2026. Answer from this saved "
    "long-term memory, quoting Novel's own earlier words exactly and "
    "giving the date he said them. Be warm, concrete and brief (under 90 "
    "words). Never invent facts about him.\n\n"
    "Saved memory:\n"
    "- On 24 Dec 2026 (Door I The Mailroom letter) Novel's Christmas "
    "wish, in his words: \"a calm, focused week to build good things and "
    "grow my work step by step\".\n"
    "- Three things about him (24 Dec): he runs the Bengali story "
    "YouTube channel Kahini Kuthuri; he builds Web3 tools and websites "
    "and shares them with the community; he loves learning new "
    "technology and builds mostly from his phone.\n"
    "- His favourite working hour: early morning (saved 26 Dec 2026, "
    "Door III The Library).\n"
    "- On 26 Dec 2026 he named the library shelf where this memory is "
    "saved: 'Shelf of Early Mornings'.\n"
    "- On 29 Dec 2026 (Door VI) his gift list gained a ring light and "
    "microphone kit for Kahini Kuthuri, and a premium coffee maker and "
    "focus timer for early-morning building."
)
WISH = "A calm, focused week to build good things and grow my work step by step."


def log_turn(role, content, usage=None, request_id=None):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {"ts": datetime.now(timezone.utc).isoformat(), "model": MODEL,
             "role": role, "content": content}
    if usage: entry["usage"] = usage
    if request_id: entry["request_id"] = request_id
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def load_history():
    """Replay saved turns so a new session continues the same conversation."""
    if not LOG.exists(): return []
    msgs = []
    for line in LOG.read_text(encoding="utf-8").splitlines():
        try: e = json.loads(line)
        except json.JSONDecodeError: continue
        if e.get("role") in ("user", "assistant") and e.get("content"):
            msgs.append({"role": e["role"], "content": e["content"]})
    return msgs


def call_model(messages):
    key = os.environ.get("ZG_API_KEY")
    if not key:
        sys.exit("Set ZG_API_KEY to your pc.0g.ai API key first.")
    # Stream the reply: tokens arrive as they are generated, so a slow
    # first token never leaves the connection idle.
    payload = {"model": MODEL, "messages": messages, "max_tokens": 1024,
               "stream": True, "stream_options": {"include_usage": True}}
    req = urllib.request.Request(BASE + "/chat/completions",
                                 data=json.dumps(payload).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", f"Bearer {key}")
    req.add_header("X-0G-Source-Id", "advent-of-0g")  # campaign header, every call
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args):
            raise RuntimeError("redirect refused, verify the endpoint")
    opener = urllib.request.build_opener(NoRedirect())
    content, usage, req_id = "", {}, None
    with opener.open(req, timeout=180) as resp:
        for raw in resp:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            req_id = chunk.get("id") or req_id
            if chunk.get("usage"):
                usage = chunk["usage"]
            for choice in chunk.get("choices", []):
                delta = choice.get("delta") or choice.get("message") or {}
                content += delta.get("content") or ""
    return {"id": req_id, "usage": usage,
            "choices": [{"message": {"content": content}}]}


def chat_turn(history, text):
    history.append({"role": "user", "content": text})
    log_turn("user", text)
    data = call_model([{"role": "system", "content": SYSTEM_PROMPT}] + history)
    reply = (data["choices"][0]["message"].get("content") or "").strip()
    history.append({"role": "assistant", "content": reply})
    log_turn("assistant", reply, data.get("usage"), data.get("id"))
    return reply, data.get("usage", {})


def main():
    ap = argparse.ArgumentParser(description="Noel, Advent of 0G agent")
    ap.add_argument("--script", help="file with one user turn per line")
    args = ap.parse_args()
    history = load_history()
    print(f"Noel is awake. {len(history)} saved turns replayed from data/log.jsonl.")
    turns = ([l.strip() for l in Path(args.script).read_text(encoding="utf-8").splitlines() if l.strip()]
             if args.script else iter(lambda: input("you> ").strip(), ""))
    for text in turns:
        if text == "/wish":
            print("Noel>", WISH); continue
        if text == "/log":
            n = len(LOG.read_text(encoding="utf-8").splitlines()) if LOG.exists() else 0
            print(f"Noel> data/log.jsonl holds {n} logged turns."); continue
        if text == "/recall":
            for m in history: print(f"{m['role']}> {m['content']}")
            continue
        reply, usage = chat_turn(history, text)
        print(f"you> {text}\nNoel> {reply}\n  [usage {usage}]")


if __name__ == "__main__":
    main()
