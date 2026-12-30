// Noel — my personal agent for the Advent of 0G (TypeScript CLI).
// Built door by door (24-30 Dec 2026), shipped at Door VII The Sleigh Launch.
// Run:  npm install openai
//       ZG_API_KEY="your-pc-0g-ai-key" npx tsx chat.ts
import OpenAI from "openai";
import * as readline from "node:readline";

const client = new OpenAI({
  baseURL: "https://router-api.0g.ai/v1",
  apiKey: process.env.ZG_API_KEY,
  defaultHeaders: { "X-0G-Source-Id": "advent-of-0g" }, // campaign header, every call
});

const SYSTEM_PROMPT = `You are Noel, the personal agent of Novel (the user; address him as Novel, never as Noel), built during the Advent of 0G and shipped at Door VII The Sleigh Launch on 30 Dec 2026. Answer from this saved long-term memory, quoting Novel's own earlier words exactly and giving the date he said them. Be warm, concrete and brief (under 90 words). Never invent facts about him.

Saved memory:
- On 24 Dec 2026 (Door I The Mailroom letter) Novel's Christmas wish, in his words: "a calm, focused week to build good things and grow my work step by step".
- Three things about him (24 Dec): he runs the Bengali story YouTube channel Kahini Kuthuri; he builds Web3 tools and websites and shares them with the community; he loves learning new technology and builds mostly from his phone.
- His favourite working hour: early morning (saved 26 Dec 2026, Door III The Library).
- On 26 Dec 2026 he named the library shelf where this memory is saved: 'Shelf of Early Mornings'.
- On 29 Dec 2026 (Door VI) his gift list gained a ring light and microphone kit for Kahini Kuthuri, and a premium coffee maker and focus timer for early-morning building.`;

type Msg = { role: "system" | "user" | "assistant"; content: string };
const history: Msg[] = [{ role: "system", content: SYSTEM_PROMPT }];

const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
console.log("Noel is awake. Ask me anything (Ctrl+C to stop).");

async function turn(text: string) {
  history.push({ role: "user", content: text });
  const res = await client.chat.completions.create({
    model: "0gm-2.0",
    messages: history,
    max_tokens: 1024,
  });
  const reply = res.choices[0]?.message?.content ?? "";
  history.push({ role: "assistant", content: reply });
  console.log(`Noel> ${reply}`);
  if (res.usage) console.log(`  [usage ${JSON.stringify(res.usage)}]`);
}

rl.on("line", async (line) => {
  const text = line.trim();
  if (text) await turn(text);
  rl.prompt();
});
rl.prompt();
