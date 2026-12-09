import {
  FileSearch, MessageCircle, Languages, Mic, Sparkles, Layers,
  AlertTriangle, Lightbulb, CheckCircle2, Menu,
} from "lucide-react";
import { CitizensArt, ArchitectureDiagram } from "../components/Illustrations";

const differentiators = [
  { icon: FileSearch, title: "Document-based AI answers", text: "Retrieves relevant information from the scheme documents in the knowledge base using RAG, rather than relying only on general AI-generated answers." },
  { icon: MessageCircle, title: "WhatsApp accessibility", text: "Citizens can ask scheme questions through WhatsApp without learning a new application." },
  { icon: Languages, title: "Multilingual interaction", text: "Supports Hindi, Tamil, Telugu, Kannada and English so information is accessible in a citizen's own language." },
  { icon: Mic, title: "Voice-based assistance", text: "Spoken questions are transcribed with Whisper. Voice features are labelled according to the implementation that is actually connected." },
  { icon: Sparkles, title: "Simple explanations", text: "Turns relevant scheme passages into conversational, easier-to-understand responses instead of requiring citizens to read long documents." },
  { icon: Layers, title: "Multiple access channels", text: "Brings the web assistant and WhatsApp together through one shared backend service." },
];

const stack = [
  ["React + Vite", "Frontend interface"],
  ["Python + FastAPI", "Backend service"],
  ["LangChain", "RAG orchestration"],
  ["FAISS", "Vector similarity search"],
  ["Hugging Face Embeddings", "Document retrieval"],
  ["FLAN-T5", "Answer generation"],
  ["NLLB-200", "Multilingual translation"],
  ["Whisper", "Speech-to-text"],
  ["Twilio WhatsApp API", "Messaging channel"],
];

export default function About({ onOpenMenu }) {
  return (
    <div className="page about-page">
      <header className="page-header mobile-header">
        <button className="icon-btn menu-btn" onClick={onOpenMenu} aria-label="Open menu"><Menu size={20} /></button>
        <div><h2>About JanMitra</h2><p>The project, its purpose and what makes it different</p></div>
      </header>

      <section className="about-hero">
        <div>
          <span className="eyebrow">ABOUT JANMITRA AI</span>
          <h1>Making Government Welfare Information <span className="green-text">Accessible</span> to Everyone.</h1>
          <p>JanMitra AI is an AI-powered citizen assistance platform that simplifies access to Indian government welfare scheme information. Citizens can ask questions in natural language and receive easy-to-understand answers through a web interface and WhatsApp.</p>
        </div>
        <div className="about-hero-art"><CitizensArt /></div>
      </section>

      <section className="about-two-col">
        <article className="about-card problem-card">
          <span className="about-icon"><AlertTriangle size={20} /></span>
          <h3>The Problem</h3>
          <ul>
            <li>Government scheme information is scattered across multiple sources.</li>
            <li>Citizens struggle to understand eligibility and application procedures.</li>
            <li>Long documents are difficult for people not comfortable with English.</li>
            <li>Finding one relevant answer in lengthy PDFs takes time.</li>
          </ul>
        </article>
        <article className="about-card solution-card">
          <span className="about-icon"><Lightbulb size={20} /></span>
          <h3>Our Solution</h3>
          <p>JanMitra AI provides a conversational platform that uses <b>Retrieval-Augmented Generation (RAG)</b> to retrieve relevant information from government scheme documents and generate understandable responses — delivered through both the website and WhatsApp.</p>
        </article>
      </section>

      <section className="different-section">
        <div className="section-heading"><div><span className="section-mark" /><h3>Why JanMitra AI is Different</h3></div></div>
        <p className="section-intro">The project's contribution is not just another chatbot — it combines document grounding, Indian languages, voice and a channel citizens already use.</p>
        <div className="different-grid">
          {differentiators.map(({ icon: Icon, title, text }, i) => (
            <article className="different-card" key={title}>
              <span className="diff-number">0{i + 1}</span>
              <span className="about-icon"><Icon size={21} /></span>
              <h4>{title}</h4>
              <p>{text}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="about-section">
        <div className="section-heading"><div><span className="section-mark" /><h3>Technology Stack</h3></div></div>
        <p className="section-intro">Only technologies actually integrated in this project are listed.</p>
        <div className="stack-grid">
          {stack.map(([name, role]) => (
            <div className="stack-card" key={name}><strong>{name}</strong><small>{role}</small></div>
          ))}
        </div>
      </section>

      <section className="about-section">
        <div className="section-heading"><div><span className="section-mark" /><h3>System Architecture</h3></div></div>
        <ArchitectureDiagram />
        <p className="diagram-caption">Citizen → Website / WhatsApp → FastAPI → RAG Pipeline → LLM → Response, grounded in official scheme PDFs.</p>
      </section>

      <div className="disclaimer">
        <CheckCircle2 size={18} />
        <p><b>Disclaimer:</b> JanMitra AI is an independent academic project developed to improve access to government welfare scheme information. It is <b>not</b> an official government website or service, and it does not imply government endorsement.</p>
      </div>
    </div>
  );
}
