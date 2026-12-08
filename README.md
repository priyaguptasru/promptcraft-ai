# PromptCraft AI — Full-Stack AI Prompt Generator (Google Gemini Free Tier)

A modern, responsive web app built with **React (Vite + Tailwind CSS)**, **Python FastAPI**, and the **Google Gemini API (Free Tier)** that converts simple ideas, stories, or casual input into structured, professional AI prompts in **English** or **Hindi**.

---

## Prerequisites

1. **Python 3.10+** — https://www.python.org/downloads/
2. **Node.js 18+** — https://nodejs.org/
3. **VS Code** — https://code.visualstudio.com/
4. **Free Google Gemini API Key** (no credit card required) — https://aistudio.google.com/

---

## Step 1: Get Your Free Gemini API Key

1. Open https://aistudio.google.com/ and sign in with your Google account.
2. Click **Get API key** in the left sidebar -> **Create API key**.
3. Copy the generated key (starts with `AIza...`).

---

## Step 2: Open & Configure in VS Code

1. Extract this ZIP and open the `ai-prompt-generator` folder in **VS Code** (`File -> Open Folder...`).
2. Open `backend/.env` and replace `your_gemini_api_key_here` with your real `AIza...` key, then save (`Ctrl + S`).

---

## Step 3: Run Backend & Frontend (2 Terminals in VS Code)

### Terminal 1 — Start the Backend (FastAPI)

```bash
cd backend
python -m venv venv
```

Activate the virtual environment:
- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (Command Prompt):**
  ```cmd
  venv\Scripts\activate.bat
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

Install dependencies and start FastAPI:
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- Backend API: http://localhost:8000
- Health Check: http://localhost:8000/health
- Interactive API Docs: http://localhost:8000/docs

### Terminal 2 — Start the Frontend (React + Vite)

Click the `+` button in VS Code's Terminal panel to open a second terminal, then run:
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

---

## Free Gemini Models You Can Switch Between (in `backend/.env`)

- `gemini-4-hydrogen` (default — fast, high quality, free tier)
- `gemini-3.8-flash` (great all-round fallback on free tier)
- `gemini-3.5-flash-lite` (ultra-fast with higher free rate limits)
