# Instruction Guide - Email Agent for Complete Beginners

This guide assumes you have **never** used Python, Visual Studio Code, Git, FastAPI,
or the OpenAI API before. Every step is spelled out. If something doesn't match
what you see on screen, check the [Troubleshooting](#20-troubleshooting) and
[FAQ](#21-faq) sections near the end.

**Time required:** about 20-30 minutes for first-time setup.

---

## Table of contents

1. [Installing Python](#1-installing-python)
2. [Installing Visual Studio Code](#2-installing-visual-studio-code)
3. [Installing Git (optional)](#3-installing-git-optional)
4. [Installing required VS Code extensions](#4-installing-required-vs-code-extensions)
5. [Opening the project](#5-opening-the-project)
6. [Creating a virtual environment](#6-creating-a-virtual-environment)
7. [Activating the virtual environment](#7-activating-the-virtual-environment)
8. [Installing dependencies](#8-installing-dependencies)
9. [Creating the .env file](#9-creating-the-env-file)
10. [Obtaining API keys](#10-obtaining-api-keys)
11. [Configuring environment variables](#11-configuring-environment-variables)
12. [Running the application](#12-running-the-application)
13. [Opening the web interface](#13-opening-the-web-interface)
14. [Testing every feature](#14-testing-every-feature)
15. [Running automated tests](#15-running-automated-tests)
16. [Updating dependencies](#16-updating-dependencies)
17. [Project architecture](#17-project-architecture)
18. [Folder structure](#18-folder-structure)
19. [Common errors](#19-common-errors)
20. [Troubleshooting](#20-troubleshooting)
21. [FAQ](#21-faq)
22. [Security best practices](#22-security-best-practices)
23. [Next learning steps](#23-next-learning-steps)

---

## 1. Installing Python

The app is written in Python, so your computer needs a Python **interpreter**
(the program that runs Python code) installed. You need **Python 3.12 or later**.

### Windows

1. Go to **https://www.python.org/downloads/** in your browser.
2. Click the big yellow **"Download Python 3.x.x"** button.
3. Run the downloaded installer.
4. **This step is critical:** on the very first installer screen, check the box
   at the bottom that says **"Add python.exe to PATH"** (older versions say
   "Add Python to PATH"). If you skip this, nothing else in this guide will work
   from the terminal.
5. Click **"Install Now"** and wait for it to finish.
6. Open the **Start Menu**, type `cmd`, and press Enter to open Command Prompt.
7. Type the following and press Enter:

   ```
   python --version
   ```

   You should see something like `Python 3.12.4`. If you see an error instead,
   see [Troubleshooting](#20-troubleshooting).

### macOS

1. Go to **https://www.python.org/downloads/** in your browser.
2. Download the macOS installer (`.pkg` file) for Python 3.12 or later.
3. Open the downloaded file and follow the installer prompts (click Continue,
   Agree, Install).
4. Open **Terminal** (press `Cmd + Space`, type `Terminal`, press Enter).
5. Type the following and press Enter:

   ```
   python3 --version
   ```

   You should see something like `Python 3.12.4`.

> Alternative for macOS: if you already use [Homebrew](https://brew.sh), you
> can instead run `brew install python@3.12` in Terminal.

---

## 2. Installing Visual Studio Code

Visual Studio Code (VS Code) is a free code editor. It's how you'll open, read,
and edit the project's files.

1. Go to **https://code.visualstudio.com/**.
2. Click the **Download** button for your operating system (Windows or Mac).
3. Run the installer and accept the default options.
4. Launch VS Code once installation finishes - you should see a welcome screen.

---

## 3. Installing Git (optional)

Git is only needed if you want to **clone** this repository from GitHub instead
of downloading it as a ZIP file. If you already have the project folder on your
computer, you can skip this section entirely.

### Windows

1. Go to **https://git-scm.com/download/win**.
2. Download and run the installer, accepting the default options throughout.
3. Open Command Prompt and type `git --version` to confirm it installed.

### macOS

1. Open Terminal and type:

   ```
   git --version
   ```

2. If Git isn't installed, macOS will prompt you to install the "Command Line
   Developer Tools" - click **Install** and wait for it to finish.

### If you'd rather skip Git

Download the project as a ZIP from GitHub (green **"Code"** button ->
**"Download ZIP"**), then extract it to a folder like `Documents\email-agent`
(Windows) or `Documents/email-agent` (Mac).

---

## 4. Installing required VS Code extensions

1. Open VS Code.
2. Click the **Extensions** icon in the left sidebar (it looks like four small
   squares, one detached).
3. Search for and install:

   | Extension | Publisher | Why |
   |---|---|---|
   | Python | Microsoft | Syntax highlighting, running/debugging Python, virtual environment detection |
   | Pylance | Microsoft | Fast, accurate autocomplete and type checking (usually installs automatically with Python) |

4. That's it - no other extensions are required to run this project.

---

## 5. Opening the project

1. In VS Code, go to **File -> Open Folder...**
2. Navigate to the `email-agent` folder (wherever you cloned or extracted it).
3. Click **Select Folder** (Windows) or **Open** (Mac).
4. VS Code will reload with the project's file tree visible in the left sidebar.
5. Open a terminal **inside VS Code**: go to **Terminal -> New Terminal** in the
   top menu. A terminal panel will appear at the bottom, already pointed at
   your project folder. You'll use this terminal for every command below.

---

## 6. Creating a virtual environment

A **virtual environment** is an isolated folder that holds this project's own
copy of Python packages, so they don't clash with anything else on your
computer. You create it once.

In the VS Code terminal, type:

**Windows:**
```
python -m venv .venv
```

**macOS:**
```
python3 -m venv .venv
```

This creates a new hidden folder named `.venv` inside your project. Nothing
will print on success - that's expected.

> You can also just double-click **`Start App.bat`** (Windows) or
> **`Start App (Mac).command`** (macOS) - it creates and activates the virtual
> environment for you automatically. See [section 12](#12-running-the-application).

---

## 7. Activating the virtual environment

"Activating" tells your terminal to use the project's isolated Python instead
of the system-wide one.

**Windows (Command Prompt):**
```
.venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```
.venv\Scripts\Activate.ps1
```
> If PowerShell blocks this with a script-execution error, see
> [Troubleshooting](#20-troubleshooting).

**macOS (Terminal):**
```
source .venv/bin/activate
```

When it worked, you'll see `(.venv)` appear at the start of your terminal
prompt line, like:

```
(.venv) C:\Users\you\email-agent>
```

You need to do this activation step **every time** you open a new terminal to
work on this project (VS Code sometimes does it automatically if you selected
the right Python interpreter - see the FAQ).

---

## 8. Installing dependencies

With the virtual environment activated, install everything the project needs:

```
pip install -r requirements.txt
```

You'll see a scroll of text as `fastapi`, `uvicorn`, `openai`, `pydantic`, and a
few other packages download and install. This takes 30-90 seconds depending on
your internet connection. When it's done, you'll be back at a normal prompt
with no errors.

If you also want to run the automated test suite (section 15), install the
development extras too:

```
pip install -r requirements-dev.txt
```

---

## 9. Creating the .env file

The project reads configuration (like your API key) from a file named `.env`
in the project root. This file is **never** committed to Git (it's listed in
`.gitignore`) because it contains secrets.

1. In the project root, find the file named **`.env.example`**.
2. Make a copy of it named exactly **`.env`** (no `.example`):

   **Windows:**
   ```
   copy .env.example .env
   ```

   **macOS:**
   ```
   cp .env.example .env
   ```

3. Open the new `.env` file in VS Code (click it in the file tree).

You'll edit this file in [section 11](#11-configuring-environment-variables).

---

## 10. Obtaining API keys

This project uses OpenAI's models. You need an OpenAI API key.

1. Go to **https://platform.openai.com/** and sign up or log in.
2. You may need to add billing details under **Settings -> Billing** - the
   OpenAI API is pay-as-you-go and is separate from a ChatGPT subscription.
3. Go to **https://platform.openai.com/api-keys**.
4. Click **"Create new secret key"**.
5. Give it a name (e.g. "email-agent-local") and click **Create**.
6. **Copy the key immediately** - it starts with `sk-` and OpenAI will only
   show it to you once. Store it somewhere safe (like a password manager)
   until you paste it into `.env` in the next step.

> **Cost note:** the default model (`gpt-4.1-mini`) is inexpensive, but every
> agent run does make real API calls that cost real (small) amounts of money.
> Keep an eye on usage at platform.openai.com/usage while you experiment.

---

## 11. Configuring environment variables

Open `.env` in VS Code and fill in your key:

```dotenv
OPENAI_API_KEY=sk-your-actual-key-goes-here
OPENAI_MODEL=gpt-4.1-mini
```

Replace `sk-your-actual-key-goes-here` with the key you copied in the previous
step. Save the file (`Ctrl+S` / `Cmd+S`).

The rest of the file has sensible defaults - you don't need to change anything
else to get started. Here's what each setting does, in case you want to tweak
it later:

| Variable | Default | What it does |
|---|---|---|
| `OPENAI_API_KEY` | *(none - required)* | Your OpenAI API key |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Model used for planning and every tool |
| `APP_ENV` | `development` | Free-form label shown in Settings |
| `APP_HOST` | `127.0.0.1` | Network address the server binds to |
| `APP_PORT` | `8000` | Port the server listens on |
| `LOG_LEVEL` | `INFO` | How much detail is printed to the terminal |
| `DATABASE_PATH` | `data/email_agent.db` | Where the SQLite database file lives |
| `DEFAULT_TONE` | `professional` | Fallback tone until you set one in Settings |
| `DEFAULT_LANGUAGE` | `English` | Fallback language until you set one in Settings |
| `MAX_AGENT_STEPS` | `6` | Upper limit on planned steps per agent run |

---

## 12. Running the application

You have two options.

### Option A - double-click to run (easiest)

- **Windows:** double-click **`Start App.bat`** in the project folder.
- **macOS:** double-click **`Start App (Mac).command`** in the project folder
  (Finder may ask you to confirm you trust it the first time - click **Open**).

These scripts automatically create the virtual environment, install
dependencies, check your `.env` file, and launch the server - no terminal
commands needed after your API key is configured.

> **First time on macOS:** if double-clicking does nothing or shows a security
> warning, right-click the file -> **Open**, then confirm. This is normal macOS
> behavior for scripts downloaded from the internet.

### Option B - run from the VS Code terminal

With your virtual environment activated (section 7) and dependencies installed
(section 8):

```
uvicorn app.main:app --reload
```

You should see log output ending in:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Leave this terminal window open - closing it stops the server. To stop it
yourself, click into the terminal and press `Ctrl+C`.

---

## 13. Opening the web interface

Open your web browser and go to:

```
http://127.0.0.1:8000
```

You should see the **Email Agent** dashboard with a dark sidebar on the left
(Inbox, Compose, History, Templates, Settings) and a sample inbox already
populated with a few example emails.

---

## 14. Testing every feature

Work through this checklist to confirm everything works end-to-end.

| # | Feature | How to test | Expected result |
|---|---|---|---|
| 1 | **Inbox** | Click **Inbox** in the sidebar | Three sample emails are listed |
| 2 | **Read an email** | Click any email in the list | Full email body appears on the right |
| 3 | **Add sample email** | Click **"+ Add sample email"** | A new email appears at the top of the list |
| 4 | **Reply with agent** | Open an email -> click **"Reply with agent"** | Jumps to Compose with fields pre-filled |
| 5 | **Compose / Draft** | Go to Compose, type an instruction (e.g. "Draft a thank-you email to a client"), click **Run agent** | The agent manifest panel fills in live with Plan -> Tool call -> Tool result -> Done, and a drafted subject/body appears |
| 6 | **Summarize** | From an email, click **Summarize** | Agent manifest shows a summary and key points |
| 7 | **Categorize** | From an email, click **Categorize** | Agent manifest shows a category (work/finance/etc.) with a confidence score |
| 8 | **Extract action items** | From an email, click **Extract action items** | Agent manifest lists action items and any deadlines found |
| 9 | **Grammar correction** | From an email, click **Fix grammar** | Agent manifest returns a corrected version of the text |
| 10 | **Tone improvement** | In Compose, pick **tone_improvement** from "Force a tool" and describe the desired tone | Agent returns a rewritten version in that tone |
| 11 | **Translate** | In Compose, pick **translate_email**, describe a target language in your instruction | Agent returns a translated subject/body |
| 12 | **History** | Go to **History** | Shows the conversation and full agent trace for the `default` session |
| 13 | **Templates** | Go to **Templates** | Several starter templates are listed (Polite follow-up, Decline a meeting, etc.) |
| 14 | **Use a template** | Click **"Use in Compose"** on any template | Jumps to Compose with the tool and prompt pre-filled |
| 15 | **New template** | Click **"+ New template"** and fill in the prompts | New card appears in the Templates grid |
| 16 | **Settings - preferences** | Go to Settings, change tone/language/signature, click **Save preferences** | Button briefly shows "Saved ✓"; future agent runs use the new tone |
| 17 | **Settings - status** | Look at the "System status" card | Shows your configured model and whether OpenAI is reachable |
| 18 | **Dark mode** | Click the theme toggle at the bottom of the sidebar | Instantly switches between dark and light themes; persists after refresh |
| 19 | **Responsive layout** | Resize your browser window narrower (or open on a phone) | Sidebar collapses to icon-only / top bar; panels stack vertically |
| 20 | **Status pill** | Look at the small colored dot at the bottom of the sidebar | Green = agent ready; red = check your API key |

If any agent-related feature returns an error, check that your `.env` file has
a real `OPENAI_API_KEY` (not the placeholder) and that you have billing set up
on your OpenAI account.

---

## 15. Running automated tests

The project ships with a full `pytest` test suite that runs completely offline
(all OpenAI calls are mocked), so you can verify your setup without spending
any API credits.

```
pip install -r requirements-dev.txt
pytest
```

Expected output ends with something like:

```
25 passed in 2.3s
```

To see more detail on each test, run `pytest -v`. To run just one file, e.g.
`pytest tests/test_tools.py`.

---

## 16. Updating dependencies

To check what's installed and its version:

```
pip list
```

To update everything to the latest versions allowed by `requirements.txt`:

```
pip install --upgrade -r requirements.txt
```

To bump a specific package's pinned version, edit the version number directly
in `requirements.txt` (e.g. change `fastapi==0.115.6` to a newer release), then
re-run `pip install -r requirements.txt`. After updating, always re-run the
test suite (`pytest`) to catch any breaking changes.

---

## 17. Project architecture

The codebase follows **Clean Architecture**: dependencies point inward, and the
core business logic (the agent, the domain models) doesn't know or care that
it's being served over HTTP or stored in SQLite.

```
 ┌───────────────────────────────────────────────────────────┐
 │  api/            (FastAPI routes - HTTP boundary)         │
 │     │                                                     │
 │     ▼                                                     │
 │  agent/ + services/   (application logic, orchestration)  │
 │     │                                                     │
 │     ▼                                                     │
 │  domain/         (entities & schemas - no framework code) │
 │     ▲                                                     │
 │     │                                                     │
 │  infrastructure/ (SQLite persistence, implements domain)  │
 └───────────────────────────────────────────────────────────┘
```

- **`domain/`** - the innermost layer. Plain dataclasses (`models.py`) and
  Pydantic schemas (`schemas.py`). No imports from FastAPI, SQLite, or OpenAI.
- **`infrastructure/`** - SQLite connection handling and repositories (one per
  entity). This is the only place raw SQL appears.
- **`services/`** - application services that use repositories: email CRUD,
  memory recall, prompt templates, and the single OpenAI wrapper module.
- **`agent/`** - the agent itself: working memory assembly, planning, tool
  resolution, and the executor state machine that ties it all together. The
  eight tools live in `agent/tools/`.
- **`api/`** - the outermost layer. FastAPI routers that translate HTTP
  requests into calls against `agent/` and `services/`, and translate results
  back into JSON.

See the [README's Architecture section](README.md#architecture) for the full
file-by-file breakdown.

---

## 18. Folder structure

```
email-agent/
├── app/
│   ├── main.py |FastAPI application entrypoint
│   ├── core/ |Settings + logging
│   ├── domain/ |Entities (models.py) & DTOs (schemas.py)
│   ├── infrastructure/ |SQLite database + repositories
│   ├── services/ |OpenAI wrapper, email/memory/template services
│   ├── agent/ |Planner, executor, memory, tool registry
│   │   └── tools/ |The 8 individual tools
│   ├── api/ |FastAPI routers (inbox, agent, history, ...)
│   ├── static/ |css/, js/, icons/ for the dashboard
│   └── templates/index.html |The single-page dashboard shell
├── tests/ |pytest test suite (offline, mocked OpenAI calls)
├── data/ |SQLite database file lives here (git-ignored)
├── requirements.txt |Runtime dependencies
├── requirements-dev.txt |+ testing dependencies
├── .env.example |Template for your local .env
├── .gitignore
├── Start App.bat |Windows one-click launcher
├── Start App (Mac).command |macOS one-click launcher
├── README.md |Project overview & architecture
└── INSTRUCTION.md |This file
```

---

## 19. Common errors

| Error message | What it means | Fix |
|---|---|---|
| `'python' is not recognized as an internal or external command` | Python isn't on your PATH | Reinstall Python and check "Add python.exe to PATH" (section 1) |
| `python: command not found` (Mac) | Use `python3` instead of `python` on macOS | Use `python3` and `pip3` throughout |
| `No module named uvicorn` / `No module named fastapi` | Dependencies aren't installed, or your virtual environment isn't activated | Run section 7 (activate) then section 8 (install) again |
| `OPENAI_API_KEY is not configured` (in terminal logs) | `.env` is missing or still has the placeholder key | Redo sections 9-11 |
| `AuthenticationError: Incorrect API key provided` | The key in `.env` is wrong, expired, or has a typo | Generate a new key (section 10) and paste it exactly, no quotes, no extra spaces |
| `RateLimitError` or `insufficient_quota` | Your OpenAI account has no billing set up or hit its usage limit | Add a payment method at platform.openai.com/settings/billing |
| `Address already in use` / port 8000 busy | Something else is already using port 8000 | Close the other program, or change `APP_PORT` in `.env` and restart |
| Browser shows "This site can't be reached" | The server isn't running, or crashed on startup | Check the terminal for errors; make sure you see "Uvicorn running on..." |
| PowerShell: `cannot be loaded because running scripts is disabled` | Windows execution policy blocks the activation script | See [Troubleshooting](#20-troubleshooting) |

---

## 20. Troubleshooting

**"python --version" shows an older version than 3.12, or "not found"**
You may have multiple Python installations. Try `py --version` (Windows) or
`python3.12 --version` (Mac) instead. If still stuck, uninstall old Python
versions via Windows "Add or remove programs" and reinstall the latest from
python.org.

**PowerShell won't activate the virtual environment**
PowerShell's default security policy blocks running local scripts. Run this
**once**, in PowerShell, as your normal user (not Administrator):
```
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```
Then retry `.venv\Scripts\Activate.ps1`. Alternatively, just use Command
Prompt instead of PowerShell, and run `.venv\Scripts\activate.bat`.

**`pip install` fails with a permissions error**
Make sure your virtual environment is activated - you should see `(.venv)` in
your prompt. If you install without activating, pip may try to write to a
system folder you don't have permission to modify.

**The dashboard loads but every agent action fails**
Check the terminal running the server for the actual error. The most common
causes are: placeholder API key still in `.env`, no billing configured on your
OpenAI account, or a typo in the key. Re-check section 11.

**"Start App.bat" or "Start App (Mac).command" closes immediately**
Something failed before the server could start. Right-click the file -> open
it in a text editor to confirm it's intact, or instead open a terminal in the
project folder and run the equivalent manual commands from sections 6-12 to
see the actual error message.

**Changes I make to the code don't seem to appear in the browser**
Make sure you started the server with `--reload` (Option B, section 12) so it
picks up file changes automatically, or stop (`Ctrl+C`) and restart it. Also
try a hard refresh in your browser (`Ctrl+Shift+R` / `Cmd+Shift+R`) since
static CSS/JS files can be cached.

**I deleted the database and now the inbox is empty**
That's expected - delete `data/email_agent.db` and restart the server to reset
to a fresh state; sample emails and default templates will be re-seeded
automatically on the next startup.

**Still stuck?**
Copy the exact error text from your terminal and search for it, or re-read the
relevant numbered section above slowly, checking each command character by
character (typos are the single most common cause of problems here).

---

## 21. FAQ

**Do I need to know Python to use this project?**
No - to just run it, follow sections 1-13. You only need Python knowledge if
you want to modify the code.

**Why does VS Code sometimes activate the virtual environment automatically?**
If you open a new terminal and VS Code has detected your `.venv` folder as the
project's Python interpreter (bottom-right corner should show something like
"Python 3.12.4 ('.venv': venv)"), it activates it for you automatically in new
terminals. If it's showing a different interpreter, click that bottom-right
indicator and select the one inside `.venv`.

**Can I use a different AI model?**
Yes - change `OPENAI_MODEL` in `.env` to any model your OpenAI account has
access to that supports the Responses API's structured output feature.

**Can I use this without an internet connection?**
The dashboard itself will load, and you can browse the sample inbox, but every
agent feature (drafting, summarizing, etc.) requires a live connection to the
OpenAI API.

**Where is my data stored?**
Locally, in a single SQLite file at `data/email_agent.db`. Nothing is sent
anywhere except the specific text you ask the agent to process, which goes to
OpenAI's API for that one request.

**Is this connected to my real email account (Gmail, Outlook, etc.)?**
No. This is a self-contained demo inbox for learning and experimentation - it
does not send or receive real email.

**How much does running this cost?**
Every agent run makes one or two calls to the OpenAI API. With the default
`gpt-4.1-mini` model, typical usage costs a small fraction of a cent per call.
Check current pricing at platform.openai.com/pricing.

**Can multiple people use this at once?**
The app is designed for a single local user running it on their own machine.
It has no built-in authentication or multi-user support.

---

## 22. Security best practices

- **Never commit your `.env` file to Git or share it.** It contains your
  OpenAI API key, which is like a password. The provided `.gitignore` already
  excludes it, but always double-check before pushing to a public repository.
- **Rotate your API key if you ever accidentally expose it** (e.g. paste it
  into a public chat, commit it to Git). Revoke it at
  platform.openai.com/api-keys and generate a new one immediately.
- **Set a usage limit** on your OpenAI account (Settings -> Limits) so a bug or
  runaway loop can't rack up unexpected charges.
- **Don't expose this app to the public internet as-is.** It has no
  authentication layer; anyone who can reach it can spend your API credits and
  read/write your local inbox data. Keep `APP_HOST=127.0.0.1` for local-only
  use, or add your own authentication before deploying anywhere public.
- **Keep dependencies up to date** (section 16) to pick up security fixes in
  FastAPI, the OpenAI SDK, and other packages.

---

## 23. Next learning steps

Once you're comfortable running and using the app, here are natural next steps
if you want to go deeper:

1. **Read `app/agent/executor.py` end to end** - it's the clearest place to
   see planning, tool calling, memory, and multi-step reasoning working
   together in under 150 lines.
2. **Add a ninth tool.** Copy `app/agent/tools/summarize_email.py` as a
   starting point, register it in `app/agent/registry.py`, and add a keyword
   hint in `app/agent/planner.py`.
3. **Learn FastAPI properly** - the official tutorial at
   https://fastapi.tiangolo.com/tutorial/ covers everything used in this
   project and more.
4. **Learn Pydantic v2** - https://docs.pydantic.dev/latest/ explains the
   validation patterns used throughout `app/domain/schemas.py`.
5. **Read the OpenAI Responses API guide** -
   https://platform.openai.com/docs/guides/responses - to understand
   structured outputs and streaming in more depth.
6. **Try swapping SQLite for PostgreSQL** as a architecture exercise: only
   `app/infrastructure/` should need to change, which is the whole point of
   Clean Architecture.
7. **Write a new frontend view** (e.g. an analytics tab) by adding a new
   `<section class="view">` to `index.html`, styling it in `style.css`, and
   wiring it up in `app.js` - no build tools required.
