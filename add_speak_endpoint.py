"""Insert the /speak endpoint before /webhook in app.py (line-targeted)."""
import io

path = "app.py"
with io.open(path, encoding="utf-8", newline="") as f:
    content = f.read()

marker = '@app.post("/webhook")'
assert content.count(marker) == 1, content.count(marker)

block = '''# Backend text-to-speech: answers can be heard in the correct language even
# when the browser has no voice pack installed for that language.
import hashlib
import edge_tts

_TTS_VOICES = {
    "English": "en-IN-NeerjaNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "Tamil": "ta-IN-PallaviNeural",
    "Telugu": "te-IN-ShrutiNeural",
    "Kannada": "kn-IN-SapnaNeural",
}
_tts_cache = {}


@app.post("/speak")
async def speak_answer(text: str = Form(...), language: str = Form("English")):
    """Return MP3 audio of the answer spoken in the correct language."""
    voice = _TTS_VOICES.get(language, _TTS_VOICES["English"])
    key = (text, voice)
    if key in _tts_cache and os.path.exists(_tts_cache[key]):
        return FileResponse(_tts_cache[key], media_type="audio/mpeg")
    try:
        path = os.path.join(
            tempfile.gettempdir(),
            "janmitra_tts_" + hashlib.md5(repr(key).encode("utf-8")).hexdigest() + ".mp3",
        )
        await edge_tts.Communicate(text, voice).save(path)
        _tts_cache[key] = path
        return FileResponse(path, media_type="audio/mpeg")
    except Exception as e:
        print("Text-to-speech failed:", repr(e))
        return Response(status_code=503, content="Speech generation unavailable")


'''

content = content.replace(marker, block + marker, 1)
with io.open(path, "w", encoding="utf-8", newline="") as f:
    f.write(content)
print("Inserted /speak endpoint")
