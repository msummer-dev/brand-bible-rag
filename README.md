# Brand Bible RAG

A RAG agent that answers questions about competitor brands from a market research doc, with citations, so small business owners can research competitors fast. If the answer isn't in the doc, it says "I don't know" instead of guessing.

**Live demo:** https://brand-bible-rag.vercel.app
(The first question may take ~30s while the free server wakes up.)

## How it works
1. **Ingest:** load the research doc (Markdown)
2. **Chunk:** split it by section headings
3. **Embed:** store the chunks in ChromaDB
4. **Retrieve:** find the top 5 most relevant chunks for each question
5. **Answer:** Claude answers using only those chunks, cites them like [1], or says "I don't know"

## Evals
I wrote 18 test questions: 14 with answers in the doc, and 4 that aren't (the agent should say "I don't know").

| Change | Score |
|---|---|
| Baseline: 500-character chunks, top 3, string-match grading | 10/18 |
| Retrieve top 5 chunks instead of 3 | 12/18 |
| Claude as the judge instead of string matching | 14/18 |
| Chunk by section heading instead of character count | 17/18 |
| Fixed a wrong expected answer in my eval set | 18/18 |
| Switched from Opus to Haiku to cut cost | 17/18 |

**What I learned:** fixed-size chunks were cutting tables in half, so the right facts never got retrieved. Chunking by section fixed most misses. String matching was too strict, since correct answers worded differently failed, so an LLM judge graded more fairly. After switching to Haiku, the only miss was an ambiguous question ("when was LuLaLu founded?" has two valid answers in the doc), so I kept the cheaper model.

## Tech stack
Python, FastAPI, ChromaDB, Claude (Haiku), Next.js + TypeScript, Tailwind, Render (backend), Vercel (frontend)

## Run locally
**Backend** (needs `ANTHROPIC_API_KEY` set in your environment)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python ingest.py
uvicorn api:app --reload
```
**Frontend** (in a second terminal)
```bash
cd web
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm install
npm run dev
```
Open http://localhost:3000.