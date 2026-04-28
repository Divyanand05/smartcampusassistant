# Smart Campus AI Assistant

A multi-agent AI assistant for campus operations built with Python and Flask. Students can query their class schedules, book rooms, and get campus information through a chat interface or via the MCP protocol.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                   Frontend (HTML/JS)                │
│         Login → Chat UI → Voice Input               │
└────────────────────┬────────────────────────────────┘
                     │ HTTP (REST)
┌────────────────────▼────────────────────────────────┐
│              Flask API  (main.py)                   │
│         /api/login   /api/query                     │
└────────────────────┬────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────┐
│           Service Layer  (services.py)              │
│  Guardrails → Orchestrator → Sanitize → Log         │
└──────┬──────────────┬──────────────────┬────────────┘
       │              │                  │
┌──────▼──────┐ ┌─────▼──────┐  ┌───────▼──────┐
│  Guardrails │ │Multi-Agent │  │ Observability│
│(guardrails) │ │ (agents.py)│  │(observability│
└─────────────┘ └─────┬──────┘  └──────────────┘
                      │
          ┌───────────┼───────────┐
    ┌─────▼──┐  ┌─────▼──┐  ┌────▼──────┐
    │Schedule│  │Booking │  │Knowledge  │
    │ Agent  │  │ Agent  │  │Agent(RAG) │
    └────────┘  └────────┘  └─────┬─────┘
                                  │
                          ┌───────▼──────┐
                          │  RAG Engine  │
                          │(rag_engine)  │
                          └──────────────┘
```

### Key Components

| File | Role |
|------|------|
| `main.py` | Flask web server + MCP stdio server |
| `agents.py` | Multi-agent system with Orchestrator |
| `rag_engine.py` | RAG — TF-IDF retrieval over campus knowledge base |
| `guardrails.py` | Input/output validation and safety checks |
| `observability.py` | Structured logging, tracing, monitoring |
| `services.py` | Service layer wiring all components together |
| `mcp_handler.py` | MCP JSON-RPC protocol handler |
| `data_store.py` | Data access layer (Supabase + local fallback) |
| `models.py` | Data models (Schedule, Room, Faculty) |
| `mail_service.py` | Email notification service (Gmail SMTP) |
| `tests.py` | Unit and integration tests |

---

## Concepts Implemented

### MCP (Model Context Protocol)
`mcp_handler.py` implements a full MCP server over stdio (JSON-RPC 2.0). Tools exposed: `get_next_class`, `book_room`, `find_location`, `get_campus_events`, `resolve_query`.

### RAG (Retrieval-Augmented Generation)
`rag_engine.py` uses TF-IDF cosine similarity to retrieve relevant documents from a campus knowledge base before generating responses. The `KnowledgeAgent` uses this for FAQ-style queries.

### Agentic Framework
`agents.py` implements an agent reasoning loop: the `OrchestratorAgent` evaluates each specialized agent's `can_handle()` capability and delegates to the best fit.

### Multi-Agent System
Four specialized agents collaborate:
- `GreetingAgent` — conversational openers
- `ScheduleAgent` — class timetable queries
- `RoomBookingAgent` — room reservations
- `KnowledgeAgent` — general campus FAQs via RAG

### Guardrails
`guardrails.py` enforces:
- Input length limits (max 500 chars)
- Prompt injection detection (regex patterns)
- SQL injection blocking
- Student ID format validation
- Email format validation
- Output sanitization (HTML stripping, secret redaction)

### Observability
`observability.py` provides:
- Structured JSON logging to `campus_system.log`
- In-memory trace store with `start_trace` / `end_trace`
- `@traced` decorator for automatic function-level tracing
- All agent calls and service operations are traced

---

## Setup

### Prerequisites
- Python 3.10+
- pip

### Install Dependencies

```bash
pip install flask flask-cors supabase pytest
```

### Run the Application

```bash
python main.py
```

Open your browser at [http://localhost:5000](http://localhost:5000).

Login with:
- Student ID: `STU_001` (or STU_002 through STU_006)
- Email: any valid email
- Password: `admin`

### Run Tests

```bash
python -m pytest tests.py -v
```

---

## Environment Notes

- The app works offline with local fallback data if Supabase is unavailable.
- Email notifications require a valid Gmail App Password in `mail_service.py`.
- Logs are written to `campus_system.log` in the project root.
