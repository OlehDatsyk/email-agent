#!/bin/bash
# ===========================================================================
#  Email Agent - macOS startup script
#  Double-click this file in Finder to set up and launch the app. Safe to
#  run multiple times: it only creates things that do not already exist.
# ===========================================================================

# Move into the folder this script lives in, no matter where it's launched from.
cd "$(dirname "$0")" || exit 1

echo ""
echo "======================================================="
echo "  Email Agent - starting up (Was made by Oleh Datsyk)"
echo "======================================================="
echo ""

# ---------------------------------------------------------------------
# 1. Check Python is installed
# ---------------------------------------------------------------------
echo "[1/6] Checking for Python..."
PYTHON_BIN=""
for candidate in python3.13 python3.12 python3; do
    if command -v "$candidate" >/dev/null 2>&1; then
        PYTHON_BIN="$candidate"
        break
    fi
done

if [ -z "$PYTHON_BIN" ]; then
    echo ""
    echo "ERROR: Python was not found on your system."
    echo "Please install Python 3.12 or later from https://www.python.org/downloads/"
    echo "or run:  brew install python@3.12"
    echo ""
    echo "See INSTRUCTION.md for a full step-by-step guide."
    echo ""
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 1
fi
echo "      Found $($PYTHON_BIN --version)"

# ---------------------------------------------------------------------
# 2. Create the virtual environment if it does not exist
# ---------------------------------------------------------------------
echo "[2/6] Checking for virtual environment..."
if [ ! -f ".venv/bin/activate" ]; then
    echo "      No virtual environment found. Creating one now..."
    "$PYTHON_BIN" -m venv .venv
    if [ $? -ne 0 ]; then
        echo ""
        echo "ERROR: Failed to create the virtual environment."
        read -n 1 -s -r -p "Press any key to close this window..."
        exit 1
    fi
    echo "      Virtual environment created at .venv"
else
    echo "      Virtual environment already exists."
fi

# ---------------------------------------------------------------------
# 3. Activate the virtual environment
# ---------------------------------------------------------------------
echo "[3/6] Activating virtual environment..."
# shellcheck disable=SC1091
source ".venv/bin/activate"
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Failed to activate the virtual environment."
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 1
fi

# ---------------------------------------------------------------------
# 4. Install dependencies if missing
# ---------------------------------------------------------------------
echo "[4/6] Checking dependencies..."
if ! python -c "import fastapi, uvicorn, openai, pydantic" >/dev/null 2>&1; then
    echo "      Installing dependencies from requirements.txt ..."
    echo "      (this can take a minute the first time)"
    python -m pip install --upgrade pip >/dev/null
    python -m pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo ""
        echo "ERROR: Failed to install dependencies. Check your internet connection."
        read -n 1 -s -r -p "Press any key to close this window..."
        exit 1
    fi
else
    echo "      Dependencies already installed."
fi

# ---------------------------------------------------------------------
# 5. Verify the .env file exists
# ---------------------------------------------------------------------
echo "[5/6] Checking configuration..."
if [ ! -f ".env" ]; then
    echo "      No .env file found. Creating one from .env.example ..."
    cp ".env.example" ".env"
    echo ""
    echo "  -----------------------------------------------------------"
    echo "  IMPORTANT: Open the new \".env\" file in VS Code and paste in"
    echo "  your OpenAI API key (OPENAI_API_KEY=...)."
    echo "  See INSTRUCTION.md, section \"Obtaining API keys\", for help."
    echo "  -----------------------------------------------------------"
    echo ""
fi

if grep -q "OPENAI_API_KEY=sk-your-api-key-here" ".env" 2>/dev/null; then
    echo ""
    echo "  -----------------------------------------------------------"
    echo "  WARNING: Your .env file still has the placeholder API key."
    echo "  The dashboard will open, but agent features (drafting,"
    echo "  replying, summarizing, etc.) will not work until you add"
    echo "  a real OpenAI API key to the .env file."
    echo "  -----------------------------------------------------------"
    echo ""
fi

# ---------------------------------------------------------------------
# 6. Launch the application
# ---------------------------------------------------------------------
echo "[6/6] Starting the Email Agent server..."
echo ""
echo "==========================================================="
echo "  The app will open at:  http://127.0.0.1:8000"
echo "  Press CTRL+C in this window to stop the server."
echo "==========================================================="
echo ""

( sleep 2 && open "http://127.0.0.1:8000" ) &

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
STATUS=$?

if [ $STATUS -ne 0 ]; then
    echo ""
    echo "==========================================================="
    echo "  The server stopped with an error. Scroll up to see the"
    echo "  details, or check INSTRUCTION.md's Troubleshooting section."
    echo "==========================================================="
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 1
fi

read -n 1 -s -r -p "Server stopped. Press any key to close this window..."
