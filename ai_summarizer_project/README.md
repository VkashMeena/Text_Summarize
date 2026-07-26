# Précis — AI Text Summarizer (Django)

A full-stack Django app that sends user-submitted text to the OpenAI API and
returns a summary, with word-count "compression" stats and a history of past
summaries. Built as an interview-prep project mirroring the Rediscover
AI Development Intern JD (LLM integration, API integration, prompt engineering).

## How to Run

```bash
cd ai_summarizer_project
pip install -r requirements.txt

# set your API key (never commit this)
export OPENAI_API_KEY="sk-..."          # Mac/Linux
set OPENAI_API_KEY=sk-...               # Windows cmd

python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000

## Project Structure & What Each Part Does

```
ai_summarizer_project/
├── ai_summarizer/          # Django project config
│   ├── settings.py         # apps, database, static files config
│   └── urls.py             # root URL routing → includes summarizer app
│
└── summarizer/              # the actual app
    ├── models.py            # Summary model — stores each request in the DB (ORM)
    ├── forms.py              # SummarizeForm — validates input before it hits the API
    ├── ai_service.py         # ALL OpenAI API logic lives here, separate from views
    ├── views.py               # thin controller: form → ai_service → template
    ├── urls.py                 # app-level routes
    ├── admin.py                 # lets you view saved summaries in /admin
    └── templates/summarizer/index.html   # frontend (form + result + history)
    └── static/summarizer/style.css        # editorial-themed styling
```

## Architecture Decisions (talk about these in interview)

1. **Separation of concerns**: `ai_service.py` is completely decoupled from
   Django. The view doesn't know or care that it's calling OpenAI —
   it just calls `summarize_text()` and catches `SummarizerError`. This
   means the AI provider could be swapped (Claude, open-source model) by
   editing one file only.

2. **Validation before the API call**: `forms.py` rejects text that's too
   short/long *before* spending an API call on it — saves cost and gives
   instant feedback.

3. **Error handling maps to real failure modes**: timeout, invalid API key
   (401), rate limit (429), malformed response — each gets a distinct,
   user-readable message instead of a raw stack trace.

4. **Prompt engineering is explicit**: `build_prompt()` and
   `LENGTH_INSTRUCTIONS` show deliberate prompt design (instruction +
   constraints + the text itself) rather than just forwarding raw user input.

5. **`temperature=0.3`**: kept low deliberately — summarization should be
   factual and consistent, not creative.

6. **The Summary model** persists every request, so the app can show
   compression stats (`original_word_count` vs `summary_word_count`) and a
   history list — demonstrates Django ORM beyond just the API call.

## Talking Points for the Interview

- *"Why Django and not Flask?"* → Built-in ORM, admin panel, and forms
  validation meant less boilerplate for a CRUD-style app like this.
- *"How do you handle a token limit being exceeded?"* → `MAX_INPUT_CHARS`
  truncates before the call; point to `ai_service.py`.
- *"What happens if the API is down?"* → Explain the `try/except` block in
  `summarize_text()` and the specific status-code handling.
- *"How would you scale this?"* → Move the API call to a background task
  (Celery) so the request isn't blocked waiting on OpenAI; add caching for
  repeated inputs.
