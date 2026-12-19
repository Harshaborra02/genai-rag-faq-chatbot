# GenAI Chatbot RAG

A Django-based web application for document question answering and AI-assisted chat.

## Project features

- User registration and login screens
- PDF upload and text extraction
- PDF question answering using a Transformers question-answering pipeline
- Text similarity using Sentence Transformers
- An experimental in-memory PDF RAG script using Gemini embeddings, cosine-similarity retrieval, and Gemini responses

## Technologies

- Python and Django
- PyPDF2 / pypdf
- Hugging Face Transformers
- Sentence Transformers
- LangChain text splitters
- Google Gemini API
- Gradio

> Note: The current source includes an in-memory RAG implementation in `users/utility/rag_inmemory.py`. The main Django chat view currently sends prompts directly to Gemini. This repository does not currently contain an implemented Qdrant, DeepSeek, or Ollama integration.

## Setup

1. Install Python 3.10 or later.
2. Clone this repository.
3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows:
   .venv\\Scripts\\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and add your own secret values:

   ```env
   DJANGO_SECRET_KEY=replace-with-a-new-long-random-secret
   GOOGLE_API_KEY=your-google-gemini-api-key
   ```

6. Run database migrations and start the development server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

7. Open `http://127.0.0.1:8000/`.

## Run the standalone in-memory PDF RAG demo

The experimental Gradio script can be run separately:

```bash
python users/utility/rag_inmemory.py --pdf path/to/your-document.pdf
```

It uses the `GOOGLE_API_KEY` environment variable. Do not commit your `.env` file or API keys.

## Important security note

This is an academic/demo project and has not been hardened for production. Review authentication, password storage, personal-data handling, CSRF protection, file validation, and deployment settings before exposing it publicly.

## Repository contents

- `GenAIChatbotRAG/` — Django project configuration
- `users/` — user-facing views, models, forms, and utility scripts
- `admins/` — admin views
- `assets/templates/` — HTML templates
- `assets/static/` — static JavaScript assets

## Screenshots

### Login Page
![Login Page](GenAIChatbotRAG/assets/screenshots/login.png)

### User Dashboard
![Dashboard](GenAIChatbotRAG/assets/screenshots/dashboard.png)

### PDF Upload
![PDF Upload](GenAIChatbotRAG/assets/screenshots/pdf-upload.png)

### RAG Chatbot
![RAG Chatbot](GenAIChatbotRAG/assets/screenshots/chatbot.png)