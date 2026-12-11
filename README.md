# JanMitra AI: Intelligent WhatsApp Assistant for Indian Government Welfare

JanMitra AI is an academic prototype that answers citizens' questions about government welfare schemes using **Retrieval-Augmented Generation (RAG)** over the official scheme PDFs. Every answer is shown with its **source PDF and page number**, and the assistant is available in a **React web app** and on **WhatsApp** (via Twilio) in five languages.


## WHY THIS PROJECT

Welfare scheme details are published in long official PDF guidelines that are hard to search, especially for people who are more comfortable in a regional language. General-purpose chatbots answer fluently but can state benefit amounts or eligibility rules that are not in the official documents. JanMitra AI restricts every answer to the official PDF of the scheme being asked about and shows where it came from.

## Supported schemes

| Scheme | Source PDF |
|---|---|
| PM-KISAN | `pm_kisan.pdf` |
| Ayushman Bharat PM-JAY | `pm_jay.pdf` |
| PM Ujjwala Yojana | `PM_Ujjwala_Yojana_Complete_Guide.pdf` |
| PMAY-G (Rural Housing) | `pmay_g.pdf` |

## Features

- **Source-cited answers:** each answer lists the PDF filename and page.
- **Scheme isolation:** retrieval only uses chunks from the resolved scheme's PDF, which prevents cross-scheme mix-ups.
- **Multi-tier answer cascade:** deterministic extractors first, then FLAN-T5-Base, followed by a grounding guard.
- **Session memory:** follow-up questions without a scheme name reuse the last scheme in the session.
- **Five languages:** English, Hindi, Tamil, Telugu and Kannada (language detection + int8-quantized NLLB-200 translation).
- **Web app:** Home, Chat, Schemes catalogue, Voice and About pages.
- **WhatsApp bot:** Twilio webhook for text questions.
- **Voice (experimental):** speech-to-text with faster-whisper and spoken answers with edge-tts.

### Implementation status

| Feature | Status |
|---|---|
| Text Q&A (web and WhatsApp) | Implemented; WhatsApp text tested by the team |
| Scheme catalogue | Implemented |
| Regional-language translation | Implemented; accuracy to be verified |
| Voice input and spoken answers (web) | Implemented; verification pending |
| WhatsApp voice notes | Coded; not confirmed |

## How it works

**Offline ingestion** (`ingest.py`): PDFs are parsed with `pypdf` page by page, split into overlapping chunks (1000 characters, 200 overlap), embedded with `all-MiniLM-L6-v2` (384-dim) and stored in a **FAISS** index.

**Online query flow:**
1. Detect the language and translate the question to English if needed.
2. Resolve the scheme (a scheme named in the question beats session memory).
3. Retrieve chunks from that scheme's PDF only (FAISS, k = 12).
4. Score sentences to build a compact context.
5. Generate an answer with deterministic extractors, falling back to FLAN-T5-Base.
6. Run the **grounding guard** against the retrieved text.
7. Translate the answer back and return it with citations (and optionally speech).

### Architecture

```
Client tier        React SPA (Vite)  |  WhatsApp (Twilio)
        |
Delivery tier      FastAPI: /  /health  /test  /voice  /speak  /webhook
        |
Language & speech  langdetect | NLLB-200 (int8) | faster-whisper | edge-tts
        |
RAG tier           scheme resolver -> FAISS retrieval -> sentence scoring
                   -> answer cascade -> grounding guard
        |
Storage tier       official PDFs | FAISS index (disk) | RAM caches/sessions
```

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, Uvicorn |
| RAG | LangChain, pypdf, FAISS, sentence-transformers (`all-MiniLM-L6-v2`) |
| Generation | `google/flan-t5-base` |
| Translation | `facebook/nllb-200-distilled-600M` (dynamic int8 quantization) |
| Speech | faster-whisper (speech-to-text), edge-tts (text-to-speech) |
| Messaging | Twilio WhatsApp API, ngrok HTTPS tunnel |
| Frontend | React 19, Vite, Axios, lucide-react |

## Repository structure

```
whatsapp-grievance-bot/
├── app.py                 # FastAPI backend, RAG logic, webhook
├── ingest.py              # Builds the FAISS index from schemes/*.pdf
├── scheme_data.txt
├── schemes/               # Official scheme PDFs (knowledge source)
├── faiss_index/           # Generated vector index
├── frontend/              # React + Vite web app
├── full_smoke_test.py     # End-to-end backend smoke test
├── test_*.py, verify_warmup.py   # Standalone verification scripts
└── .gitignore
```

## Getting started

### Prerequisites

- Python 3.12 and Node.js
- Official scheme PDFs placed in `schemes/`
- Hardware used in development: 16 GB RAM recommended for the local models; an NVIDIA GPU is optional (faster-whisper falls back to CPU)
- For WhatsApp: a Twilio account (WhatsApp sandbox) and [ngrok](https://ngrok.com/)

### 1. Backend

```bash
cd whatsapp-grievance-bot
python -m venv venv
# Windows
.\venv\Scripts\activate
# Install dependencies (no requirements.txt yet; see Known limitations)

# Build the FAISS index from schemes/*.pdf
python ingest.py

# Start the server (models warm up on start)
python -m uvicorn app:app --host 0.0.0.0 --port 8000
```

Check it is running:

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok"}
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

### 3. WhatsApp (optional)

1. Join the Twilio WhatsApp sandbox from your test phone.
2. Start a tunnel: `ngrok http 8000`.
3. Set the Twilio sandbox "incoming message" URL to `https://<your-ngrok-url>/webhook`. Update it whenever the ngrok address changes.
4. Send a scheme question on WhatsApp.

Keep Twilio credentials in **environment variables** and never commit them. The `WHATSAPP_REST_REPLY` flag selects the webhook delivery mode.

## API endpoints

| Method and path | Input | Output |
|---|---|---|
| `GET /` | none | HTML status page |
| `GET /health` | none | `{"status":"ok"}` |
| `GET /test` | `query`, `language`, `session_id`, `fast` | JSON answer and sources |
| `POST /voice` | audio file, `language` | JSON transcription and answer |
| `POST /speak` | `text`, `language` | `audio/mpeg` (503 on failure) |
| `POST /webhook` | Twilio form fields | TwiML XML |

Interactive docs are available at `http://127.0.0.1:8000/docs`.

## Testing

There is no automated pytest suite yet. Verification uses standalone scripts and manual testing of the web UI:

```bash
python full_smoke_test.py      # end-to-end backend smoke test
python test_short_questions.py # bare and romanised scheme questions
python test_greetings.py       # greeting detection
python test_webhook_fresh.py   # webhook behaviour
python verify_warmup.py        # startup warm-up check
```

The frontend is checked with `oxlint` and production builds.

## Known limitations

- Only four schemes are supported; they are hard-coded in the backend and frontend catalogue.
- No formal accuracy benchmark has been run, and regional-language quality is not yet verified.
- The grounding guard is a basic check (minimum length, no hallucination phrases, token overlap, scheme identifier). It does not guarantee factual correctness.
- Sessions and caches live in RAM and are lost on restart.
- Twilio, ngrok and edge-tts need internet access, so the full application does not work offline.
- No `requirements.txt` or automated test suite yet.
- Development uses HTTP over an ngrok tunnel. Before any public deployment, add Twilio signature validation, a stable HTTPS address and request limits.

## Future scope

- PostgreSQL for persistent sessions and query logs
- Admin dashboard for PDF upload and usage analytics
- More central and state schemes
- Number and date cross-checking in the grounding guard
- Public deployment and a formal evaluation of accuracy


