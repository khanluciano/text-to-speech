# Text to Speech Converter

A small web app that reads your text aloud in a language you choose and lets you play or download the audio. Built with FastAPI and gTTS (Google Text-to-Speech).

## 📝 Note

* **Generated audio files are saved on the server** in the `audios/` folder, and a background cleanup thread deletes them automatically:
  * 5 minutes after the file is first played
  * 3 minutes after it is downloaded
  * 15 minutes after creation if it is never opened
* gTTS calls Google's service, so an internet connection is required.

## ⚙️ Features

* **Text to audio**: Type or paste up to 200 words and get an MP3 back.
* **5 languages**: English, French, Spanish, German and Hausa. The app reads your text in the chosen language; it does not translate it.
* **Play or download**: Listen in the browser, or download the MP3.
* **Validation**: Empty text, text over 200 words, and invalid language choices return clear error messages.
* **Safe file serving**: Requested filenames are sanitised so users can't access files outside `audios/`.
* **Modern design**: Animated gradient background with a glass-style card layout.

## 📁 Project Structure

```
tts/
├── app.py
├── index.html
├── requirements.txt
└── audios/          (created automatically on first run)
```

## 🚀 Installation & Launch

1. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   ```
2. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the development server:
   ```bash
   uvicorn app:app --reload
   ```
4. Open `http://127.0.0.1:8000` in your browser.

FastAPI also generates interactive API docs at `http://127.0.0.1:8000/docs`.

## ☁️ Deploying (e.g. Render)

* **Build command:** `pip install -r requirements.txt`
* **Start command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`

On free hosting the disk is temporary, so audio files may be lost when the service restarts. This is fine here because files are deleted after a few minutes anyway.