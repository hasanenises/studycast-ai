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

[**Download the Windows launcher**](https://github.com/hasanenises/studycast-ai/releases/download/windows-launcher-v1/StudyCast-AI-Windows.zip)

1. Extract the ZIP to a folder.
2. Install [Python 3.11 or 3.12](https://www.python.org/downloads/windows/) if you do not have it.
3. Double-click **BASLAT.exe**. Choose the graphical setup on the first run to install the required packages.

The launcher opens the app in your usual browser. No command prompt is required. Python and its packages are not bundled; first-time setup needs an Internet connection. Follow Windows security guidance when opening unsigned applications.

Select **Örnek notları dene** to explore the built-in biology notes, or upload a PDF.

## Study your way

- **Local mode:** Free, works offline after installation and requires no API key. Find source excerpts, create study scripts and practice with fill-in-the-blank questions.
- **Optional Gemini mode:** Generate conversational summaries, source-linked AI answers and multiple-choice questions. Enter your key from [Google AI Studio](https://aistudio.google.com/apikey) in the sidebar, or copy `.env.example` to `.env` and set the key there. Gemini requires Internet access and may incur charges under your account's [pricing and quotas](https://ai.google.dev/gemini-api/docs/pricing).

## Good to know

StudyCast accepts text-based PDFs up to 20 MB and 150 pages; scanned PDFs need OCR first. Study scripts and quizzes sample material rather than covering every page. Check the cited pages before relying on generated answers, and download anything you want to keep before closing or refreshing the workspace.

Your documents stay local in local mode. Optional Gemini sends selected text and questions to Google with your consent; optional MP3 creation sends the displayed script to the online Edge-TTS service. Keep your API key private, do not share confidential documents without permission, and run the app in a trusted environment.

## Technologies

Python, Streamlit, pypdf, Google Gemini (optional), Edge-TTS (optional).

**Technology:** Python · Streamlit · PDF
