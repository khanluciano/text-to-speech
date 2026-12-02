import os
import time
import uuid
import threading

from fastapi import FastAPI, Request, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from gtts import gTTS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "audios")
os.makedirs(AUDIO_DIR, exist_ok=True)

SUPPORTED_LANGUAGES = {
    "en": "English",
    "fr": "French",
    "es": "Spanish",
    "de": "German",
    "ha": "Hausa",
}

PLAY_TTL = 5 * 60
DOWNLOAD_TTL = 3 * 60
UNPLAYED_TTL = 15 * 60

app = FastAPI()
templates = Jinja2Templates(directory=BASE_DIR)


@app.api_route("/", methods=["GET", "HEAD"])
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "audios": None,
            "error": None,
            "languages": SUPPORTED_LANGUAGES,
        },
    )


@app.post("/")
def convert_speech(
    request: Request,
    usertext: str = Form(""),
    language: str = Form("", alias="language-selector"),
):
    audios = None
    error = None
    user_text = usertext.strip()

    if not user_text:
        error = "Please enter some text."
    elif len(user_text.split()) > 200:
        error = "Text exceeds the maximum limit of 200 words."
    elif language not in SUPPORTED_LANGUAGES:
        error = "Please select a valid language."
    else:
        filename = f"voice_{uuid.uuid4().hex}.mp3"
        file_path = os.path.join(AUDIO_DIR, filename)
        try:
            gTTS(text=user_text, lang=language, slow=False).save(file_path)
            audios = filename
        except Exception:
            error = "Something went wrong generating the audio. Try again."

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "audios": audios,
            "error": error,
            "languages": SUPPORTED_LANGUAGES,
        },
    )


@app.get("/play/{audios}/")
def play_audio(audios: str, download: str | None = None):
    safe_filename = os.path.basename(audios)
    file_path = os.path.join(AUDIO_DIR, safe_filename)

    if os.path.exists(file_path):
        schedule_delete(safe_filename, DOWNLOAD_TTL if download else PLAY_TTL)
        return FileResponse(
            file_path,
            media_type="audio/mpeg",
            filename=safe_filename if download else None,
        )

    return JSONResponse({"error": "File not found"}, status_code=404)



def schedule_delete(filename: str, ttl: int):
    marker = os.path.join(AUDIO_DIR, filename + ".del")
    deadline = time.time() + ttl
    try:
        with open(marker) as f:
            deadline = min(deadline, float(f.read()))
    except (OSError, ValueError):
        pass
    with open(marker, "w") as f:
        f.write(str(deadline))


def cleanup_loop():
    while True:
        now = time.time()
        for name in os.listdir(AUDIO_DIR):
            if not name.endswith(".mp3"):
                continue
            path = os.path.join(AUDIO_DIR, name)
            marker = path + ".del"
            try:
                if os.path.exists(marker):
                    with open(marker) as f:
                        expired = now >= float(f.read())
                else:
                    expired = now - os.path.getmtime(path) > UNPLAYED_TTL
                if expired:
                    os.remove(path)
                    if os.path.exists(marker):
                        os.remove(marker)
            except (OSError, ValueError):
                pass
        time.sleep(30)


threading.Thread(target=cleanup_loop, daemon=True).start()
