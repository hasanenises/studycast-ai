# StudyCast AI

**Turn your course PDFs into an interactive study workspace.**

StudyCast AI helps Turkish-speaking students find relevant passages, review study notes, listen to podcast-style summaries and practice with quizzes.

## Features

- Upload a text-based PDF and find answers with page references.
- Create study scripts and download them as text.
- Turn study scripts into MP3 audio for listening.
- Practice with interactive quizzes, explanations and scoring.
- Try the built-in biology example without an account or API key.

## Quick start

Download this repository and open its folder. Install Python 3.11 or 3.12, then run these commands once on Windows:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Double-click **run.bat** to open the application in your browser. On Linux or macOS, use the same virtual environment setup with `.venv/bin/python -m pip install -r requirements.txt`, then run `.venv/bin/python -m streamlit run app/main.py`.

Open [localhost:8501](http://localhost:8501), select **Örnek notları dene** to explore the sample notes, or upload your own PDF.

## Study your way

- **Local mode:** Free, works offline after installation and requires no API key. Find source excerpts, create study scripts and practice with fill-in-the-blank questions.
- **Optional Gemini mode:** Generate conversational summaries, source-linked AI answers and multiple-choice questions. Enter your key from [Google AI Studio](https://aistudio.google.com/apikey) in the sidebar, or copy `.env.example` to `.env` and set the key there. Gemini requires Internet access and may incur charges under your account's [pricing and quotas](https://ai.google.dev/gemini-api/docs/pricing).

## Good to know

StudyCast accepts text-based PDFs up to 20 MB and 150 pages; scanned PDFs need OCR first. Study scripts and quizzes sample material rather than covering every page. Check the cited pages before relying on generated answers, and download anything you want to keep before closing or refreshing the workspace.

Your documents stay local in local mode. Optional Gemini sends selected text and questions to Google with your consent; optional MP3 creation sends the displayed script to the online Edge-TTS service. Keep your API key private, do not share confidential documents without permission, and run the app in a trusted environment.

## Technologies

Python, Streamlit, pypdf, Google Gemini (optional), Edge-TTS (optional).
