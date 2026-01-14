# DeepSeek Coder - FastAPI Backend (local Ollama)

🔧 DeepSeek-Coder backend built with FastAPI. This project exposes a small HTTP API that accepts coding requests and uses a local Ollama instance (model: DeepSeek-Coder) to generate code suggestions or explanations.

## Project layout

backend/
├── app/
│   ├── main.py
│   ├── api.py
│   ├── schemas.py
│   ├── llm.py
│   ├── prompt.py
│   ├── config.py
│   └── security.py
├── requirements.txt
├── .env.example
└── README.md

## Requirements
- Python 3.10+
- Ollama installed and running locally (https://ollama.com)

## Setup
1. Clone the repo and `cd backend`
2. Create a virtual environment and install dependencies:

   python -m venv .venv
   .\.venv\Scripts\activate   # Windows
   pip install -r requirements.txt

3. Copy `.env.example` to `.env` and set `API_KEY` and other variables as needed.

4. Pull or run the model locally with Ollama, for example:

   ollama pull deepseek-coder:6.7b
   ollama run deepseek-coder:6.7b

5. Start the FastAPI app with uvicorn:

   uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

## Endpoint
POST /chat

Request body:
```
{
  "message": "string",
  "context": "string | null",
  "language": "string | null"
}
```
Headers: `x-api-key: <API_KEY>`

Response:
```
{ "response": "string" }
```

## Curl example

curl -X POST "http://127.0.0.1:8000/chat" \
  -H "Content-Type: application/json" \
  -H "x-api-key: $API_KEY" \
  -d '{"message":"Write a Python function to reverse a string","context":null,"language":"python"}'

## Notes
- Authentication is via `x-api-key` header.
- Only localhost origins are allowed by default.
- The service uses the local Ollama REST API (`/api/chat`). Ensure Ollama is running and the model is available.
- The system prompt is tuned for safe, conservative code generation with explicit anti-hallucination rules.

## Extending
- Streaming responses can be added by using Ollama streaming APIs.
- Embeddings and RAG support can be implemented in `llm.py`.

---
