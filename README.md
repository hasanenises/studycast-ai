# StudyCast AI

A local-first Turkish study workspace that converts course PDFs into page-linked
search results, study scripts, and interactive practice quizzes. Add a Gemini
API key for semantic retrieval and generative answers; explore the full offline
demo without creating an account.

## Features

| Feature | Local mode (free, offline after installation) | Gemini mode (optional) |
| --- | --- | --- |
| PDF indexing | BM25-style keyword retrieval | Semantic embeddings + keyword rank fusion |
| Questions | Relevant passages, with page references | AI answers referencing retrieved pages |
| Study scripts | Extracted excerpts across the document | Turkish conversational summaries |
| Quizzes | Cloze questions with source explanations | Validated multiple-choice questions |
| Downloads | Source report, text script | Same |

**Podcast audio** is available in either mode. Creating an MP3 sends only the
displayed script to the online Edge-TTS service; no audio is retained on disk.
Gemini mode sends text chunks and questions to Google only after opt-in.
There is no claim that generated text is guaranteed correct: check the cited
pages before studying from an AI answer.

## Getting started

Requires Python 3.11 or 3.12 and pip. From a terminal:

~~~bash
git clone https://github.com/hasanenises/studycast-ai.git
cd studycast-ai
python -m venv .venv
~~~

Activate the environment:

- Windows PowerShell: .venv\Scripts\Activate.ps1
- Windows Command Prompt: .venv\Scripts\activate.bat
- Linux/macOS: source .venv/bin/activate

Then install and run:

~~~bash
python -m pip install -r requirements.txt
python -m streamlit run app/main.py
~~~

Windows users can also double-click run.bat after installing dependencies.
Open the address Streamlit prints (usually http://localhost:8501). Select
**Örnek notları dene** to try sample Turkish biology notes, or upload a PDF.
The local mode requires no API key and no paid service.

### Optional Gemini configuration

Copy .env.example to .env and add your Gemini API key from
[Google AI Studio](https://aistudio.google.com/apikey), or enter it temporarily
in the application sidebar. Never commit your API key.

Check your account's model access, pricing and quotas before enabling Gemini.
The chat and embedding model identifiers can be configured in .env. If your
account does not support a default model, select an available model from
[Google's model catalog](https://ai.google.dev/gemini-api/docs/models).
By default, the app uses gemini-flash-latest for generation and
gemini-embedding-001 for vector search.

## Architecture

~~~text
PDF -> page-aware chunks -> local BM25 index [optionally Gemini embeddings]
                         -> page-linked question retrieval
                         -> document-wide sampled study script
                         -> validated quiz and scoring
Study script -> optional Edge TTS -> in-memory MP3 download
~~~

- app/main.py: Streamlit UI, per-session state, consent and downloads.
- app/rag.py: PDF parsing, retrieval, model prompts and quiz validation.
- app/tts.py: optional online TTS with in-memory audio handling.
- tests/: deterministic core tests and a Streamlit application smoke test.

## Validation

~~~bash
python -m unittest discover -s tests -v
~~~

GitHub Actions installs the declared dependencies and runs the tests on
supported Python versions after every push or pull request. The test suite uses
mock Gemini/TTS responses and performs no paid API calls.

## Scope and limitations

- Text PDFs only; image-only scans need OCR before upload.
- Upload limit: 20 MB, 150 pages and 500 text chunks per document.
- Local retrieval is keyword-based, not a reasoning model. Local answers
  clearly show excerpts, and local quizzes are generated from document words.
- Summary and quiz requests sample up to 16 passages throughout a document;
  they do not guarantee exhaustive coverage.
- Page references and schema checks reduce errors but cannot prove fictional
  model claims correct. Gemini model availability, internet connectivity and
  external audio service availability can change.
- Sessions live in memory. Refresh/new sessions may lose work.
- Never upload confidential course materials to an external provider unless
  you have permission. The app does not provide authentication; deploy only
  in a trusted environment.
