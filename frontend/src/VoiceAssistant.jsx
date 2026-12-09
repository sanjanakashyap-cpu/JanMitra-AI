import { useEffect, useRef, useState } from "react";
import axios from "axios";
import {
  Mic, Square, Volume2, Menu, AlertCircle, CheckCircle2, Loader,
} from "lucide-react";

const API_URL = "http://127.0.0.1:8000";

// BCP-47 tags used by browser speech synthesis for each answer language.
const TTS_LANG = {
  English: "en-US",
  Hindi: "hi-IN",
  Tamil: "ta-IN",
  Telugu: "te-IN",
  Kannada: "kn-IN",
};

const languages = [
  { code: "auto", native: "Auto Detect" },
  { code: "en", native: "English" },
  { code: "hi", native: "हिंदी" },
  { code: "ta", native: "தமிழ்" },
  { code: "te", native: "తెలుగు" },
  { code: "kn", native: "ಕನ್ನಡ" },
];

export default function VoiceAssistant({ onOpenMenu, language, onLanguageChange }) {
  const [recording, setRecording] = useState(false);
  const [busy, setBusy] = useState(false);
  const [state, setState] = useState("ready"); // ready | listening | processing | answer | error
  const [transcription, setTranscription] = useState("");
  const [answer, setAnswer] = useState("");
  const [answerLang, setAnswerLang] = useState("English");
  const [voices, setVoices] = useState([]);
  const [sources, setSources] = useState([]);
  const [speaking, setSpeaking] = useState(false);
  const [message, setMessage] = useState("Press the microphone and speak your question.");
  const recorderRef = useRef(null);
  const chunksRef = useRef([]);

  // Browser voices load asynchronously in Chrome/Edge.
  useEffect(() => {
    if (!("speechSynthesis" in window)) return undefined;
    const load = () => setVoices(window.speechSynthesis.getVoices());
    load();
    window.speechSynthesis.addEventListener?.("voiceschanged", load);
    return () => window.speechSynthesis.removeEventListener?.("voiceschanged", load);
  }, []);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunksRef.current.push(e.data);
      };
      recorder.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop());
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        if (!blob.size) {
          setState("error");
          setMessage("No audio was captured. Please try again.");
          return;
        }
        setBusy(true);
        setState("processing");
        setMessage("Whisper is transcribing your voice and JanMitra AI is preparing the answer…");
        try {
          const form = new FormData();
          form.append("audio", blob, "voice.webm");
          form.append("language", language);
          const resp = await axios.post(`${API_URL}/voice`, form, { timeout: 180000 });
          setTranscription(resp.data.transcription || "");
          setAnswer(resp.data.response || "");
          setAnswerLang(resp.data.language || "English");
          setSources(resp.data.sources || []);
          setState(resp.data.response ? "answer" : "error");
          setMessage(resp.data.response ? "Answer ready." : "Sorry, I could not understand the voice. Please try again.");
        } catch (err) {
          console.error("Voice request failed:", err);
          setState("error");
          setMessage("Could not connect to JanMitra AI. Is the backend running?");
        } finally {
          setBusy(false);
        }
      };
      recorder.start();
      recorderRef.current = recorder;
      setRecording(true);
      setState("listening");
      setMessage("Listening… speak your question, then tap the square to stop.");
      setTranscription("");
      setAnswer("");
      setSources([]);
    } catch (err) {
      console.error("Microphone error:", err);
      setState("error");
      setMessage("Microphone access denied. Allow microphone access in your browser.");
    }
  };

  const stopRecording = () => {
    if (recorderRef.current && recorderRef.current.state !== "inactive") recorderRef.current.stop();
    setRecording(false);
  };

  const ttsTag = TTS_LANG[answerLang] || "en-US";
  const ttsPrefix = ttsTag.split("-")[0].toLowerCase();
  const matchingVoice = voices.find(
    (v) => v.lang.toLowerCase() === ttsTag.toLowerCase()
  ) || voices.find((v) => v.lang.toLowerCase().startsWith(ttsPrefix));
  const voiceChecked = voices.length > 0;

  const speakAnswer = async () => {
    if (!answer) return;

    // Preferred: backend TTS always speaks in the correct language, even
    // when the browser has no voice pack for Hindi/Kannada/Tamil/Telugu.
    setSpeaking(true);
    setMessage(`Preparing ${answerLang} speech...`);
    try {
      const form = new FormData();
      form.append("text", answer);
      form.append("language", answerLang);
      const resp = await fetch(`${API_URL}/speak`, { method: "POST", body: form });
      if (!resp.ok) throw new Error("TTS unavailable");
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.onended = () => {
        setSpeaking(false);
        setMessage("Answer ready. Tap again to listen once more.");
        URL.revokeObjectURL(url);
      };
      audio.onerror = () => {
        setSpeaking(false);
        setMessage("Could not play the spoken answer.");
        URL.revokeObjectURL(url);
      };
      setMessage(`Reading the answer aloud in ${answerLang}...`);
      await audio.play();
      return;
    } catch (err) {
      console.error("Backend TTS failed, falling back to browser voice:", err);
    }

    // Fallback: browser speech synthesis (works if a matching voice exists).
    if (!("speechSynthesis" in window)) {
      setSpeaking(false);
      setMessage("Read aloud is not supported in this browser.");
      return;
    }
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(answer);
    if (matchingVoice) {
      u.voice = matchingVoice;
      u.lang = matchingVoice.lang;
    } else {
      u.lang = ttsTag;
    }
    u.rate = 0.95;
    u.onstart = () => { setSpeaking(true); setMessage(`Reading the answer aloud in ${answerLang}...`); };
    u.onend = () => { setSpeaking(false); setMessage("Answer ready. Tap again to listen once more."); };
    u.onerror = () => { setSpeaking(false); setMessage(`Could not read the answer aloud in ${answerLang} in this browser.`); };
    window.speechSynthesis.speak(u);
  };

  const stateIcon = {
    ready: <Mic size={30} />,
    listening: <Square size={26} />,
    processing: <Loader size={30} className="spin" />,
    answer: <CheckCircle2 size={30} />,
    error: <AlertCircle size={30} />,
  }[state];

  return (
    <div className="page voice-page">
      <header className="page-header mobile-header">
        <button className="icon-btn menu-btn" onClick={onOpenMenu} aria-label="Open menu"><Menu size={20} /></button>
        <div><h2>Voice Assistant</h2><p>Speak your query and get instant answers.</p></div>
      </header>

      <section className="voice-card">
        <div className="voice-intro">
          <span className="voice-kicker">🎙️ VOICE ASSISTANT</span>
          <h2>Speak your question.<br />Get a clear answer.</h2>
          <p>Ask about any of the four schemes in Hindi, Tamil, Telugu, Kannada or English. Your voice is transcribed with Whisper, then answered using JanMitra AI's document-based knowledge.</p>
          <label className="voice-language">
            <span>🌐 Answer language</span>
            <select value={language} onChange={(e) => onLanguageChange(e.target.value)} disabled={recording || busy}>
              {languages.map((l) => <option key={l.code} value={l.code}>{l.native}</option>)}
            </select>
          </label>
          <p className="voice-hint">💡 Select your language for the most reliable answer.</p>
        </div>

        <div className="voice-interaction">
          <div className={`mic-rings ${recording ? "mic-rings-active" : ""}`}>
            <span /><span /><span />
          </div>
          <button
            className={`mic-button mic-${state}`}
            onClick={recording ? stopRecording : startRecording}
            disabled={busy}
            aria-label={recording ? "Stop recording" : "Start recording"}
          >
            {stateIcon}
          </button>
          <div className={`voice-status status-${state}`} role="status">
            <strong>{state === "ready" ? "Ready" : state === "listening" ? "Listening" : state === "processing" ? "Processing" : state === "answer" ? "Answer Ready" : "Error"}</strong>
            <span>{message}</span>
          </div>
          <div className="waveform" aria-hidden="true">
            {[14, 26, 38, 20, 44, 30, 16, 36, 22, 42, 18, 28].map((h, i) => (
              <i key={i} style={{ height: h, animationDelay: `${i * 0.08}s` }} />
            ))}
          </div>
        </div>
      </section>

      {transcription && (
        <section className="voice-result">
          <div className="result-block">
            <h3>🗣️ Recognised question</h3>
            <p className="transcript">{transcription}</p>
          </div>
          <div className="result-block answer-block">
            <h3>🤖 JanMitra AI answer</h3>
            <p>{answer}</p>
            {sources.length > 0 && (
              <div className="result-sources">
                {sources.map((s, i) => (
                  <span key={i}>{typeof s === "string" ? s : `${s.source} · p.${s.page}`}</span>
                ))}
              </div>
            )}
            {"speechSynthesis" in window && answer && (
              <div className="tts-block">
                <button className="btn btn-secondary" onClick={speakAnswer} disabled={speaking}>
                  <Volume2 size={16} /> {speaking ? "Speaking..." : "Read Answer Aloud"}
                </button>
                <small role="status">
                  Spoken in {answerLang} using JanMitra AI's speech service.
                </small>
              </div>
            )}
          </div>
        </section>
      )}
      <div className="trust-note">Voice transcription is handled by Whisper. Answers are grounded in the official scheme PDFs, not generated from general knowledge alone.</div>
    </div>
  );
}

export { VoiceAssistant };
