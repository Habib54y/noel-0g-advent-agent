# Noel — my Advent of 0G agent 🛷

Noel is my personal agent, built door by door during the **Advent of 0G**
(24–30 Dec 2026) on **0GM-2.0** via the 0G Router, and shipped at
Door VII, The Sleigh Launch.

Built by **Novel** ([@Novelp99](https://x.com/Novelp99) · GitHub
[Habib54y](https://github.com/Habib54y)) — mostly from my phone.

## The week

| Door | Day | What Noel gained |
|---|---|---|
| I · The Mailroom | 24 Dec | A letter: my Christmas wish + three things about me |
| II · The Toy Factory | 25 Dec | A chat app with its own name, system prompt and a saved log (`/wish`, `/log`, `/recall`) |
| III · The Library | 26 Dec | Long-term memory: a >65,536-token conversation saved on the 'Shelf of Early Mornings' |
| IV · The Whispering Gallery | 27 Dec | Fresh-session recall — answered from memory with no history replayed |
| V · The Workbench | 28 Dec | `0gm-memory` installed for my coding agent; old sessions saved and quoted back with dates |
| VI · The Reindeer Stables | 29 Dec | Function-calling tools that use memory: `add_to_gift_list` / `get_gift_list` |
| VII · The Sleigh Launch | 30 Dec | Shipped: this public repo + the Memory Card below |

## Memory Card (Door VII, asked again on 30 Dec 2026)

**What did you ask?** What was my Christmas wish?

**Noel answered:**

> Novel, your Christmas wish on 24 Dec 2026 was: "a calm, focused week to
> build good things and grow my work step by step."

**The date it quoted:** 24 Dec

## What Noel remembers

- My Christmas wish (24 Dec, Door I letter), quoted above.
- Three things about me: I run the Bengali story YouTube channel
  **Kahini Kuthuri**, I build Web3 tools and websites to share with the
  community, and I love learning new technology while building mostly
  from my phone.
- My favourite working hour: **early morning**.
- The library shelf where the memory lives: **'Shelf of Early Mornings'**
  (named 26 Dec, Door III).
- A gift list built from that memory (29 Dec, Door VI) — see
  `gift-list.json`.

## Run it

You need an API key from [pc.0g.ai](https://pc.0g.ai). The key is read
from the environment and is never written to any log.

```bash
# chat with Noel (Python, no dependencies)
export ZG_API_KEY="your-pc-0g-ai-key"
python3 chat.py                 # interactive
python3 chat.py --script turns.txt

# or TypeScript
npm install openai
ZG_API_KEY="your-pc-0g-ai-key" npx tsx chat.ts

# Door VI tools demo: Noel adds gifts from memory, then reads the list back
python3 tools.py
```

Every call uses model `0gm-2.0` at `https://router-api.0g.ai/v1` with the
campaign header `X-0G-Source-Id: advent-of-0g`.

> Note: Noel is a personal agent — anyone chatting with your copy writes
> into your account's memory, so share it with that in mind.

## Files

- `chat.py` — dependency-free Python CLI; every turn appended to
  `data/log.jsonl` and replayed on the next run
- `chat.ts` — TypeScript CLI (OpenAI SDK)
- `tools.py` — Door VI function-calling tools backed by `gift-list.json`
- `memory.md` — the saved long-term memory Noel answers from
- `gift-list.json` — the persistent gift list Noel built from memory
- `proof-door7.md` — Door VII proof: the ask-again run and its usage

## Earlier door proofs

- Door I: https://gist.github.com/Habib54y/3f04d7397d80b50013f37e62632ac654
- Door II: https://gist.github.com/Habib54y/6fdba7ec8235a00a1e09a090ef49a33f
- Door III: https://gist.github.com/Habib54y/93857671f881ed90bcd622a378c0cf71
- Door IV: https://gist.github.com/Habib54y/8adb5751c41788c0924782f09aa763f7
- Door V: https://gist.github.com/Habib54y/709c8aa9975f672b5d2fc61b3b657b42
- Door VI: https://gist.github.com/Habib54y/0a80c7cc3669448399ef3cfd63a1b33f

#Adventof0G
