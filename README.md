# Email Agent

> **Live demo:** [email-agent-98ow.onrender.com](https://email-agent-98ow.onrender.com) · **Repository:** [OlehDatsyk/email-agent](https://github.com/OlehDatsyk/email-agent)
>
> Hosted on Render's free plan, so the first visit after a quiet spell can take up to a minute while the service wakes up.

An autonomous email AI agent that plans, drafts, improves, summarizes, categorizes,
and replies to emails - built with **FastAPI**, the **OpenAI Responses API**, and a
zero-build vanilla HTML/CSS/JS dashboard.

> Looking for a beginner-friendly setup walkthrough instead? See **[INSTRUCTION.md](INSTRUCTION.md)**.

---

## What this is

Email Agent is a small but complete example of an **agentic** application: instead of
sending one prompt and printing one answer, it *plans* what to do, *chooses a tool*
to do it with, *executes* that tool, and *remembers* the outcome for next time - all
visible live in the dashboard's "agent manifest" panel.

```
 You: "Reply to James confirming the shipment will be 3 days late,
       and keep it apologetic but concise."
        │
        ▼
 ┌────────────┐     ┌──────────────┐     ┌─────────────────┐     ┌───────────┐
 │  1. PLAN   │ ──▶ │ 2. TOOL CALL │ ──▶ │ 3. TOOL RESULT   │ ──▶ │ 4. MEMORY │
 │ "reply to  │     │ reply_email  │     │ subject + body   │     │  session  │
 │  the email"│     │              │     │  ready to send   │     │  updated  │
 └────────────┘     └──────────────┘     └──────────────────┘     └───────────┘
```

---

## AI agent concepts, explained

This project is also meant as a readable reference for the core ideas behind
LLM-powered agents. Each concept below maps directly to a file in `app/agent/`.

### Planning
Before doing anything, the agent asks the model to break the user's instruction
into a short, concrete plan (a goal plus an ordered list of steps). This is a
structured-output call (see below) that returns an `AgentPlan` Pydantic model -
see `app/agent/planner.py::build_plan`. Planning turns a vague instruction like
*"handle this email"* into an explicit, inspectable intention before any
irreversible action (like drafting text) happens.

### Tool calling
The agent doesn't try to do everything itself. It has eight narrow, well-defined
**tools** (`app/agent/tools/*.py`), each responsible for one job: drafting,
replying, summarizing, categorizing, grammar correction, tone improvement,
translation, and action-item extraction. The planner's output is mapped to one
of these tools (`app/agent/planner.py::resolve_tool`), and the executor calls it
directly. Every tool shares the same `ToolContext -> ToolResult` contract
(`app/agent/tools/base.py`), which is what makes the registry (`app/agent/registry.py`)
pluggable - adding a ninth tool is a matter of writing one file and registering it.

### Memory
Three kinds of memory feed into every agent run (`app/agent/memory.py` +
`app/services/memory_service.py`):

| Memory type | What it holds | Backing table |
|---|---|---|
| Conversation memory | Recent turns of the current session | `conversation_messages` |
| Recent emails | The last few inbox items, as ambient context | `emails` |
| User preferences | Tone, language, signature | `user_preferences` |

All three are loaded into a single `WorkingMemory` context block before planning,
so the model always has situational awareness without you re-typing context
every time.

### Multi-step reasoning
A single user instruction can require several steps chained together - plan,
call a tool, interpret its result, and narrate a final answer. The `AgentExecutor`
(`app/agent/executor.py`) is the state machine that walks through these steps in
order, persisting each one as an `AgentStep` so the whole reasoning trace is
inspectable after the fact (see the **History** tab).

### Structured output
Rather than parsing free-form text with regex, every tool asks the OpenAI
Responses API to return data that matches an exact Pydantic v2 schema
(`DraftResult`, `SummaryResult`, `CategoryResult`, `TranslationResult`,
`ActionItemsResult` in `app/domain/schemas.py`), using
`client.responses.parse(..., text_format=SomeModel)`. This eliminates an entire
class of "the model almost gave me JSON" bugs.

### Streaming
The `/api/agent/stream` endpoint runs the same plan -> tool -> result pipeline as
`/api/agent/run`, but emits each step the moment it completes over
**Server-Sent Events**, so the Compose view's "agent manifest" fills in live
instead of waiting for the whole run to finish. See
`app/api/routes_agent.py::stream_agent` and `AgentExecutor.run_streaming`.

---

## The OpenAI Responses API

This project exclusively uses the [Responses API](https://platform.openai.com/docs/guides/responses)
via the official `openai` Python SDK, through one wrapper module,
`app/services/openai_service.py`:

- **`create_plan(...)`** -> `client.responses.parse(..., text_format=AgentPlan)` - planning.
- **`create_structured(...)`** -> `client.responses.parse(..., text_format=SomeSchema)` - every tool's core call.
- **`stream_text(...)`** -> `client.responses.stream(...)` - token-level streaming (available for narration/chat use cases).

Keeping all OpenAI calls behind this one module means the rest of the codebase
never imports `openai` directly, which makes the agent layer easy to test with
plain mocks (see `tests/test_tools.py` and `tests/test_agent.py`).

---

## Architecture

Clean Architecture, adapted for a small service: dependencies point inward,
and the domain layer knows nothing about FastAPI, SQLite, or OpenAI.

```
app/
├── main.py FastAPI app: wiring, lifespan, static files, routers
├── core/ Cross-cutting concerns
│   ├── config.py Typed Settings (pydantic-settings), loaded from .env
│   └── logging.py Centralized logging configuration
├── domain/ Framework-agnostic entities & DTOs (innermost layer)
│   ├── models.py Dataclasses: Email, ConversationMessage, AgentStep, ...
│   └── schemas.py Pydantic v2 request/response/structured-output schemas
├── infrastructure/ Persistence (SQLite, no ORM)
│   ├── database.py Connection management + idempotent schema creation
│   └── repositories.py One repository class per entity, all SQL lives here
├── services/ Application services (orchestrate repositories)
│   ├── openai_service.py The ONLY module that imports the `openai` SDK
│   ├── email_service.py Inbox CRUD + demo data seeding
│   ├── memory_service.py Conversation / recent-email / preference memory
│   └── template_service.py Prompt template CRUD + default templates
├── agent/ The agent itself
│   ├── memory.py Assembles working memory for a run
│   ├── planner.py Planning + tool resolution
│   ├── executor.py The plan -> tool -> result -> memory state machine
│   ├── registry.py Maps tool name -> ToolSpec
│   └── tools/ One file per tool (see "Tool calling" above)
├── api/ HTTP boundary (FastAPI routers, outermost layer)
│   ├── routes_inbox.py
│   ├── routes_agent.py
│   ├── routes_history.py
│   ├── routes_templates.py
│   └── routes_settings.py
├── static/ Dashboard assets (CSS, JS, SVG icons)
└── templates/index.html Dashboard shell (single page, no build step)
```

**Dependency direction:** `api` -> `agent`/`services` -> `domain`, and
`infrastructure` implements persistence for `domain` entities without any
layer above it needing to know it's SQLite. `services/openai_service.py` is the
single seam between the whole application and the outside AI provider - swap
providers by rewriting one file.

---

## Dashboard

A single-page dashboard (no frontend framework, no build step) served directly
by FastAPI at `/`:

- **Inbox** - browse seeded/sample emails, trigger agent actions (reply,
  summarize, categorize, extract action items, fix grammar) straight from an
  email.
- **Compose** - free-form instruction box; watch the agent's plan and tool
  call stream in live via the **agent manifest** panel.
- **History** - per-session conversation memory and the full agent reasoning
  trace, for inspecting exactly what the agent did and why.
- **Prompt Templates** - reusable instructions (with sane defaults seeded on
  first run) you can drop straight into Compose.
- **Settings** - tone/language/signature preferences, plus live system status
  (is an API key configured, is OpenAI reachable).
- **Dark mode** toggle (persisted in `localStorage`) and a fully responsive
  layout down to mobile widths.

---

## Quick start

```bash
git clone <this-repo-url>
cd email-agent
python -m venv .venv

# macOS/Linux
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
cp .env.example .env # then edit .env and add your OPENAI_API_KEY

uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000**.

Prefer double-clicking instead of the terminal? Use **`Start App.bat`** (Windows)
or **`Start App (Mac).command`** (macOS) - see [INSTRUCTION.md](INSTRUCTION.md)
for the fully guided version of all of the above.

### Running tests

```bash
pip install -r requirements-dev.txt
pytest
```

All tests mock the OpenAI SDK, so they run fully offline and don't require an
API key.
GitHub Actions runs them on every push to `main` and every pull request.

---

## Configuration reference

All configuration lives in `.env` (copy `.env.example` to start). See that file
for the full list with defaults; the important ones:

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key. Required for agent features. |
| `OPENAI_MODEL` | Model used for planning and every tool call. Defaults to `gpt-4.1-mini`. |
| `DATABASE_PATH` | Path to the SQLite file. Defaults to `data/email_agent.db`. |
| `DEFAULT_TONE` / `DEFAULT_LANGUAGE` | Fallback preferences used until you set your own in Settings. |
| `MAX_AGENT_STEPS` | Upper bound on how many steps the planner may propose. |

---

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3.12+ |
| Web framework | FastAPI |
| AI provider | OpenAI, via the Responses API (`openai` SDK) |
| Database | SQLite (standard library `sqlite3`, no ORM) |
| Validation | Pydantic v2 |
| Config | `pydantic-settings` + `python-dotenv` |
| Frontend | Static HTML / CSS / vanilla JS (no build step, no framework) |
| Tests | `pytest`, `pytest-asyncio`, `httpx` (via FastAPI `TestClient`) |

---

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Oleh Datsyk.

