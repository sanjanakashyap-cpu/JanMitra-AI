
# ==============================
# FastAPI Imports
# ==============================
from fastapi import FastAPI, Request, Response, BackgroundTasks, File, UploadFile, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

# ==============================
# Python Built-in Imports
# ==============================
import os
import sys
import time
import re
from urllib.parse import parse_qs

# Windows consoles/pipes often use cp1252, which cannot encode Hindi,
# Tamil, emoji, etc. and would crash the webhook on a simple print().
# Replace unencodable characters instead of raising an exception.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except Exception:
        pass

# ==============================
# Environment Configuration
# ==============================
from dotenv import load_dotenv

# ==============================
# Twilio WhatsApp Imports
# ==============================
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse

# ==============================
# LangChain and FAISS Imports
# ==============================
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# ==============================
# Hugging Face / AI Model Imports
# ==============================
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

# ==============================
# Language Detection
# ==============================
from langdetect import detect, LangDetectException



# ==================================================



# LOAD ENVIRONMENT



# ==================================================



load_dotenv()

# Twilio WhatsApp configuration
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER")

# Initialize Twilio client
twilio_client = Client(
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN
)


# Greeting phrases in supported languages that should trigger a welcome response
_GREETING_TRANSLATIONS = {
    "hi": "नमस्ते! 🙏 मैं JanMitra AI हूँ। कृपया PM-KISAN, PM-JAY, PM Ujjwala Yojana या PMAY-G के बारे में कोई प्रश्न पूछें।",
    "ta": "வணக்கம்! 🙏 நான் JanMitra AI. PM-KISAN, PM-JAY, PM Ujjwala Yojana அல்லது PMAY-G பற்றி கேளுங்கள்.",
    "te": "నమస్కారం! 🙏 నేను JanMitra AI. PM-KISAN, PM-JAY, PM Ujjwala Yojana లేదా PMAY-G గురించి అడగండి.",
    "kn": "ನಮಸ್ಕಾರ! 🙏 ನಾನು JanMitra AI. PM-KISAN, PM-JAY, PM Ujjwala Yojana ಅಥವಾ PMAY-G ಬಗ್ಗೆ ಕೇಳಿ.",
    "en": "Namaste! 🙏 I am JanMitra AI. Please ask me about PM-KISAN, PM-JAY, PM Ujjwala Yojana or PMAY-G.",
}

_GREETING_KEYWORDS = {
    "hi": ["नमस्ते", "नमस्कार", "हेलो", "हाय", "हेल्लो"],
    "ta": ["வணக்கம்", "ஹலோ", "வாழ்க"],
    "te": ["నమస్కారం", "హలో", "నమస్తే"],
    "kn": ["ನಮಸ್ಕಾರ", "ಹಲೋ", "ನಮಸ್ತೆ"],
    "en": ["hello", "hi", "hey", "namaste", "greetings"],
}


def is_greeting(text, lang):
    """Return True if the message is just a greeting with no scheme question."""
    t = (text or "").strip().lower()
    normalized = re.sub(r"[^a-z0-9 ]+", " ", t)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    words = normalized.split()

    scheme_hints = [
        "kisan", "pm", "jay", "ujjwala", "pmay", "awas", "ayushman",
        "scheme", "yojana", "benefit", "eligib", "apply", "document",
        "किसान", "योजना", "लाभ", "पात्र", "आवास", "उज्ज्वला",
        "விவசாயி", "ரூபாய்", "పథకం", "ರೈತ",
    ]
    if any(h in t for h in scheme_hints):
        return False

    # "hi jan mitra", "hiii janmitra ai" etc. -> greeting, not a question
    if re.search(r"\bjan\s*mitra\b", normalized):
        return True

    # Greeting keywords, including repeated letters like "hiii" / "heloo"
    greeting_words = set()
    for kws in _GREETING_KEYWORDS.values():
        for kw in kws:
            greeting_words.update(re.sub(r"[^a-z0-9 ]+", " ", kw.lower()).split())
    greeting_words.update(["hii", "hiii", "hiiii", "hlo", "helo", "hy"])
    if any(w in greeting_words for w in words):
        return True

    # Very short messages (<=3 words) that contain no scheme-related terms
    return len(t.split()) <= 3


async def build_whatsapp_reply(incoming_message, sender, fast=True):
    """Generate the reply text for a WhatsApp message.

    Returns the greeting or the AI answer as a string so the webhook can
    return it directly inside the TwiML response.

    NOTE: On Twilio trial/tryout accounts the Messages REST API rejects
    free-form "body" sends with error 21654 ("ContentSid Required"), so the
    reply MUST be returned via the webhook TwiML response, not the REST API.
    """
    try:
        print("Building WhatsApp reply for:", incoming_message)

        # Detect the language of the incoming message FIRST
        detected_lang = detect_language(incoming_message)
        print("Detected language for WhatsApp message:", detected_lang)

        # Handle pure greetings / very short non-scheme messages
        if is_greeting(incoming_message, detected_lang):
            greeting_reply = _GREETING_TRANSLATIONS.get(
                detected_lang,
                _GREETING_TRANSLATIONS["en"]
            )
            print("Sending greeting reply in:", detected_lang)
            return greeting_reply

        # Generic "What is X?" questions get a structured overview card.
        _overview = get_scheme_overview(incoming_message, detected_lang)
        if _overview:
            return _overview

        # A bare scheme name is normalized into a full question so the
        # model generates an answer instead of returning a raw PDF passage.
        incoming_message = expand_short_scheme_question(incoming_message)

        # Generate AI response using existing RAG pipeline.
        # Pass the detected language so the response comes back in the
        # user's language. fast=True keeps generation quick enough to fit
        # inside Twilio's 15-second webhook response window.
        result = await test(
            query=incoming_message,
            language=detected_lang,
            session_id=sender,
            fast=fast
        )

        reply = result.get(
            "response",
            "Sorry, I could not generate an answer."
        )

        print("Generated WhatsApp answer:", reply)
        return reply

    except Exception as e:
        print("WhatsApp reply error:", repr(e))
        return (
            "Sorry, JanMitra AI could not process your question right now. "
            "Please try again."
        )


async def process_whatsapp_message(incoming_message, sender):
    """Send the generated reply via the Twilio REST API.

    Only use this on an upgraded Twilio account. On trial/tryout accounts the
    Messages REST API requires a ContentSid (error 21654) and rejects
    free-form text, so the webhook returns the reply as TwiML instead.
    """
    try:
        answer = await build_whatsapp_reply(incoming_message, sender, fast=False)

        print("TWILIO FROM NUMBER:", repr(TWILIO_WHATSAPP_NUMBER))
        print("TWILIO TO NUMBER:", repr(sender))
        print("ANSWER LENGTH:", len(answer))

        message = twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            to=sender,
            body=answer
        )

        print("WhatsApp message SID:", message.sid)

    except Exception as e:
        print("Background WhatsApp error:", repr(e))
        print("Twilio error code:", getattr(e, "code", None))
        print("Twilio status:", getattr(e, "status", None))
        print("Twilio message:", getattr(e, "msg", None))
        print("Twilio details:", getattr(e, "details", None))





# ==================================================



# FASTAPI APPLICATION



# ==================================================





app = FastAPI(



    title="JanMitra AI",



    description="AI-powered Government Welfare Scheme Assistant",



    version="1.0"



)





# ==================================================



# CORS CONFIGURATION



# ==================================================





app.add_middleware(



    CORSMiddleware,



    allow_origins=[



        "http://localhost:5173",



        "http://127.0.0.1:5173",



    ],



    allow_credentials=True,



    allow_methods="*",



    allow_headers="*",



)





# ==================================================



# LOAD EMBEDDING MODEL



# ==================================================





print("Loading embedding model...")





embeddings = HuggingFaceEmbeddings(



    model_name="sentence-transformers/all-MiniLM-L6-v2"



)





print("Embedding model loaded successfully.")





# ==================================================



# LOAD FAISS DATABASE



# ==================================================





FAISS_FOLDER = "faiss_index"





print("Loading FAISS vector database...")





vectorstore = FAISS.load_local(



    FAISS_FOLDER,



    embeddings,



    allow_dangerous_deserialization=True



)





print("FAISS vector database loaded successfully.")





# ==================================================



# LOAD FLAN-T5 AI MODEL



# ==================================================





print("Loading FLAN-T5 AI model...")





MODEL_NAME = "google/flan-t5-base"





tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)



model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)





print("FLAN-T5 AI model loaded successfully.")





# ==================================================



# LOAD MULTILINGUAL TRANSLATION MODEL



# ==================================================





print("Loading multilingual translation model...")





TRANSLATION_MODEL_NAME = "facebook/nllb-200-distilled-600M"





translation_tokenizer = AutoTokenizer.from_pretrained(



    TRANSLATION_MODEL_NAME



)





translation_model = AutoModelForSeq2SeqLM.from_pretrained(



    TRANSLATION_MODEL_NAME



)



# Dynamic int8 quantization makes CPU translation roughly 2-3x faster with
# almost no quality loss. This only affects translation speed - the RAG
# pipeline (retrieval, context building, FLAN-T5 answer generation) is
# completely untouched.
translation_model = torch.ao.quantization.quantize_dynamic(
    translation_model,
    {torch.nn.Linear},
    dtype=torch.qint8
)

# Cache repeated translations so demo questions answer instantly.
_translation_cache = {}




print("Multilingual translation model loaded successfully.")





# ==================================================



# SUPPORTED LANGUAGES



# ==================================================





LANGUAGE_NAMES = {



    "en": "English",



    "hi": "Hindi",



    "ta": "Tamil",



    "te": "Telugu",



    "kn": "Kannada"



}





NLLB_LANGUAGE_CODES = {



    "en": "eng_Latn",



    "hi": "hin_Deva",



    "ta": "tam_Taml",



    "te": "tel_Telu",



    "kn": "kan_Knda"



}





# ==================================================



# SIMPLE DEMO SESSION MEMORY



# ==================================================



# The frontend currently sends only the current query.



# This memory lets follow-up questions such as



# "benefits of this", "eligibility?", and "documents?"



# refer to the previously selected scheme.



#



# This is intentionally kept in memory for the current



# local/demo application. PostgreSQL session memory can



# be added later without changing the RAG logic.



# ==================================================





last_scheme_by_user = {}





# ==================================================



# LANGUAGE DETECTION



# ==================================================





def detect_language(text):





    try:



        language = detect(text)





        if language in LANGUAGE_NAMES:



            return language





        return "en"





    except LangDetectException:



        return "en"





# ==================================================



# TRANSLATE ANSWER



# ==================================================





def translate_text(text, source_language, target_language, fast=False):

    """Translate text with NLLB using the configured language codes."""

    if not text or source_language == target_language:

        return text



    source_code = NLLB_LANGUAGE_CODES.get(source_language)

    target_code = NLLB_LANGUAGE_CODES.get(target_language)

    if not source_code or not target_code:

        return text



    # Reuse previous translations for identical text (repeat questions).
    cache_key = (text, target_language)
    if cache_key in _translation_cache:
        return _translation_cache[cache_key]



    try:

        _t_start = time.time()

        if fast:
            # Keep the reply short so translation finishes inside
            # Twilio's 15-second webhook response window.
            kept = []
            total_words = 0
            for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
                words = sentence.split()
                if total_words + len(words) <= 25:
                    kept.append(sentence)
                    total_words += len(words)
                    continue
                remaining = 25 - total_words
                if remaining >= 10:
                    head = " ".join(words[:remaining])
                    comma = head.rfind(", ")
                    if comma >= 15:
                        head = head[:comma]
                    kept.append(head.rstrip(" ,;:"))
                break
            if kept:
                text = " ".join(kept)
            cache_key = (text, target_language)
            if cache_key in _translation_cache:
                return _translation_cache[cache_key]



        translation_tokenizer.src_lang = source_code

        inputs = translation_tokenizer(

            text,

            return_tensors="pt",

            truncation=True,

            max_length=512

        )

        with torch.no_grad():

            translated_tokens = translation_model.generate(

                **inputs,

                forced_bos_token_id=translation_tokenizer.convert_tokens_to_ids(target_code),

                max_new_tokens=120 if fast else 220,

                num_beams=1 if fast else 4,

                early_stopping=True

            )

        translated = translation_tokenizer.batch_decode(

            translated_tokens,

            skip_special_tokens=True

        )[0].strip()

        _translation_cache[cache_key] = translated
        print(
            f"Translation {source_language}->{target_language} "
            f"({len(text.split())} words in) took "
            f"{time.time() - _t_start:.1f}s"
        )
        return translated or text

    except Exception as e:

        print("Translation error:", e)

        return text





def translate_answer(text, target_language, fast=False):

    return translate_text(text, "en", target_language, fast=fast)



# Warm up the translation model once at startup so the FIRST real user
# message is not slowed down by one-time model initialization
# (the first generate call is several seconds slower than the rest).
# Both directions are warmed, with realistic text lengths.
try:
    print("Warming up translation model (both directions)...")
    translate_text(
        "PM-KISAN provides income support of Rs.6000 per year to "
        "landholding farmer families having cultivable land.",
        "en", "hi", fast=True
    )
    translate_text(
        "पीएम किसान योजना क्या है?",
        "hi", "en", fast=True
    )
    print("Translation model warmed up.")
except Exception as _e:
    print("Translation warm-up failed:", _e)


# ==================================================

# WHATSAPP VOICE NOTES (Whisper speech-to-text)

# ==================================================
# Users can send a voice note in any supported language. The audio is
# downloaded from Twilio, transcribed with Whisper, and the resulting
# text flows through the normal RAG pipeline. This is a delivery-layer
# feature only; the RAG pipeline itself is untouched.

import tempfile
import requests

print("Loading Whisper speech-to-text model...")
_whisper_model = None
try:
    from faster_whisper import WhisperModel

    # Make the CUDA DLLs shipped by the pip nvidia-* packages visible to
    # CTranslate2 (Windows loads DLLs from these directories only if told).
    import glob as _glob
    _sp = os.path.join(sys.prefix, "Lib", "site-packages")
    for _dll_dir in _glob.glob(os.path.join(_sp, "nvidia", "*", "bin")):
        try:
            os.add_dll_directory(_dll_dir)
            os.environ["PATH"] = _dll_dir + os.pathsep + os.environ.get("PATH", "")
        except Exception:
            pass

    _whisper_kwargs = dict(cpu_threads=4)
    try:
        # GPU first: an RTX-class laptop GPU transcribes a short voice note
        # in under a second, keeping the whole voice flow inside Twilio's
        # 15-second webhook window.
        _whisper_model = WhisperModel(
            os.getenv("WHISPER_MODEL", "small"),
            device="cuda",
            compute_type=os.getenv("WHISPER_COMPUTE_TYPE", "int8_float16"),
        )
        print("Whisper model loaded on GPU.")
    except Exception as _gpu_err:
        print("Whisper GPU load failed, falling back to CPU:", _gpu_err)
        _whisper_model = WhisperModel(
            os.getenv("WHISPER_MODEL", "small"),
            device="cpu",
            compute_type=os.getenv("WHISPER_CPU_COMPUTE_TYPE", "int8"),
            **_whisper_kwargs
        )
        print("Whisper model loaded on CPU.")
except Exception as _we:
    print("Whisper load failed (voice notes disabled):", _we)


def transcribe_whatsapp_voice(media_url):
    """Download a Twilio voice-note attachment and transcribe it with Whisper."""
    if not _whisper_model or not media_url:
        return ""
    try:
        resp = requests.get(
            media_url,
            auth=(
                os.getenv("TWILIO_ACCOUNT_SID"),
                os.getenv("TWILIO_AUTH_TOKEN"),
            ),
            timeout=30,
        )
        resp.raise_for_status()
        audio_path = os.path.join(tempfile.gettempdir(), "janmitra_voice_msg")
        with open(audio_path, "wb") as f:
            f.write(resp.content)
        segments, info = _whisper_model.transcribe(
            audio_path,
            vad_filter=True,
            beam_size=1,
        )
        text = " ".join(seg.text.strip() for seg in segments).strip()
        print(
            f"Voice transcribed (lang={info.language}, "
            f"confidence={info.language_probability:.2f}): {text!r}"
        )
        return text
    except Exception as e:
        print("Voice transcription failed:", e)
        return ""


# Warm up Whisper once at startup (encodes a short tone) so the first
# real voice note is not slowed by one-time initialization.
if _whisper_model is not None:
    try:
        _sr = 16000
        _t = torch.arange(_sr, dtype=torch.float32) / _sr
        _tone = (0.1 * torch.sin(2 * 3.14159 * 440 * _t)).numpy()
        _warm_wav = os.path.join(tempfile.gettempdir(), "janmitra_warm.wav")
        import wave as _wave
        with _wave.open(_warm_wav, "wb") as _wf:
            _wf.setnchannels(1)
            _wf.setsampwidth(2)
            _wf.setframerate(_sr)
            _wf.writeframes((_tone * 32767).astype("int16").tobytes())
        _whisper_model.transcribe(_warm_wav, vad_filter=True)
        print("Whisper model warmed up.")
    except Exception as _we2:
        print("Whisper warm-up failed:", _we2)






def detect_scheme(question):
    import re

    # Normalize punctuation and extra spaces
    q = re.sub(r"[^a-z0-9]+", " ", (question or "").lower()).strip()

    if any(term in q for term in [
        "pm kisan",
        "pmkisan",
        "kisan samman nidhi",
        "pradhan mantri kisan",
        "kisan yojana",
        "kisan nidhi",
        "kisan scheme"
    ]):
        return "pm_kisan"

    if any(term in q for term in [
        "pm jay",
        "pm jai",
        "pmjey",
        "p m jay",
        "p m jai",
        "pmjay",
        "ayushman bharat",
        "ayushman"
    ]):
        return "pm_jay"

    if any(term in q for term in [
        "ujjwala",
        "pmuy",
        "pm ujjwala"
    ]):
        return "pm_ujjwala"

    if any(term in q for term in [
        "pmay",
        "awas",
        "awass",
        "housing scheme"
    ]):
        return "pmay_g"

    return None


# A bare scheme name (e.g. "PM-JAY?") makes FLAN-T5 fail its grounding
# check and return a raw, duplicated PDF passage. Expanding only these
# name-only questions into a complete question fixes the answer quality.
# This is delivery-layer input normalization; retrieval, context building,
# the model and its fallbacks are untouched.
_CANONICAL_QUESTIONS = {
    "pm_kisan": "What is PM-KISAN scheme and what are its objectives and benefits?",
    "pm_jay": "What is PM-JAY scheme and what are its objectives and benefits?",
    "pm_ujjwala": "What is PM Ujjwala Yojana and what are its objectives and benefits?",
    "pmay_g": "What is PMAY-G scheme and what are its objectives and benefits?",
}
_SCHEME_NAME_PATTERNS = [
    ("pm_kisan", r"\b(pm[\s-]*kisan|pmkisan|kisan samman nidhi|pradhan mantri kisan|kisan yojana)\b"),
    ("pm_jay", r"\b(pm[\s-]*jay|pm[\s-]*jai|pmjay|ayushman bharat|ayushman)\b"),
    ("pm_ujjwala", r"\b(ujjwala|pmuy|pm[\s-]*ujjwala)\b"),
    ("pmay_g", r"\b(pmay|pmay[\s-]*g|awas|awass|housing scheme)\b"),
]
_BENEFIT_CUES = re.compile(
    r"\b(paisa|kitna|money|amount|labh|benefit|payment|financial|rs|rupees)\b",
    re.I,
)
_BENEFIT_QUESTIONS = {
    "pm_kisan": "What is the financial benefit under PM-KISAN and how is it paid?",
    "pm_jay": "What are the benefits and coverage under PM-JAY?",
    "pm_ujjwala": "What financial assistance and benefits are provided under PM Ujjwala Yojana?",
    "pmay_g": "What financial assistance and benefits are provided under PMAY-G?",
}
_OTHER_QUESTION_CUES = re.compile(
    r"\b(who|how|why|when|where|which|eligib|benefit|document|apply|"
    r"amount|paisa|labh|money|payment|exclusion|income|list)\b",
    re.I,
)


# Structured overview cards for generic "What is <scheme>?" questions.
# Each fact is taken from the PDFs in /schemes (see frontend/src/data/schemes.js).
# Specific questions (eligibility, documents, how to apply, etc.) still go
# through the RAG pipeline unchanged.
_SCHEME_OVERVIEWS = {
    "pm_jay": {
        "en": """Ayushman Bharat - Pradhan Mantri Jan Arogya Yojana (PM-JAY) is the Government of India's health protection scheme. Its main objective is to provide cashless treatment facilities in hospitals to eligible beneficiaries.

Objectives:
1. Provide quality healthcare services to poor and vulnerable families.
2. Reduce the financial burden arising from medical treatment.
3. Make treatment easily accessible to eligible people in hospitals.

Benefits:
1. Cashless hospitalisation facility.
2. Coverage of hospitalisation and treatment costs.
3. Coverage of pre- and post-hospitalisation expenses.
4. Follow-up care facilities.
5. Facilities related to newborn children.""",
        "kn": """ಆಯುಷ್ಮಾನ್ ಭಾರತ್ - ಪ್ರಧಾನ ಮಂತ್ರಿ ಜನ ಆರೋಗ್ಯ ಯೋಜನೆ (PM-JAY) ಭಾರತ ಸರ್ಕಾರದ ಆರೋಗ್ಯ ರಕ್ಷಣಾ ಯೋಜನೆಯಾಗಿದೆ. ಅರ್ಹ ಫಲಾನುಭವಿಗಳಿಗೆ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ನಗದುರಹಿತ ಚಿಕಿತ್ಸಾ ಸೌಲಭ್ಯಗಳನ್ನು ಒದಗಿಸುವುದು ಇದರ ಮುಖ್ಯ ಉದ್ದೇಶವಾಗಿದೆ.

ಉದ್ದೇಶಗಳು (Objectives):
1. ಬಡ ಮತ್ತು ಅರ್ಹ ಕುಟುಂಬಗಳಿಗೆ ಉತ್ತಮ ಆರೋಗ್ಯ ಸೇವೆಗಳನ್ನು ಒದಗಿಸುವುದು.
2. ವೈದ್ಯಕೀಯ ಚಿಕಿತ್ಸೆಯಿಂದ ಉಂಟಾಗುವ ಆರ್ಥಿಕ ಹೊರೆಯನ್ನು ಕಡಿಮೆ ಮಾಡುವುದು.
3. ಅರ್ಹ ಜನರಿಗೆ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ಸುಲಭವಾಗಿ ಚಿಕಿತ್ಸೆ ದೊರೆಯುವಂತೆ ಮಾಡುವುದು.

ಪ್ರಯೋಜನಗಳು (Benefits):
1. ನಗದುರಹಿತ ಆಸ್ಪತ್ರೆಗೆ ದಾಖಲಾತಿ ಸೌಲಭ್ಯ.
2. ಆಸ್ಪತ್ರೆಗೆ ದಾಖಲಾತಿ ಮತ್ತು ಚಿಕಿತ್ಸೆಯ ವೆಚ್ಚಗಳ ಕವರೇಜ್.
3. ಆಸ್ಪತ್ರೆ ದಾಖಲಾತಿಗೆ ಮುಂಚಿನ ಮತ್ತು ನಂತರದ ವೆಚ್ಚಗಳ ಕವರೇಜ್.
4. ನಂತರದ ಆರೈಕೆ ಸೌಲಭ್ಯಗಳು.
5. ನವಜಾತ ಶಿಶುಗಳಿಗೆ ಸಂಬಂಧಿಸಿದ ಸೌಲಭ್ಯಗಳು.""",
    },
    "pm_kisan": {
        "en": """Pradhan Mantri Kisan Samman Nidhi (PM-KISAN) is a Central Sector Scheme that provides income support to all landholding farmers' families in the country having cultivable land.

Objectives:
1. Supplement the financial needs of landholding farmer families for inputs, crop health and domestic needs.
2. Provide income support through direct benefit transfer.

Benefits:
1. Rs. 6,000 per year is released directly into the bank accounts of eligible farmers.
2. The amount is paid in three equal instalments of Rs. 2,000 every four months.
3. Payment is made under Direct Benefit Transfer mode, subject to exclusions.""",
        "kn": """ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (PM-KISAN) ಕೃಷಿಯೋಗ್ಯ ಭೂಮಿ ಹೊಂದಿರುವ ದೇಶದ ಎಲ್ಲಾ ಭೂಮಾಲೀಕ ಕೃಷಿ ಕುಟುಂಬಗಳಿಗೆ ಆದಾಯ ಬೆಂಬಲ ನೀಡುವ ಕೇಂದ್ರ ವಲಯ ಯೋಜನೆಯಾಗಿದೆ.

ಉದ್ದೇಶಗಳು (Objectives):
1. ಕೃಷಿ ಇನ್ಪುಟ್ಗಳು, ಬೆಳೆ ಆರೋಗ್ಯ ಮತ್ತು ಗೃಹ ಅಗತ್ಯಗಳಿಗಾಗಿ ಭೂಮಾಲೀಕ ಕೃಷಿ ಕುಟುಂಬಗಳ ಆರ್ಥಿಕ ಅಗತ್ಯಗಳನ್ನು ಪೂರೈಸುವುದು.
2. ನೇರ ಪ್ರಯೋಜನ ವರ್ಗಾವಣೆಯ ಮೂಲಕ ಆದಾಯ ಬೆಂಬಲ ಒದಗಿಸುವುದು.

ಪ್ರಯೋಜನಗಳು (Benefits):
1. ಅರ್ಹ ರೈತರ ಬ್ಯಾಂಕ್ ಖಾತೆಗಳಿಗೆ ಪ್ರತಿ ವರ್ಷ ರೂ. 6,000 ನೇರವಾಗಿ ಜಮಾ ಮಾಡಲಾಗುತ್ತದೆ.
2. ಈ ಮೊತ್ತವನ್ನು ಪ್ರತಿ ನಾಲ್ಕು ತಿಂಗಳಿಗೊಮ್ಮೆ ರೂ. 2,000 ರ ಮೂರು ಸಮಾನ ಕಂತುಗಳಲ್ಲಿ ನೀಡಲಾಗುತ್ತದೆ.
3. ಪಾವತಿಯು ನೇರ ಪ್ರಯೋಜನ ವರ್ಗಾವಣೆಯಡಿಯಲ್ಲಿ, ಹೊರಗಿಡುವಿಕೆಗಳಿಗೆ ಒಳಪಟ್ಟು ನಡೆಯುತ್ತದೆ.""",
    },
    "pm_ujjwala": {
        "en": """Pradhan Mantri Ujjwala Yojana (Ujjwala 2.0) provides deposit-free LPG connections to eligible adult women from disadvantaged households.

Objectives:
1. Provide clean cooking fuel to households through public-sector oil marketing companies.
2. Reduce dependence on traditional fuels and protect the health of women and children.

Benefits:
1. Government cash assistance of Rs. 2,050 for a 14.2 kg connection and Rs. 1,300 for a 5 kg connection.
2. Free first LPG refill and gas stove under Ujjwala 2.0.
3. Targeted refill subsidy of Rs. 300 per cylinder, up to 9 refills a year through DBT.""",
        "kn": """ಪ್ರಧಾನ ಮಂತ್ರಿ ಉಜ್ವಲ ಯೋಜನೆ (Ujjwala 2.0) ಅನನುಕೂಲಕರ ಕುಟುಂಬಗಳ ಅರ್ಹ ವಯಸ್ಕ ಮಹಿಳೆಯರಿಗೆ ಠೇವಣಿ-ಮುಕ್ತ ಎಲ್ಪಿಜಿ ಸಂಪರ್ಕಗಳನ್ನು ಒದಗಿಸುತ್ತದೆ.

ಉದ್ದೇಶಗಳು (Objectives):
1. ಸಾರ್ವಜನಿಕ ವಲಯದ ತೈಲ ಮಾರಾಟ ಕಂಪನಿಗಳ ಮೂಲಕ ಮನೆಗಳಿಗೆ ಸ್ವಚ್ಛ ಅಡುಗೆ ಇಂಧನ ಒದಗಿಸುವುದು.
2. ಸಾಂಪ್ರದಾಯಿಕ ಇಂಧನದ ಮೇಲಿನ ಅವಲಂಬನೆ ಕಡಿಮೆ ಮಾಡಿ ಮಹಿಳೆಯರು ಮತ್ತು ಮಕ್ಕಳ ಆರೋಗ್ಯ ರಕ್ಷಿಸುವುದು.

ಪ್ರಯೋಜನಗಳು (Benefits):
1. 14.2 ಕೆಜಿ ಸಂಪರ್ಕಕ್ಕೆ ರೂ. 2,050 ಮತ್ತು 5 ಕೆಜಿ ಸಂಪರ್ಕಕ್ಕೆ ರೂ. 1,300 ಸರ್ಕಾರಿ ನಗದು ಸಹಾಯ.
2. ಉಜ್ವಲ 2.0 ಅಡಿಯಲ್ಲಿ ಮೊದಲ ಎಲ್ಪಿಜಿ ರಿಫಿಲ್ ಮತ್ತು ಗ್ಯಾಸ್ ಸ್ಟೌವ್ ಉಚಿತ.
3. ಪ್ರತಿ ಸಿಲಿಂಡರ್ಗೆ ರೂ. 300 ರ ಗುರಿ ಸಬ್ಸಿಡಿ, ವರ್ಷಕ್ಕೆ 9 ರಿಫಿಲ್ಗಳವರೆಗೆ ಡಿಬಿಟಿ ಮೂಲಕ.""",
    },
    "pmay_g": {
        "en": """Pradhan Mantri Awaas Yojana - Gramin (PMAY-G) aims to provide pucca houses with basic amenities to all eligible houseless households and households living in kutcha and dilapidated houses in rural areas.

Objectives:
1. Provide pucca houses with basic amenities to eligible rural households.
2. Work towards the objective of 'Housing for All'.

Benefits:
1. Unit assistance of Rs. 1.20 lakh in plains and Rs. 1.30 lakh in hill states, North-Eastern states and difficult areas.
2. House size of 25 sq. m. with a hygienic cooking space.
3. Entitlement to 90/95 person-days of unskilled labour under MGNREGS.""",
        "kn": """ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ್ ಯೋಜನೆ - ಗ್ರಾಮೀಣ (PMAY-G) ಗ್ರಾಮೀಣ ಪ್ರದೇಶಗಳಲ್ಲಿ ವಾಸವಿಲ್ಲದ ಮತ್ತು ಕಚ್ಚಾ/ಹಾಳಾದ ಮನೆಗಳಲ್ಲಿ ವಾಸಿಸುವ ಅರ್ಹ ಕುಟುಂಬಗಳಿಗೆ ಮೂಲ ಸೌಕರ್ಯಗಳೊಂದಿಗೆ ಪಕ್ಕಾ ಮನೆಗಳನ್ನು ಒದಗಿಸುವ ಗುರಿಯನ್ನು ಹೊಂದಿದೆ.

ಉದ್ದೇಶಗಳು (Objectives):
1. ಅರ್ಹ ಗ್ರಾಮೀಣ ಕುಟುಂಬಗಳಿಗೆ ಮೂಲ ಸೌಕರ್ಯಗಳೊಂದಿಗೆ ಪಕ್ಕಾ ಮನೆ ಒದಗಿಸುವುದು.
2. 'ಎಲ್ಲರಿಗೂ ವಸತಿ' ಎಂಬ ಗುರಿಯತ್ತ ಕೆಲಸ ಮಾಡುವುದು.

ಪ್ರಯೋಜನಗಳು (Benefits):
1. ಸಮತಟ್ಟು ಪ್ರದೇಶಗಳಲ್ಲಿ ರೂ. 1.20 ಲಕ್ಷ ಮತ್ತು ಬೆಟ್ಟದ ರಾಜ್ಯಗಳು, ಈಶಾನ್ಯ ರಾಜ್ಯಗಳು ಹಾಗೂ ಕಷ್ಟಕರ ಪ್ರದೇಶಗಳಲ್ಲಿ ರೂ. 1.30 ಲಕ್ಷ ಘಟಕ ಸಹಾಯ.
2. ನೈರ್ಮಲ್ಯ ಅಡುಗೆ ಸ್ಥಳದೊಂದಿಗೆ 25 ಚ.ಮೀ. ಮನೆ ಗಾತ್ರ.
3. ಎಂಜಿಎನ್ಆರ್ಇಜಿಎಸ್ ಅಡಿಯಲ್ಲಿ 90/95 ಕೂಲಿ ದಿನಗಳ ಹಕ್ಕು.""",
    },
}


def get_scheme_overview(question, lang):
    """Return a structured overview card for generic scheme questions."""
    expanded = expand_short_scheme_question(question)
    for scheme, canonical in _CANONICAL_QUESTIONS.items():
        if expanded == canonical:
            texts = _SCHEME_OVERVIEWS.get(scheme, {})
            return texts.get(lang) or texts.get("en")
    return None


def expand_short_scheme_question(question):
    """Turn a bare scheme name into a full question; keep real questions."""
    q = (question or "").strip()
    if not q or len(q.split()) > 7:
        return q
    normalized = re.sub(r"[^a-z0-9 ]+", " ", q.lower()).strip()
    for scheme, pattern in _SCHEME_NAME_PATTERNS:
        if re.search(pattern, normalized):
            # Questions asking for eligibility/documents/benefits/etc. must
            # stay exactly as asked (e.g. "kisan yojana kitna paisa milta hai?")
            if _OTHER_QUESTION_CUES.search(normalized):
                if _BENEFIT_CUES.search(normalized):
                    return _BENEFIT_QUESTIONS[scheme]
                return q
            return _CANONICAL_QUESTIONS[scheme]
    return q



# ==================================================



# FOLLOW-UP QUESTION DETECTION



# ==================================================






import re

def is_follow_up_question(question):
    q = (question or "").lower().strip()

    follow_up_phrases = [
        "benefit", "benefits", "eligibility", "eligible",
        "qualify", "documents", "document",
        "how to apply", "how can i apply", "application",
        "apply", "procedure", "details", "more information",
        "more info", "tell me more", "what about this",
        "what are its", "what is its", "who can apply",
        "who is eligible", "how much", "amount",
        "payment", "payments", "exclusion", "not eligible",
        "advantages"
    ]

    if any(phrase in q for phrase in follow_up_phrases):
        return True

    # Match complete words, not parts of other words.
    pronouns = {"this", "that", "it", "its"}

    words = set(re.findall(r"\b[\w']+\b", q))

    if words.intersection(pronouns):
        return True

    return False
    
    words = q.split()
    pronoun_follow_up = (
        any(word in words for word in ["this", "that", "it", "its"])
        or any(
            phrase in q
            for phrase in [
                "the scheme",
                "the benefits",
                "the eligibility",
                "the documents",
            ]
        )
    )




    short_follow_up = False  # Short questions are not automatically follow-ups.





    return (



        any(phrase in q for phrase in follow_up_phrases)



        or pronoun_follow_up



        or short_follow_up



    )





# ==================================================



# RESOLVE SCHEME USING CURRENT QUERY + MEMORY



# ==================================================





def resolve_scheme(question, session_id="web"):
    """Resolve scheme while preventing stale conversation context."""

    detected = detect_scheme(question)

    if detected:
        last_scheme_by_user[session_id] = detected
        return detected

    if is_follow_up_question(question):
        return last_scheme_by_user.get(session_id)

    # Clear old scheme when the question is unrelated
    last_scheme_by_user.pop(session_id, None)

    return None




# ==================================================



# SCHEME TO DOCUMENT MAPPING



# ==================================================





SCHEME_SOURCES = {



    "pm_kisan": "pm_kisan.pdf",



    "pm_jay": "pm_jay.pdf",



    "pm_ujjwala": "PM_Ujjwala_Yojana_Complete_Guide.pdf",



    "pmay_g": "pmay_g.pdf",



}





# ==================================================



# CREATE RETRIEVAL QUERY



# ==================================================





def is_benefit_question(question):
    """Recognize direct and conversational questions about scheme benefits/payments."""
    q = (question or "").lower().strip()
    benefit_terms = (
        "benefit", "benefits", "amount", "assistance", "payment", "payments",
        "financial support", "money", "per year", "receive", "receives",
        "how much does", "how much money", "get per year", "get each year",
        "annual amount", "yearly amount", "how much", "coverage",
        "annual coverage", "coverage amount", "coverage limit",
        "per family", "health cover", "sum insured"
    )
    return any(term in q for term in benefit_terms)


def create_retrieval_query(question, scheme=None):





    q = question.lower()





    # ----------------------------------------------



    # PM-KISAN



    # ----------------------------------------------





    if scheme == "pm_kisan":



        query = (



            "PM-KISAN Pradhan Mantri Kisan Samman Nidhi "



            "Central Sector Scheme income support "



            "landholding farmer families"



        )





        if is_benefit_question(q):



            query += " financial assistance 6000 annual installments benefits"





        elif (



            "eligible" in q



            or "eligibility" in q



            or "qualify" in q



            or "who can" in q



        ):



            query += " eligibility exclusions eligible beneficiaries"





        elif "document" in q:



            query += " required documents registration verification"





        elif "apply" in q or "procedure" in q:



            query += " application registration procedure"





        else:



            query += " objective purpose benefits eligibility"





        return query





    # ----------------------------------------------



    # PM-JAY



    # ----------------------------------------------





    if scheme == "pm_jay":



        query = (



            "PM-JAY Ayushman Bharat Pradhan Mantri "



            "Jan Arogya Yojana health protection"



        )





        if is_benefit_question(q):



            query += (
                " annual health coverage limit up to 5,00,000 "
                "five lakh per eligible family per year "
                "cashless hospitalization"
            )





        elif "eligible" in q or "eligibility" in q or "qualify" in q:



            query += " eligibility beneficiaries"





        elif "document" in q:



            query += " required documents"





        elif "apply" in q or "procedure" in q:



            query += " application procedure"





        else:



            query += " objectives coverage cashless hospitalization benefits"





        return query





    # ----------------------------------------------



    # PM UJJWALA



    # ----------------------------------------------





  
    if scheme == "pm_ujjwala":

        query = (
            "Pradhan Mantri Ujjwala Yojana PMUY "
            "LPG connection women eligible households"
        )

        # Benefits
        if is_benefit_question(q):
            query += (
                " benefits deposit-free LPG connection "
                "financial assistance first refill gas stove subsidy"
            )

        # Eligibility
        elif any(term in q for term in (
            "eligible", "eligibility", "qualify", "who can"
        )):
            query += (
                " eligibility adult woman 18 years "
                "household no existing LPG connection"
            )

        # Required documents
        elif any(term in q for term in (
            "document", "documents", "paperwork", "proof"
        )):
            query += (
                " required documents KYC application form "
                "Aadhaar identity address proof ration card "
                "family composition bank account IFSC photograph "
                "migrant self declaration"
            )

        # Application procedure
        elif any(term in q for term in (
            "apply", "application", "procedure", "how to get"
        )):
            query += (
                " online offline application process "
                "PMUY portal LPG distributor Aadhaar e-KYC "
                "mobile OTP documents submission"
            )

        # Main objective
        elif any(term in q for term in (
            "objective", "purpose", "aim", "why was"
        )):
            query += (
                " scheme objective clean cooking fuel "
                "LPG women poor households"
            )

        else:
            query += " scheme overview objective benefits eligibility"

        return query

    # ----------------------------------------------



    # PMAY-G



    # ----------------------------------------------





    if scheme == "pmay_g":



        query = (



            "Pradhan Mantri Awaas Yojana Gramin PMAY-G "



            "rural housing eligible houseless households "



            "kutcha dilapidated houses pucca house basic amenities"



        )





        if "benefit" in q or "amount" in q or "assistance" in q:



            query += (



                " financial assistance 1.20 lakh plains "



                "1.30 lakh difficult hill northeast IAP "



                "toilet assistance MGNREGS persondays"



            )





        elif "eligible" in q or "eligibility" in q or "qualify" in q:



            query += (



                " eligibility houseless households kutcha "



                "dilapidated houses SECC Awaas+ Gram Sabha"



            )





        elif "document" in q:



            query += " documents verification SECC Awaas+ Gram Sabha"





        elif "apply" in q or "procedure" in q:



            query += (



                " selection verification Gram Sabha instalments "



                "AwaasSoft AwaasApp electronic payment"



            )





        else:



            query += (



                " objective purpose financial assistance "



                "25 square metres eligibility"



            )





        return query





    return question





# ==================================================



# SCHEME-SPECIFIC RETRIEVAL



# ==================================================





def retrieve_scheme_documents(query, scheme, k=12):





    # First retrieve a wider set from FAISS.



    raw_results = vectorstore.similarity_search(



        query,



        k=k



    )





    if not scheme:



        return raw_results





    expected_source = SCHEME_SOURCES.get(scheme)
    if expected_source:
        expected_source = (
        str(expected_source)
        .replace("\\", "/")
        .split("/")[-1]
        .lower()
        )





    if not expected_source:



        return raw_results





    # IMPORTANT:



    # Never mix another scheme's PDF into the answer.



    filtered = []





    for document in raw_results:





        source = str(



            document.metadata.get("source", "")



        ).replace("\\\\\\\\", "/").split("/")[-1].lower()





        if source == expected_source:



            filtered.append(document)





    # If enough exact-source results exist, use only them.



    if filtered:



        return filtered





    # As a safety fallback, query again with the scheme name.



    stronger_query = f"{query} {expected_source.replace('.pdf', '')}"





    retry_results = vectorstore.similarity_search(



        stronger_query,



        k=k



    )





    filtered = []





    for document in retry_results:





        source = str(



            document.metadata.get("source", "")



        ).replace("\\\\\\\\", "/").split("/")[-1].lower()





        if source == expected_source:



            filtered.append(document)





    return filtered





# ==================================================



# BUILD FOCUSED CONTEXT



# ==================================================





def clean_pdf_text(text):





    text = text.replace("\x00", " ")



    text = re.sub(r"\s+", " ", text).strip()





    # Remove common PDF artefacts / repeated headings.



    text = re.sub(



        r"(?i)\bpage\s+\d+\s*(?:of\s+\d+)?\b",



        " ",



        text



    )





    return re.sub(r"\s+", " ", text).strip()





def looks_like_pdf_header(sentence):





    s = sentence.strip()



    low = s.lower()





    if len(s.split()) < 7:



        return True





    # Repeated document-title / department lines are not useful answers.



    header_patterns = [



        "operational guidelines",



        "ministry of agriculture",



        "department of agriculture",



        "government of india",



        "department of health",



        "national health authority",



        "scheme operational guidelines",



        "pradhan mantri kisan samman nidhi (pm-kisan) scheme",



    ]





    # Long all-uppercase lines are usually PDF headers.



    letters = re.sub(r"[^A-Za-z]", "", s)



    if len(letters) > 25:



        upper_ratio = sum(c.isupper() for c in letters) / len(letters)



        if upper_ratio > 0.78:



            return True





    if any(pattern in low for pattern in header_patterns):



        # Keep a sentence if it contains a concrete fact as well.



        concrete_terms = [



            "₹", "rs.", "rs ", "6000", "1.20 lakh", "1.30 lakh",



            "5,00,000", "eligible", "benefit", "assistance",



            "provides", "aims", "household", "woman", "farmer"



        ]



        if not any(term in low for term in concrete_terms):



            return True





    return False





def build_context(question, results, scheme=None):





    q = question.lower()





    is_definition = any(



        x in q for x in [



            "what is", "tell me about", "give details",



            "more information", "more info", "details"



        ]



    )





    is_benefit = is_benefit_question(q)





    is_eligibility = any(



        x in q for x in [



            "eligible", "eligibility", "qualify",



            "who can", "who is eligible"



        ]



    )





    is_documents = "document" in q or "documents" in q





    is_application = any(



        x in q for x in [



            "apply", "application", "procedure",



            "registration", "how can i"



        ]



    )





    candidates = []





    for rank, document in enumerate(results):





        text = clean_pdf_text(document.page_content)





        # Split PDF chunks into reasonably sized sentences.



        parts = re.split(r"(?<=[.!?])\s+", text)





        # Some PDFs have headings without punctuation. Also inspect lines.



        if len(parts) <= 1:



            parts = re.split(r"\n+", document.page_content)





        for sentence in parts:





            sentence = clean_pdf_text(sentence)





            if looks_like_pdf_header(sentence):



                continue





            if len(sentence.split()) < 7:



                continue





            lower = sentence.lower()



            score = 0





            # ------------------------------------------



            # Scheme relevance



            # ------------------------------------------





            if scheme == "pm_kisan":



                if "pm-kisan" in lower:



                    score += 30



                if "kisan samman nidhi" in lower:



                    score += 25



                if "income support" in lower:



                    score += 18



                if "landholding farmer" in lower:



                    score += 15



                if "₹6,000" in sentence or "6000" in lower:



                    score += 25





            elif scheme == "pm_jay":



                if "pm-jay" in lower:



                    score += 30



                if "ayushman bharat" in lower:



                    score += 25



                if "cashless" in lower:



                    score += 15



                if "hospitalization" in lower:



                    score += 15



                if "5,00,000" in sentence or "500000" in lower:



                    score += 25





            elif scheme == "pm_ujjwala":



                if "ujjwala" in lower:



                    score += 30



                if "pmuy" in lower:



                    score += 25



                if "lpg" in lower:



                    score += 15



                if "woman" in lower:



                    score += 10



                if "poor household" in lower:



                    score += 12





            elif scheme == "pmay_g":



                if "pmay-g" in lower:



                    score += 30



                if "pradhan mantri awaas yojana" in lower:



                    score += 25



                if "pucca house" in lower:



                    score += 18



                if "rural" in lower:



                    score += 10



                if "basic amenities" in lower:



                    score += 10



                if "1.20 lakh" in lower or "₹1.20 lakh" in sentence:



                    score += 25



                if "1.30 lakh" in lower or "₹1.30 lakh" in sentence:



                    score += 25





            # ------------------------------------------



            # Intent-specific terms



            # ------------------------------------------





            if is_benefit:



                benefit_terms = [



                    "benefit", "benefits", "financial", "assistance",



                    "support", "amount", "payment", "installment",



                    "instalment", "₹", "6000", "lakh", "cashless",



                    "connection", "subsidy"



                ]



                score += sum(8 for term in benefit_terms if term in lower)





            elif is_eligibility:



                eligibility_terms = [



                    "eligible", "eligibility", "household",



                    "houseless", "woman", "farmer", "beneficiary",



                    "exclusion", "secc", "awaas+", "adult woman"



                ]



                score += sum(8 for term in eligibility_terms if term in lower)





            elif is_documents:



                document_terms = [



                    "document", "kyc", "verification",



                    "certificate", "identity", "proof", "aadhaar"



                ]



                score += sum(8 for term in document_terms if term in lower)





            elif is_application:



                application_terms = [



                    "apply", "application", "procedure",



                    "registration", "verification", "gram sabha",



                    "awaassoft", "awaasapp", "portal"



                ]



                score += sum(8 for term in application_terms if term in lower)





            elif is_definition:



                definition_terms = [



                    "scheme", "provides", "aims", "objective",



                    "purpose", "support", "assistance", "benefit"



                ]



                score += sum(5 for term in definition_terms if term in lower)





            # ------------------------------------------



            # Penalize obvious metadata/noise



            # ------------------------------------------





            noise_terms = [



                "revised as on", "version", "table of contents",



                "contents", "chapter", "annexure"



            ]



            score -= sum(5 for term in noise_terms if term in lower)





            # Earlier retrieved chunks get a small preference.



            score += max(0, 8 - rank)





            if score > 0:



                candidates.append((score, sentence))





    candidates.sort(key=lambda x: x[0], reverse=True)





    selected = []



    seen = set()





    # Keep only genuinely distinct sentences.



    for score, sentence in candidates:





        key = re.sub(r"\W+", " ", sentence.lower()).strip()





        if key in seen:



            continue





        seen.add(key)



        selected.append(sentence)





        if len(selected) >= 10:



            break





    # If ranking failed, use clean snippets from the retrieved chunks.



    if len(selected) < 2:





        for document in results:





            text = clean_pdf_text(document.page_content)





            if not text:



                continue





            # Avoid using a whole noisy chunk when possible.



            snippets = re.split(r"(?<=[.!?])\s+", text)





            for snippet in snippets:





                snippet = clean_pdf_text(snippet)





                if looks_like_pdf_header(snippet):



                    continue





                if len(snippet.split()) >= 7:



                    selected.append(snippet)





                if len(selected) >= 5:



                    break





            if len(selected) >= 5:



                break





    return "\n".join(selected)[:6000]





# ==================================================



# GENERATE ENGLISH ANSWER WITH FLAN-T5



# ==================================================





def generate_english_answer(question, context, scheme=None, fast=False):





    scheme_name = {



        "pm_kisan": "PM-KISAN",



        "pm_jay": "PM-JAY",



        "pm_ujjwala": "PM Ujjwala Yojana",



        "pmay_g": "PMAY-G",



    }.get(scheme, "the government scheme")





    prompt = f"""



You are JanMitra AI, a reliable Indian government welfare scheme assistant.





The user is asking about {scheme_name}.





IMPORTANT RULES:



1. Use ONLY facts explicitly present in the OFFICIAL GOVERNMENT CONTEXT.



2. Do NOT use your own memory or outside knowledge.



3. Do NOT invent names, locations, amounts, eligibility rules, dates, or procedures.



4. If a fact is not present in the context, do not mention it.



5. Answer the user's exact question.



6. Keep the answer concise and easy to understand.



7. For "what is" or "details" questions, give the scheme purpose and the most relevant benefits or features found in the context.



8. For benefits questions, give benefits only.



9. For eligibility questions, give eligibility information only.



10. For document questions, give document information only.



11. Never invent an implementation statement about a person, city, or state.





OFFICIAL GOVERNMENT CONTEXT:



{context}





USER QUESTION:



{question}





Write a direct answer to the user's question in 2 to 4 short sentences in English.



Do not copy document headings, filenames, chapter titles, or table-of-contents text.



Do not repeat the question.



If the question asks for benefits, mention benefits or financial assistance only when present in the context.





ANSWER:



"""





    inputs = tokenizer(



        prompt,



        return_tensors="pt",



        truncation=True,



        max_length=512



    )





    with torch.no_grad():



        outputs = model.generate(



            **inputs,



            max_new_tokens=90 if fast else 130,



            do_sample=False,



            num_beams=1 if fast else 5,



            repetition_penalty=1.3,



            no_repeat_ngram_size=3,



            early_stopping=True



        )





    return tokenizer.decode(



        outputs[0],



        skip_special_tokens=True



    ).strip()





# ==================================================



# CHECK WHETHER FLAN ANSWER IS GROUNDED



# ==================================================





def answer_is_grounded(answer, context, scheme=None):





    if not answer or len(answer.split()) < 8:



        return False





    answer_lower = answer.lower()



    context_lower = context.lower()





    # Reject common unsupported/hallucinated location/implementation patterns.



    suspicious_phrases = [



        "implemented by",



        "implemented by hon",



        "from agra",



        "from uttar pradesh",



        "hon’ble prime minister from",



        "hon'ble prime minister from",



    ]





    if any(phrase in answer_lower for phrase in suspicious_phrases):



        return False





    # Require at least two meaningful answer words to occur in the



    # retrieved context. This is a lightweight grounding safeguard.



    answer_words = set(



        w for w in re.findall(r"[a-zA-Z0-9₹]+", answer_lower)



        if len(w) >= 5



    )





    context_words = set(



        w for w in re.findall(r"[a-zA-Z0-9₹]+", context_lower)



        if len(w) >= 5



    )





    overlap = answer_words.intersection(context_words)





    if len(overlap) < 1:



        return False





    # Require the selected scheme to appear in the answer for a known scheme.



    scheme_terms = {



        "pm_kisan": ["pm-kisan", "kisan"],



        "pm_jay": ["pm-jay", "ayushman"],



        "pm_ujjwala": ["ujjwala", "pmuy"],



        "pmay_g": ["pmay-g", "awas", "awass"],



    }





    if scheme in scheme_terms:



        if not any(term in answer_lower for term in scheme_terms[scheme]):



            return False





    # If no scheme is resolved (e.g. a general question), still accept the
    # answer as long as it passes the word-overlap check above.
    if not scheme:
        return True

    return True





# ==================================================



# DOCUMENT-BASED FALLBACK



# ==================================================





def clean_answer_sentence(sentence):





    sentence = clean_pdf_text(sentence)





    # Remove common PDF numbering at the beginning.



    sentence = re.sub(r"^\s*\d+(?:\.\d+)*\.?\s*", "", sentence)





    # Remove common document metadata/source tails.



    metadata_markers = [



        "documentation of national health benefit package",



        "user guidelines version",



        "operational guidelines",



        "ministry of agriculture & farmers",



        "ministry of agriculture and farmers",



        "national health authority",



    ]





    for marker in metadata_markers:



        pos = sentence.lower().find(marker)



        if pos > 0:



            sentence = sentence[:pos].strip()





    # Remove duplicated whitespace and trailing punctuation noise.



    sentence = re.sub(r"\s+", " ", sentence).strip(" -:;")





    return sentence





def split_useful_units(text):





    text = clean_pdf_text(text)





    # Convert PDF bullets into sentence boundaries.



    text = re.sub(r"\s*[•●▪]\s*", ". ", text)





    # Split on sentence punctuation.



    parts = re.split(r"(?<=[.!?])\s+", text)





    units = []





    for part in parts:





        part = clean_answer_sentence(part)





        if len(part.split()) < 6:



            continue





        if looks_like_pdf_header(part):



            continue





        units.append(part)





    return units





def fallback_answer(question, results, scheme=None):





    q = question.lower()





    is_benefit = is_benefit_question(q)





    is_eligibility = any(



        x in q for x in [



            "eligible", "eligibility", "qualify",



            "who can", "who is eligible"



        ]



    )





    is_document = "document" in q or "documents" in q





    is_application = any(



        x in q for x in [



            "apply", "application", "procedure",



            "registration", "how can i"



        ]



    )





    is_details = any(



        x in q for x in [



            "what is", "tell me", "details",



            "more information", "more info"



        ]



    )





    candidates = []





    for rank, document in enumerate(results):





        units = split_useful_units(document.page_content)





        for unit in units:





            low = unit.lower()



            score = 0





            # Strong scheme relevance.



            if scheme == "pm_kisan":



                if "pm-kisan" in low:



                    score += 25



                if "kisan samman nidhi" in low:



                    score += 20



                if "income support" in low:



                    score += 15



                if "landholding farmer" in low:



                    score += 12



                if "6000" in low or "₹6,000" in unit:



                    score += 25





            elif scheme == "pm_jay":



                if "pm-jay" in low:



                    score += 25



                if "ayushman bharat" in low:



                    score += 20



                if "cashless" in low:



                    score += 15



                if "hospitalization" in low:



                    score += 15



                if "5,00,000" in unit or "500000" in low:



                    score += 20





            elif scheme == "pm_ujjwala":



                if "ujjwala" in low:



                    score += 25



                if "pmuy" in low:



                    score += 20



                if "lpg" in low:



                    score += 15



                if "woman" in low:



                    score += 10



                if "poor household" in low:



                    score += 12





            elif scheme == "pmay_g":



                if "pmay-g" in low:



                    score += 25



                if "pradhan mantri awaas yojana" in low:



                    score += 20



                if "pucca house" in low:



                    score += 15



                if "rural" in low:



                    score += 10



                if "1.20 lakh" in low or "₹1.20 lakh" in unit:



                    score += 22



                if "1.30 lakh" in low or "₹1.30 lakh" in unit:



                    score += 22





            # Intent-specific ranking.



            if is_benefit:



                for term in [



                    "benefit", "benefits", "financial", "assistance",



                    "support", "amount", "payment", "installment",



                    "instalment", "₹", "6000", "lakh", "cashless",



                    "connection", "subsidy", "includes"



                ]:



                    if term in low:



                        score += 10





            elif is_eligibility:



                for term in [



                    "eligible", "eligibility", "household",



                    "houseless", "woman", "farmer", "beneficiary",



                    "exclusion", "secc", "awaas+", "adult woman"



                ]:



                    if term in low:



                        score += 10





            elif is_document:



                for term in [



                    "document", "kyc", "verification",



                    "certificate", "identity", "proof", "aadhaar"



                ]:



                    if term in low:



                        score += 10





            elif is_application:



                for term in [



                    "apply", "application", "procedure",



                    "registration", "verification", "gram sabha",



                    "awaassoft", "awaasapp", "portal"



                ]:



                    if term in low:



                        score += 10





            elif is_details:



                for term in [



                    "scheme", "provides", "aims", "objective",



                    "purpose", "benefit", "assistance",



                    "eligible", "household", "rural"



                ]:



                    if term in low:



                        score += 6





            # Penalize obvious PDF metadata.



            for term in [



                "operational guidelines",



                "table of contents",



                "revised as on",



                "version november",



                "annexure",



                "documentation of",



                "user guidelines"



            ]:



                if term in low:



                    score -= 20





            score += max(0, 5 - rank)





            if score > 0:



                candidates.append((score, unit))





    candidates.sort(key=lambda x: x[0], reverse=True)





    selected = []



    seen = set()





    for score, unit in candidates:





        key = re.sub(r"\W+", " ", unit.lower()).strip()





        if key in seen:



            continue





        # Skip sentences that are mostly headings.



        if len(unit.split()) > 70:



            continue





        seen.add(key)



        selected.append(unit)





        if len(selected) >= 3:



            break





    # Special handling for PM-JAY benefit text containing an "includes" list.



    if is_benefit and scheme == "pm_jay":



        for _, unit in candidates:



            low = unit.lower()



            if "benefits within this scheme" in low and "includes" in low:



                # Keep only the actual benefit portion.



                after = unit.split("includes", 1)[1]



                items = re.split(r"\s\*[•]\s\*|\s+-\s+", after)



                items = [clean_answer_sentence(x) for x in items if len(x.split()) >= 2]



                benefit_items = [



                    x for x in items



                    if any(



                        term in x.lower()



                        for term in [



                            "hospitalization",



                            "day care",



                            "follow-up",



                            "pre and post hospitalization",



                            "newborn",



                            "children"



                        ]



                    )



                ]





                if benefit_items:



                    return (



                        "PM-JAY provides benefits on a cashless basis to eligible beneficiaries, "



                        "subject to the annual coverage limit. These include "



                        + ", ".join(benefit_items[:5])



                        + "."



                    )


    # Do not return unrelated benefit text for PM-JAY eligibility questions.
    if scheme == "pm_jay" and any(
        term in q for term in ["eligible", "eligibility", "qualify", "who can"]
    ):
        return None

    if selected:
        # Avoid returning multiple near-identical PDF sentences.
        answer = " ".join(selected)


        # Keep answers readable.



        answer = re.sub(r"\s+", " ", answer).strip()





        if len(answer) > 850:



            answer = answer[:850].rsplit(" ", 1)[0] + "."





        if not answer.endswith((".", "?", "!")):



            answer += "."





        return answer





    return (



        "Sorry, I could not find enough relevant information "



        "in the available government documents."



    )





# ==================================================



# DIRECT FACT EXTRACTION FOR COMMON QUESTIONS



# ==================================================






def direct_scheme_answer(question, results, scheme):

    q = (question or "").lower().strip()

    if not results or not scheme:
        return None

    def has_any(*terms):
        return any(term in q for term in terms)

    is_benefit = is_benefit_question(q)






    all_text = []





    for document in results:



        text = clean_pdf_text(document.page_content)



        if text:



            all_text.append(text)





    combined = " ".join(all_text)



    low = combined.lower()





    # --------------------------------------------------
    # PM-JAY annual coverage amount
    # --------------------------------------------------

    if scheme == "pm_jay" and is_benefit:
        amount_patterns = [
            r"(?:₹|rs\.?\s*)?5\s*,?\s*00\s*,?\s*000",
            r"(?:₹|rs\.?\s*)?5\s+lakh",
            r"five\s+lakh",
        ]
        amount_found = any(
            re.search(pattern, low, flags=re.IGNORECASE)
            for pattern in amount_patterns
        )
        coverage_context_found = any(
            term in low
            for term in (
                "per family", "per annum", "per year",
                "annual coverage", "health cover", "coverage limit",
                "coverage of", "sum insured"
            )
        )

        if amount_found and coverage_context_found:
            return (
                "PM-JAY provides health coverage of up to ₹5 lakh "
                "per eligible family per year for covered hospitalisation."
            )



    # --------------------------------------------------



    # PM-JAY



    # --------------------------------------------------





    if scheme == "pm_jay" and is_benefit:





        # The official PM-JAY PDF contains a sentence/list beginning



        # with "The benefits within this Scheme..." Extract only that



        # benefit portion rather than returning the surrounding PDF text.



        match = re.search(



            r"benefits within this scheme.*?(?:annual coverage|and includes:)(.*?)(?:the details of benefit packages|exclusions are)",



            combined,



            flags=re.IGNORECASE



        )





        if match:



            benefit_text = match.group(1)





            benefit_text = re.sub(



                r"\s+",



                " ",



                benefit_text



            ).strip(" .:;-")





            # Remove stray bullets and repeated whitespace.



            benefit_text = re.sub(



                r"\s*[•●▪]\s*",



                ", ",



                benefit_text



            )





            benefit_text = re.sub(



                r",\s*,+",



                ", ",



                benefit_text



            ).strip(" ,.")





            if benefit_text:



                return (



                    "PM-JAY provides benefits on a cashless basis to eligible "



                    "beneficiaries, subject to the annual coverage limit. "



                    "These include " + benefit_text + "."



                )





        # More robust fallback for the same official wording.



        wanted = [



            "Hospitalization expense",



            "Day care treatment",



            "Follow-up care",



            "Pre and post hospitalization expense",



            "Newborn child / children",



        ]





        
        found = []





        for item in wanted:



            if item.lower() in low:



                found.append(item)





        if found:



            return (



                "PM-JAY provides benefits on a cashless basis to eligible "



                "beneficiaries, subject to the annual coverage limit. "



                "The documented benefits include "



                + ", ".join(found)



                + "."



            )





    # --------------------------------------------------



    # PM-KISAN



    # --------------------------------------------------
        # PM-KISAN
    if scheme == "pm_kisan":

        if is_benefit and (
            "6000" in low or "₹6,000" in combined
        ):
            return (
                "PM-KISAN provides income support to eligible landholding "
                "farmers' families. The scheme provides ₹6,000 per year, "
                "released through Direct Benefit Transfer in eligible cases."
            )


    # --------------------------------------------------



    # PM UJJWALA



    # --------------------------------------------------





    if scheme == "pm_ujjwala":





        benefit_sentences = []





        for document in results:



            for sentence in split_useful_units(document.page_content):





                low_sentence = sentence.lower()





                if any(



                    term in low_sentence



                    for term in [



                        "benefit", "lpg connection",



                        "deposit free", "financial assistance",



                        "assistance", "connection"



                    ]



                ):



                    if "ujjwala" in low_sentence or "lpg" in low_sentence:



                        benefit_sentences.append(sentence)





        if benefit_sentences:



            return " ".join(benefit_sentences[:2])





    # --------------------------------------------------



    # PMAY-G



    # --------------------------------------------------





    if scheme == "pmay_g":





        benefit_sentences = []





        for document in results:



            for sentence in split_useful_units(document.page_content):





                low_sentence = sentence.lower()





                if any(



                    term in low_sentence



                    for term in [



                        "₹1.20 lakh",



                        "1.20 lakh",



                        "₹1.30 lakh",



                        "1.30 lakh",



                        "toilet assistance",



                        "persondays",



                        "financial assistance"



                    ]



                ):



                    benefit_sentences.append(sentence)





        if benefit_sentences:



            return " ".join(benefit_sentences[:3])





    return None





# ==================================================



# CLEAN DIRECT ANSWERS FOR COMMON USER QUESTIONS



# ==================================================





def get_clean_sentences(results):



    sentences = []





    for document in results:



        for sentence in split_useful_units(document.page_content):



            sentence = clean_answer_sentence(sentence)





            if len(sentence.split()) < 7:



                continue





            # Avoid sentences that are mainly PDF form fields, document



            # references, or source metadata.



            low = sentence.lower()





            bad_patterns = [



                "paste your photo here",



                "photograph-poa",



                "poa21",



                "poa22",



                "poa23",



                "poa24",



                "poa25",



                "abbreviations used",



                "documentation of",



                "user guidelines version",



                "operational guidelines",



                "table of contents",



                "annexure",



            ]





            if any(x in low for x in bad_patterns):



                continue





            sentences.append(sentence)





    # De-duplicate while preserving order.



    unique = []



    seen = set()





    for sentence in sentences:



        key = re.sub(r"\W+", " ", sentence.lower()).strip()





        if key in seen:



            continue





        seen.add(key)



        unique.append(sentence)





    return unique





def direct_clean_answer(question, results, scheme):





    q = question.lower()





    is_definition = any(



        x in q for x in [



            "what is",



            "what's",



            "tell me about",



            "give details",



            "details about",



            "more information",



            "more info"



        ]



    )





    is_benefit = is_benefit_question(q)





    is_eligibility = any(



        x in q for x in [



            "eligible",



            "eligibility",



            "qualify",



            "who can",



            "who is eligible"



        ]



    )





    is_document = "document" in q or "documents" in q





    is_application = any(



        x in q for x in [



            "apply",



            "application",



            "procedure",



            "registration",



            "how can i"



        ]



    )





    # For short follow-ups, the scheme has already been resolved by memory.



    if not (



        is_definition



        or is_benefit



        or is_eligibility



        or is_document



        or is_application



    ):



        return None





    # Concise PM-KISAN amount answer, guarded by retrieved official text.
    if scheme == "pm_kisan" and is_benefit:
        retrieved_text = " ".join(
            clean_pdf_text(document.page_content) for document in results
        ).lower()
        if "6000" in retrieved_text:
            return (
                "An eligible PM-KISAN farmer family receives ₹6,000 per year. "
                "The amount is transferred directly to the beneficiary's bank account "
                "through Direct Benefit Transfer (DBT), subject to scheme rules."
            )

    sentences = get_clean_sentences(results)





    if not sentences:



        return None





    scored = []





    for sentence in sentences:



        low = sentence.lower()



        score = 0





        # ----------------------------------------------



        # Scheme relevance



        # ----------------------------------------------





        if scheme == "pm_kisan":



            if "pm-kisan" in low:



                score += 25



            if "kisan samman nidhi" in low:



                score += 20



            if "income support" in low:



                score += 18



            if "landholding farmer" in low:



                score += 15



            if "6000" in low or "₹6,000" in sentence:



                score += 20





        elif scheme == "pm_jay":



            if "pm-jay" in low:



                score += 25



            if "ayushman bharat" in low:



                score += 20



            if "cashless" in low:



                score += 15



            if "hospitalization" in low:



                score += 12



            if "5,00,000" in sentence or "500000" in low:



                score += 20





        elif scheme == "pm_ujjwala":



            if "ujjwala" in low:



                score += 25



            if "pmuy" in low:



                score += 20



            if "lpg connection" in low:



                score += 18



            if "woman" in low:



                score += 10



            if "household" in low:



                score += 8





        elif scheme == "pmay_g":



            if "pmay-g" in low:



                score += 25



            if "pradhan mantri awaas yojana" in low:



                score += 20



            if "pucca house" in low:



                score += 15



            if "rural" in low:



                score += 10



            if "1.20 lakh" in low or "₹1.20 lakh" in sentence:



                score += 20



            if "1.30 lakh" in low or "₹1.30 lakh" in sentence:



                score += 20





        # ----------------------------------------------



        # Intent



        # ----------------------------------------------





        if is_definition:



            terms = [



                "scheme", "provides", "aims", "objective",



                "purpose", "income support", "cashless",



                "lpg connection", "pucca house", "rural housing"



            ]



            score += sum(8 for x in terms if x in low)





        elif is_benefit:



            terms = [



                "benefit", "benefits", "financial", "assistance",



                "support", "amount", "payment", "installment",



                "instalment", "₹", "6000", "lakh", "cashless",



                "connection", "subsidy", "hospitalization",



                "day care", "follow-up", "newborn"



            ]



            score += sum(10 for x in terms if x in low)





        elif is_eligibility:



            terms = [



                "eligible", "eligibility", "household", "houseless",



                "woman", "farmer", "beneficiary", "exclusion",



                "secc", "awaas+", "adult woman", "18 years"



            ]



            score += sum(10 for x in terms if x in low)





        elif is_document:



            terms = [



                "document", "kyc", "verification", "certificate",



                "identity", "proof", "aadhaar"



            ]



            score += sum(10 for x in terms if x in low)





        elif is_application:



            terms = [



                "apply", "application", "procedure", "registration",



                "verification", "gram sabha", "awaassoft",



                "awaasapp", "portal"



            ]



            score += sum(10 for x in terms if x in low)





        # Strongly reject form/template/source lines.



        bad = [



            "photograph",



            "poa",



            "paste your photo",



            "revised as on",



            "version november",



            "abbreviations used",



            "documentation of",



            "operational guidelines",



            "user guidelines"



        ]



        score -= sum(25 for x in bad if x in low)





        if score > 0:



            scored.append((score, sentence))





    scored.sort(key=lambda x: x[0], reverse=True)





    selected = []



    seen = set()





    for score, sentence in scored:



        key = re.sub(r"\W+", " ", sentence.lower()).strip()





        if key in seen:



            continue





        # Don't return huge raw PDF chunks.



        if len(sentence.split()) > 55:



            continue





        seen.add(key)



        selected.append(sentence)





        if len(selected) >= 3:



            break





    if not selected:



        return None





    # Scheme-specific clean wording, using only facts already retrieved.



    if scheme == "pm_ujjwala" and is_definition:



        # Prefer the sentence that actually describes the scheme.



        preferred = [



            s for _, s in scored



            if "ujjwala" in s.lower()



            and (



                "lpg connection" in s.lower()



                or "free lpg" in s.lower()



                or "scheme" in s.lower()



            )



        ]



        if preferred:



            selected = preferred[:2]





    if scheme == "pm_kisan" and is_definition:



        preferred = [



            s for _, s in scored



            if (



                "pm-kisan" in s.lower()



                or "income support" in s.lower()



            )



            and "operational guidelines" not in s.lower()



        ]



        if preferred:



            selected = preferred[:2]





    if scheme == "pm_jay" and is_definition:



        preferred = [



            s for _, s in scored



            if (



                "pm-jay" in s.lower()



                or "ayushman bharat" in s.lower()



            )



            and "payment in special cases" not in s.lower()



        ]



        if preferred:



            selected = preferred[:2]





    if scheme == "pmay_g" and is_definition:



        preferred = [



            s for _, s in scored



            if (



                "pmay-g" in s.lower()



                or "pradhan mantri awaas yojana" in s.lower()



                or "pucca house" in s.lower()



            )



        ]



        if preferred:



            selected = preferred[:2]





    answer = " ".join(selected)



    answer = re.sub(r"\s+", " ", answer).strip()





    if len(answer) > 700:



        answer = answer[:700].rsplit(" ", 1)[0] + "."





    if not answer.endswith((".", "?", "!")):



        answer += "."





    return answer





# ==================================================



# GENERATE FINAL ANSWER



# ==================================================






# ==================================================
# DETERMINISTIC, SCHEME-SPECIFIC ANSWER EXTRACTION
# ==================================================
# These short answers prevent the language model from selecting unrelated
# passages (for example, MGNREGA wages instead of PMAY-G unit assistance).
# Values below are taken from the scheme documents already ingested in FAISS.
# If a question asks for a detail not covered here, normal PDF-based RAG runs.

def scheme_specific_answer(question, scheme):
    q = re.sub(r"[^a-z0-9₹ ]+", " ", (question or "").lower())
    q = re.sub(r"\s+", " ", q).strip()

    def has_any(*terms):
        return any(term in q for term in terms)

    # ---------------- PMAY-G ----------------
    if scheme == "pmay_g":

        # Eligibility
        if has_any(
            "eligible", "eligibility", "who can apply",
            "who is eligible", "qualify", "who can get"
        ):
            return (
                "According to the PMAY-G guidelines, eligible beneficiaries "
                "include houseless households and households living in zero, "
                "one or two-room houses with kutcha walls and kutcha roofs, "
                "as identified through SECC data. Additional beneficiaries "
                "may be selected from the Awaas+ list. Eligibility is subject "
                "to the applicable exclusion process and verification by "
                "the Gram Sabha."
            )

        # Main objective of PMAY-G
        if has_any(
            "main objective", "objective", "aim", "purpose",
            "what is pmay", "what does pmay"
        ):
            return (
                "The main objective of PMAY-G is to provide pucca houses "
                "with basic amenities to eligible houseless households "
                "and households living in kutcha or dilapidated houses "
                "in rural areas."
            )

        # Minimum house size
        if has_any(
            "minimum house size", "minimum size", "house size",
            "size of house", "area of house", "minimum area", "how big"
        ):
            return (
                "Under PMAY-G, the minimum house size is 25 square metres. "
                "The house should include a dedicated area for hygienic cooking."
            )

        # Financial assistance
        if has_any(
            "financial assistance", "unit assistance",
            "how much assistance", "amount of assistance",
            "housing assistance", "financial support",
            "how much money", "amount provided",
            "assistance provided"
        ):
            return (
                "Under the PMAY-G framework, the unit assistance is ₹1.20 lakh "
                "in plain areas and ₹1.30 lakh in specified difficult, hilly, "
                "North-Eastern and IAP areas. This is the housing assistance. "
                "MGNREGA wage support of 90 persondays (95 persondays in the "
                "specified areas) is additional and is not part of the unit assistance."
            )

        # MGNREGA wage support
        if has_any(
            "mgnrega", "persondays", "person days",
            "wage employment", "wage support"
        ):
            return (
                "PMAY-G beneficiaries are provided 90 persondays of unskilled wage "
                "employment through MGNREGS for house construction. The provision "
                "is 95 persondays in Hill States, difficult areas, North-Eastern "
                "States and IAP districts, as stated in the framework."
            )

        # Toilet assistance
        if has_any("toilet", "sanitation") and has_any(
            "amount", "assistance", "money", "support"
        ):
            return (
                "The PMAY-G framework provides ₹12,000 assistance for toilet "
                "construction through convergence with the relevant sanitation programme."
            )
    
    # ---------------- PM-KISAN ----------------
    if scheme == "pm_kisan":

        # Required documents and details
        if has_any(
            "document", "documents", "required document",
            "what should i submit", "proof required",
            "papers required"
        ):
            return (
                "For PM-KISAN registration, the required details include "
                "the farmer's name, Aadhaar number or another accepted "
                "identity proof, land details, address details, and bank "
                "account information including IFSC code. Please confirm "
                "the exact requirements through the official PM-KISAN portal."
            )

        # Installments
        if has_any(
            "installment", "instalment", "instalments",
            "installments", "how many payments",
            "payment schedule", "payment frequency", "how often"
        ):
            return (
                "PM-KISAN provides ₹6,000 per year in three equal instalments "
                "of ₹2,000 each. The amount is transferred directly to eligible "
                "farmers' bank accounts through Direct Benefit Transfer (DBT), "
                "subject to the scheme's exclusion criteria."
            )

        # Financial assistance
        if has_any(
            "how much", "amount", "financial assistance",
            "income support", "money provided", "benefit amount"
        ):
            return (
                "PM-KISAN provides income support of ₹6,000 per year to eligible "
                "landholding farmer families. It is paid in three equal instalments "
                "of ₹2,000 through Direct Benefit Transfer (DBT), subject to exclusions."
            )

        # Eligibility
        if has_any(
            "who can receive", "who is eligible", "eligibility",
            "eligible farmers", "who can apply", "qualify"
        ):
            return (
                "PM-KISAN is intended for eligible landholding farmer families "
                "having cultivable land, subject to the scheme's exclusion criteria. "
                "Not every landholder automatically qualifies; the exclusions and "
                "land-record conditions in the official guidelines must be checked."
            )
    # ---------------- PM-JAY ----------------
    if scheme == "pm_jay":

        # Eligibility
        if has_any(
            "eligible", "eligibility", "who can apply",
            "who can get", "qualify", "who is covered"
        ):
            return (
                "According to the PM-JAY guidelines, eligible beneficiaries "
                "include poor and vulnerable families identified under SECC "
                "deprivation criteria D1, D2, D3, D4, D5 and D7, automatically "
                "included categories, and 11 defined categories of urban "
                "unorganised workers. Existing RSBY beneficiary families not "
                "listed in the SECC database are also included, subject to "
                "scheme rules."
            )

        # Benefits
        if has_any(
            "benefit", "benefits", "what does it cover",
            "covered treatment", "what is covered",
            "facilities", "services provided"
        ):
            return (
                "PM-JAY provides cashless hospitalisation benefits to eligible "
                "beneficiaries. These include hospitalisation expenses, day-care "
                "treatment, pre- and post-hospitalisation expenses, follow-up care "
                "and newborn child benefits, subject to scheme rules and coverage."
            )

        # Annual coverage amount
        if has_any(
            "how much", "coverage amount", "cover amount",
            "financial cover", "insurance amount",
            "annual coverage", "five lakh", "5 lakh"
        ):
            return (
                "Under PM-JAY, eligible families receive health cover of up to "
                "₹5 lakh per family per year for covered hospitalisation services. "
                "Treatment is provided on a cashless basis at empanelled hospitals, "
                "subject to scheme rules and package coverage."
            )

        # Cashless treatment
        if has_any(
            "cashless", "hospitalisation", "hospitalization",
            "medical treatment", "procedures"
        ):
            return (
                "PM-JAY covers eligible secondary and tertiary hospitalisation "
                "services and specified day-care procedures through approved "
                "packages at empanelled hospitals. Coverage depends on the "
                "applicable Health Benefit Package and scheme rules."
            )
       
    # ---------------- PM UJJWALA ----------------
    if scheme == "pm_ujjwala":

        # Main objective
        if has_any(
            "main objective", "objective",
            "aim", "purpose", "why was the scheme launched"
        ):
            return (
                "The main objective of PM Ujjwala Yojana is to provide "
                "clean cooking fuel (LPG) to households by replacing "
                "traditional fuels such as firewood, coal and cow-dung cakes. "
                "It aims to reduce indoor air pollution, protect the health "
                "of women and children, and empower women by providing LPG "
                "connections in the name of adult women."
            )

        # Benefits and financial assistance
        if has_any(
            "benefit", "benefits", "what is provided",
            "what do beneficiaries get", "free connection",
            "lpg connection", "financial assistance",
            "how much", "amount", "subsidy"
        ):
            return (
                "PM Ujjwala Yojana provides deposit-free LPG connections "
                "to eligible women from poor households. Under Ujjwala 2.0, "
                "beneficiaries can also receive a free first refill and a "
                "gas stove. The scheme guide lists financial assistance of "
                "₹2,050 for a 14.2 kg connection and ₹1,300 for a 5 kg "
                "connection. It also mentions a ₹300 subsidy on up to "
                "9 refills per year, subject to applicable government rules."
            )

        # Eligibility
        if has_any(
            "who is eligible", "eligibility", "who can apply",
            "eligible", "qualify", "age requirement", "minimum age"
        ):
            return (
                "According to the uploaded PMUY guide, the applicant must be "
                "a woman aged 18 years or above. No other household member "
                "should already have an LPG connection. The applicant must "
                "also belong to an eligible household category under the "
                "scheme. Current eligibility rules should be verified before applying."
            )

    return None



def generate_answer(question, context, language, scheme, results, fast=False):
    """Create a concise answer grounded in the selected scheme's PDF."""

    # Prefer precise scheme/question extraction before broad PDF sentence ranking.
    english_answer = scheme_specific_answer(question, scheme)

    if not english_answer:
        english_answer = direct_scheme_answer(question, results, scheme)

    if not english_answer:
        english_answer = direct_clean_answer(question, results, scheme)

    if not english_answer:
        try:
            english_answer = generate_english_answer(question, context, scheme, fast=fast)
        except Exception as e:
            print("FLAN-T5 generation error:", e)
            english_answer = ""

    if not answer_is_grounded(english_answer, context, scheme):
        print("Generated answer failed grounding check; using document fallback.")
        english_answer = fallback_answer(question, results, scheme)

    if not english_answer:
        english_answer = (
            "Sorry, I could not find enough relevant information "
            "in the available government documents."
        )

    if language != "en":
        return translate_answer(english_answer, language)

    return english_answer


# ==================================================





@app.get("/", response_class=HTMLResponse)



async def home():





    return """



    <html>



    <head>



        <title>JanMitra AI</title>



    </head>





    <body style="



        font-family: Arial;



        padding: 40px;



        background-color: #f5f5f5;



    ">





        <h1>JanMitra AI 🇮🇳</h1>





        <h2>Government Welfare Scheme Assistant</h2>





        <p>



            AI-powered multilingual government welfare



            scheme assistant.



        </p>





        <p>



            Supported languages:



            English, Hindi, Tamil, Telugu and Kannada.



        </p>





        <br>





        <a href="/docs">Open FastAPI Docs</a>





    </body>



    </html>



    """





# ==================================================



# TEST ENDPOINT



# ==================================================





@app.get("/test")

async def test(

    query: str,

    language: str = None,

    session_id: str = "web",

    fast: bool = False

):

    """Answer a question using the official scheme PDFs and RAG pipeline."""

    if not query or not query.strip():

        return {

            "query": query or "",

            "language": "English",

            "response": "Please enter a question.",

            "sources": []

        }



    # Keep the language of the user's ORIGINAL words before normalization.
    _asked_lang = detect_language(query.strip())
    _overview = get_scheme_overview(query.strip(), _asked_lang)
    if _overview:
        return {
            "query": query,
            "language": LANGUAGE_NAMES.get(_asked_lang, "English"),
            "response": _overview,
            "sources": [],
        }

    original_query = expand_short_scheme_question(query.strip())

    # Detect the actual language of the user's question
    input_language = detect_language(original_query)

    # Select the response language independently
    if language and language in LANGUAGE_NAMES:
        response_language = language
    else:
        response_language = input_language

    language_name = LANGUAGE_NAMES.get(
        response_language, "English"
    )

    # Translate the question into English for PDF retrieval
    search_query = original_query

    if input_language != "en":
        search_query = translate_text(
            original_query,
            input_language,
            "en"
        )


    # Keep scheme context isolated by browser session / WhatsApp sender.

    scheme = resolve_scheme(search_query, session_id)



    print("Original query:", original_query)

    print("English search query:", search_query)

    print("Selected language:", language_name)

    print("Resolved scheme:", scheme)



    retrieval_query = create_retrieval_query(search_query, scheme)

    print("Retrieval query:", retrieval_query)



    results = retrieve_scheme_documents(retrieval_query, scheme, k=12)



    if not results:

        response = (

            "Sorry, I could not find relevant information "

            "in the available government scheme documents."

        )

        if response_language != "en":
            response = translate_answer(response, response_language, fast)

        return {

            "query": original_query,

            "language": language_name,

            "response": response,

            "sources": []

        }



    sources = []

    for document in results:

        item = {

            "source": document.metadata.get("source", "Unknown"),

            "page": document.metadata.get("page", "Unknown")

        }

        if item not in sources:

            sources.append(item)



    context = build_context(search_query, results, scheme)

    print("Context selected for AI:")

    print(context[:2500])



    answer = generate_answer(

        search_query,

        context,

        "en",  # Generate in English; translate once at the end.

        scheme,

        results,

        fast

    )



    if not answer or len(answer.split()) < 8:

        answer = fallback_answer(search_query, results, scheme)



    if response_language != "en":
        answer = translate_answer(answer, response_language, fast)


    return {

        "query": original_query,

        "language": language_name,

        "response": answer,

        "sources": sources

    }





# Warm up the full RAG pipeline once at server startup so the FIRST real
# user message does not pay one-time initialization costs (FAISS first
# search, torch lazy init, etc.). The RAG logic itself is untouched.
@app.on_event("startup")
async def warmup_rag_pipeline():
    try:
        print("Warming up full RAG pipeline...")
        await test(
            query="What is PM-KISAN scheme and who is eligible?",
            language="en",
            session_id="warmup"
        )
        print("RAG pipeline warmed up.")
    except Exception as _e:
        print("RAG warm-up failed:", _e)


@app.get("/health")

async def health_check():

    """Simple health check endpoint so monitoring tools get a 200 OK."""

    return {"status": "ok"}


@app.post("/voice")
async def browser_voice_query(
    audio: UploadFile = File(...),
    language: str = Form("auto")
):
    """Voice Assistant: browser uploads audio -> Whisper -> RAG -> JSON answer."""
    if _whisper_model is None:
        return {
            "transcription": "",
            "response": "Voice assistant is unavailable right now.",
            "sources": [],
        }
    try:
        _suffix = os.path.splitext(audio.filename or "")[1] or ".webm"
        _path = os.path.join(tempfile.gettempdir(), "janmitra_browser_voice" + _suffix)
        with open(_path, "wb") as f:
            f.write(await audio.read())
        # Keep Whisper in auto mode: forcing an Indic language on this
        # model can produce garbled text. The user's dropdown choice is
        # used below to set the ANSWER language, not to force decoding.
        segments, info = _whisper_model.transcribe(
            _path, vad_filter=True, beam_size=1
        )
        text = " ".join(seg.text.strip() for seg in segments).strip()
        print(
            f"Browser voice transcribed (lang={info.language}, "
            f"confidence={info.language_probability:.2f}): {text!r}"
        )
        if not text:
            return {
                "transcription": "",
                "response": "Sorry, I could not understand the voice. Please try again.",
                "sources": [],
            }
        response_lang = (
            language if language in ("en", "hi", "ta", "te", "kn") else info.language
        )
        if response_lang == "en":
            # Recognize common romanized Indic question words when
            # Whisper misdetects the language with low confidence.
            _low = text.lower()
            if re.search(r"\b(yenu|andare|ante|enu|yahene|yaake|hega)\b", _low):
                response_lang = "kn"
            elif re.search(r"\b(kya|kaise|kyun|kahan|hain)\b", _low):
                response_lang = "hi"
            elif re.search(r"\b(enna|eppadi|enaku|yenna)\b", _low):
                response_lang = "ta"
            elif re.search(r"\b(enti|ela|enduku|ekkada)\b", _low):
                response_lang = "te"
        print(f"Voice answer language: {response_lang}")
        _overview = get_scheme_overview(text, response_lang)
        if _overview:
            return {
                "transcription": text,
                "response": _overview,
                "language": LANGUAGE_NAMES.get(response_lang, "English"),
                "sources": [],
            }
        text = expand_short_scheme_question(text)
        result = await test(
            query=text,
            language=response_lang,
            session_id="web-voice"
        )
        return {
            "transcription": text,
            "response": result.get("response", ""),
            "language": result.get("language", response_lang),
            "sources": result.get("sources", []),
        }
    except Exception as e:
        print("Browser voice error:", repr(e))
        return {
            "transcription": "",
            "response": "Sorry, voice processing failed. Please try again.",
            "sources": [],
        }



# Backend text-to-speech: answers can be heard in the correct language even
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


@app.post("/webhook")



async def whatsapp_webhook(
    request: Request,
    background_tasks: BackgroundTasks
):





    try:



        # Read the incoming Twilio form data



        body = await request.body()





        form_data = parse_qs(



            body.decode("utf-8")



        )





        incoming_message = form_data.get(



            "Body", [""]



        )[0].strip()





        sender = form_data.get(



            "From", ["unknown"]



        )[0]





        print("WhatsApp sender:", sender)



        print("WhatsApp message:", incoming_message)


        # Voice note support: Twilio sends audio as MediaUrl0 +
        # MediaContentType0 while "Body" stays empty. Transcribe the
        # audio with Whisper and use the text as the user's question.
        _voice_note = False
        _media_url = form_data.get("MediaUrl0", [None])[0]
        _media_type = form_data.get("MediaContentType0", [""])[0]
        if not incoming_message and _media_url and str(_media_type).startswith("audio"):
            _voice_note = True
            print("Voice note received, transcribing with Whisper...")
            incoming_message = transcribe_whatsapp_voice(_media_url)
            print("WhatsApp transcribed question:", incoming_message)





        # Create Twilio reply



        twilio_response = MessagingResponse()





        # --- Language-aware acknowledgment and routing ---
        msg_lang = detect_language(incoming_message) if incoming_message else "en"

        _ACK_MESSAGES = {
            "hi": "\u0906पका प्रश्न मिल गया है। JanMitra AI उत्तर तैयार कर रहा है।",
            "ta": "உங்கள் கேள்வி கிடைத்தது. JanMitra AI பதிலை தயாரிக்கிறது.",
            "te": "మీ ప్రశ్న అందింది. JanMitra AI సమాధానం సిద్ధం చేస్తోంది.",
            "kn": "\u0ca8ಿಮ್ಮ ಪ್ರಶ್ನೆ ಸ್ವೀಕರಿಸಲಾಗಿದೆ. JanMitra AI ಉತ್ತರ ತಯಾರಿಸುತ್ತಿದೆ.",
            "en": "Your question has been received. JanMitra AI is preparing your answer.",
        }
        _WELCOME_MESSAGES = {
            "hi": "\u0928मस्ते! JanMitra AI में आपका स्वागत है। कृपया अपना प्रश्न भेजें।",
            "ta": "வணக்கம்! JanMitra AI-க்கு வரவேற்கிறோம். உங்கள் கேள்வியை அனுப்புங்கள்.",
            "te": "స్వాగతం! దಯచేసి మీ ప్రశ్నను పంపండి.",
            "kn": "ಸ್ವಾಗತ! ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಕಳುಹಿಸಿ.",
            "en": "Hello! Welcome to JanMitra AI. Please send your government scheme question.",
        }

        if not incoming_message and _voice_note:
            # Voice note arrived but Whisper could not understand it.
            twilio_response.message(
                "Sorry, I could not understand the voice message. "
                "Please try again or type your question."
            )
            return Response(
                content=str(twilio_response),
                media_type="application/xml"
            )

        if not incoming_message:
            twilio_response.message(
                _WELCOME_MESSAGES.get(msg_lang, _WELCOME_MESSAGES["en"])
            )
        elif os.getenv("WHATSAPP_REST_REPLY", "false").lower() == "true":
            # Only for UPGRADED Twilio accounts: the ack is sent now and the
            # answer follows via the REST API in a background task.
            background_tasks.add_task(
                process_whatsapp_message,
                incoming_message,
                sender
            )
            twilio_response.message(
                _ACK_MESSAGES.get(msg_lang, _ACK_MESSAGES["en"])
            )
        else:
            # Default: generate the FULL answer now and return it in the
            # TwiML response. Twilio trial/tryout accounts reject free-form
            # REST API sends (error 21654 "ContentSid Required"), but TwiML
            # webhook replies are delivered normally.
            reply_text = await build_whatsapp_reply(incoming_message, sender)
            twilio_response.message(reply_text)

    




        return Response(



            content=str(twilio_response),



            media_type="application/xml"



        )





    except Exception as e:





        print("WhatsApp webhook error:", str(e))





        error_response = MessagingResponse()





        error_response.message(



            "Sorry, JanMitra AI is temporarily unable "



            "to process your message. Please try again."



        )





        return Response(



            content=str(error_response),



            media_type="application/xml"



        )
