# 🔍 ResumeRadar — AI Resume Screening System

> RAG-powered candidate matching | Arabic + English | Groq · OpenRouter · Ollama

---

## Quick Start

```bash
# 1. Configure
cp .env.example .env          # add GROQ_API_KEY and/or OPENROUTER_API_KEY

# 2. Add your PDF resumes
#    Place all 30 PDFs inside:  ./raw_data/

# 3. Start everything
docker-compose up --build

# 4. Ingest resumes
curl -X POST http://localhost:8000/api/v1/ingest

# 5. Query in English or Arabic
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Who has Python and deep learning experience?", "top_k": 5}'

# 6. Switch LLM at runtime (no restart)
curl -X POST http://localhost:8000/api/v1/switch-llm \
  -H "Content-Type: application/json" \
  -d '{"provider": "groq", "model": "mixtral-8x7b-32768"}'
```

📖 **Interactive API docs:** http://localhost:8000/docs

---

## Project Structure

```
ResumeRadar/
├── app/
│   ├── main.py                  ← FastAPI entry point + lifespan
│   ├── api/
│   │   └── routes.py            ← All API endpoints (Controller)
│   ├── core/
│   │   └── config.py            ← Env-driven settings
│   ├── models/
│   │   └── schemas.py           ← Pydantic request/response models
│   └── services/
│       ├── parser.py            ← PyMuPDF parser + Arabic RTL fix
│       ├── chunker.py           ← RecursiveCharacterTextSplitter
│       ├── embedder.py          ← Embedding Factory (HF / OpenAI / Ollama)
│       ├── llm.py               ← LLM Factory (Ollama / OpenRouter / Groq)
│       ├── vector_store.py      ← ChromaDB wrapper
│       └── rag_pipeline.py      ← Full pipeline orchestrator
├── raw_data/                    ← 📁 PUT YOUR PDF RESUMES HERE
├── chroma_db/                   ← Auto-created, persisted by Docker volume
├── tests/
│   ├── evaluation.py            ← Phase 4 edge-case evaluation suite
│   └── switch_llm_demo.py       ← Live provider-switching demo
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── TECHNICAL_REPORT.md          ← Full Phase 5 documentation
```

---

## LLM Providers

| Provider | Speed | Cost | Best For |
|----------|-------|------|----------|
| **Groq** | ⚡ Ultra-fast | Free tier | Development & demos |
| **OpenRouter** | 🌐 Fast | Pay-per-token | Production, model variety |
| **Ollama** | 🦙 Moderate | Free (local) | Air-gapped / privacy |

Switch at runtime — no restart needed:
```bash
POST /api/v1/switch-llm
{"provider": "openrouter", "model": "meta-llama/llama-3-8b-instruct"}
```

---

## Arabic Support (Bonus +10%)

- `arabic-reshaper` → fixes Arabic character joining in PDFs
- `python-bidi` → applies Unicode RTL algorithm
- Multilingual embedding model → Arabic query finds English resume chunks
- `،` Arabic comma added to chunk splitter separators

```bash
# Arabic query example
curl -X POST http://localhost:8000/api/v1/query \
  -d '{"query": "من لديه خبرة في تطوير تطبيقات الويب؟"}'
```

---

## Run Evaluation (Phase 4)

```bash
# With API running:
python tests/evaluation.py
# → runs 7 test cases (English + Arabic + edge cases)
# → saves tests/eval_report.json
```
