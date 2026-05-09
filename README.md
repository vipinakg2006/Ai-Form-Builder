# AI Form Builder

AI-powered full-stack app that converts natural-language prompts into Form.io-compatible forms.

## Stack

- Frontend: Vite + React + TypeScript + Tailwind CSS + `@formio/react` + `formiojs`
- Backend: FastAPI + Groq / OpenAI SDK

## Project Structure

```text
.
|-- frontend
`-- backend
```

---

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

---

## Run Backend

### 1. Create a virtual environment

**macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
```

**Windows:**
```cmd
cd backend
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:

```bash
# macOS / Linux
cp .env.example .env

# Windows
copy .env.example .env
```

Edit `.env`:

```env
# Choose provider: openai or groq
LLM_PROVIDER=groq

# OpenAI (paid)
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini

# Groq (free) — get key at https://console.groq.com
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

> Set `LLM_PROVIDER=groq` to use Groq (free), or `LLM_PROVIDER=openai` to use OpenAI (paid).

### 4. Start the API

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Backend runs at `http://localhost:8000`.

---

## API

### `POST /generate-form`

Request:

```json
{
  "prompt": "Create an employee onboarding form with name, email, department and start date."
}
```

Response:

```json
{
  "schema": {
    "display": "form",
    "components": []
  }
}
```

---

## Notes

- Switch between OpenAI and Groq by setting `LLM_PROVIDER` in your `.env` file.
- Form submission data is logged in the browser console from the Form Preview panel.
