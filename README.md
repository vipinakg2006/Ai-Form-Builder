# AI Form Builder

AI-powered full-stack app that converts natural-language prompts into Form.io-compatible forms.

## Stack

- Frontend: Vite + React + TypeScript + Tailwind CSS + `@formio/react` + `formiojs`
- Backend: FastAPI + OpenAI SDK

## Project Structure

```text
.
|-- frontend
`-- backend
```

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Run Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Set environment variables (example in `backend/.env.example`):

```bash
set OPENAI_API_KEY=your_openai_api_key
set OPENAI_MODEL=gpt-4.1-mini
```

Start API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend runs at `http://localhost:8000`.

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

## Notes

- If OpenAI generation fails (or API key is missing), backend returns a default fallback form schema.
- Form submission data is logged in the browser console from the Form Preview panel.
