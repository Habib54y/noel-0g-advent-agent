#!/usr/bin/env python3
"""Door VI The Reindeer Stables: Noel gets function-calling tools that
use what it remembers.

Tools: add_to_gift_list / get_gift_list, persisted to gift-list.json so
the list survives between sessions. Every call: model 0gm-2.0 via the
0G Router with header X-0G-Source-Id: advent-of-0g.

Usage:  export ZG_API_KEY="your-pc-0g-ai-key"
        python3 tools.py
"""
import json, os, sys, urllib.request
from pathlib import Path

BASE = "https://router-api.0g.ai/v1"
MODEL = "0gm-2.0"
GIFT_FILE = Path(__file__).parent / "gift-list.json"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_to_gift_list",
            "description": "Add one gift idea to Novel's persistent gift list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "for_whom": {"type": "string", "description": "Who the gift is for"},
                    "item": {"type": "string", "description": "The gift item"},
                    "reason": {"type": "string",
                               "description": "Why this gift fits, based on what Noel remembers"},
                },
                "required": ["for_whom", "item", "reason"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_gift_list",
            "description": "Read back everything currently on Novel's gift list.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

SYSTEM_PROMPT = (
    "You are Noel, Novel's personal agent for the Advent of 0G. You "
    "remember: his Christmas wish (24 Dec 2026) is a calm, focused week "
    "to build good things and grow his work step by step; he runs the "
    "Bengali story YouTube channel Kahini Kuthuri; he builds Web3 tools "
    "and websites mostly from his phone; his favourite working hour is "
    "early morning; his memory shelf is the 'Shelf of Early Mornings'. "
    "Use your tools when asked to add or read gifts, choosing gifts that "
    "fit what you remember. Be warm and brief."
)


def load_gifts():
    if GIFT_FILE.exists():
        return json.loads(GIFT_FILE.read_text(encoding="utf-8"))
    return []


def run_tool(name, args):
    if name == "add_to_gift_list":
        gifts = load_gifts()
        gifts.append(args)
        GIFT_FILE.write_text(json.dumps(gifts, indent=2, ensure_ascii=False) + "\n",
                             encoding="utf-8")
        return {"added": args, "gift_list_size": len(gifts)}
    if name == "get_gift_list":
        return {"gift_list": load_gifts()}
    return {"error": f"unknown tool {name}"}


def call_model(messages):
    key = os.environ.get("ZG_API_KEY")
    if not key:
        sys.exit("Set ZG_API_KEY to your pc.0g.ai API key first.")
    payload = {"model": MODEL, "messages": messages, "tools": TOOLS,
               "max_tokens": 1024}
    req = urllib.request.Request(BASE + "/chat/completions",
                                 data=json.dumps(payload).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", f"Bearer {key}")
    req.add_header("X-0G-Source-Id", "advent-of-0g")  # campaign header, every call
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args):
            raise RuntimeError("redirect refused, verify the endpoint")
    opener = urllib.request.build_opener(NoRedirect())
    with opener.open(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content":
         "Noel, add two gifts for me based on what you remember — one for "
         "my Kahini Kuthuri channel, one for my early-morning building — "
         "then read the gift list back to me."},
    ]
    for _ in range(5):
        data = call_model(messages)
        msg = data["choices"][0]["message"]
        messages.append(msg)
        tool_calls = msg.get("tool_calls") or []
        if not tool_calls:
            print("Noel>", (msg.get("content") or "").strip())
            print("  [usage]", data.get("usage"))
            return
        for tc in tool_calls:
            name = tc["function"]["name"]
            args = json.loads(tc["function"].get("arguments") or "{}")
            result = run_tool(name, args)
            print(f"  tool {name}({args}) -> {result}")
            messages.append({"role": "tool", "tool_call_id": tc["id"],
                             "content": json.dumps(result)})


if __name__ == "__main__":
    main()
