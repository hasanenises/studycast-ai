# StudyCast AI

A Streamlit-based Retrieval-Augmented Generation (RAG) study assistant that turns course PDFs into grounded Q&A, auto-generated quizzes, and audio podcasts.

## Key Features
- **Grounded RAG Q&A:** Answers questions strictly from uploaded study materials and declines out-of-scope queries to reduce hallucinations.
- **Quiz Generation:** Creates practice questions from lecture notes for active recall.
- **Audio / Podcast Synthesis:** Converts study summaries into MP3 audio using Edge-TTS.
- **One-Click Local Launch:** Includes a Windows batch launcher (`run.bat`) to activate the virtual environment and start the app.

## Tech Stack
- **Frontend:** Streamlit
- **LLM & Embeddings:** Google Gemini API
- **Text-to-Speech:** Edge-TTS
- **Language:** Python

## Project Structure
```text
studycast-ai/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── rag.py
│   └── tts.py
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── run.bat
