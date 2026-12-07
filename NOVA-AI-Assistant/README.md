# NOVA AI Assistant

A responsive, dark-themed personal AI chat application powered by Google's Gemini API.

## Features

- Gemini-powered AI responses
- Responsive dark-purple interface
- Local chat history in browser storage
- New conversation, copy response, and clear chat
- API key stored server-side in `.env`
- Flask backend with a small, beginner-friendly codebase

## Requirements

- Python 3.10+
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

## Run locally

### Windows

1. Download and extract this repository.
2. Open Command Prompt or PowerShell in the repository folder, then enter the app folder:

   ```powershell
   cd NOVA-AI-Assistant
   ```
3. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

4. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

5. Copy `.env.example` and rename the copy to `.env`.
6. Open `.env` and paste your Gemini API key after `GEMINI_API_KEY=`.
7. Start the app:

   ```powershell
   python app.py
   ```

8. Open http://127.0.0.1:5000 in your browser.

### macOS / Linux

```bash
cd NOVA-AI-Assistant
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your key to `.env`, then run:

```bash
python app.py
```

Open http://127.0.0.1:5000.

## Add this project to GitHub

1. Create a new **Public** repository named `nova-ai-assistant`.
2. Upload the extracted project files and folders.
3. Make sure `.env` is NOT uploaded. `.gitignore` already excludes it.
4. Add a short description: `A responsive Gemini-powered personal AI assistant built with Flask.`

## Security notes

- Never commit your `.env` file or expose your API key.
- The browser stores chat history locally in its own local storage.
- The Flask development server is for local development, not public production hosting.
- API usage may be subject to Google's quotas, availability, and billing policies.

## Tech stack

Python · Flask · Google Gen AI SDK · HTML · CSS · JavaScript
