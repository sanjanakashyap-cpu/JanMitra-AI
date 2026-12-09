import {
  MessageCircle, Mic, Languages, Sparkles, ArrowRight, Menu,
  Sprout, HeartPulse, Flame, House,
} from "lucide-react";

const schemeIcons = { farmer: Sprout, health: HeartPulse, cylinder: Flame, house: House };
import { ParliamentArt, RobotLaptop, MicWave } from "../components/Illustrations";
import { schemes } from "../data/schemes";

const features = [
  { icon: MessageCircle, title: "Ask in Natural Language", text: "Ask just like you would ask a person." },
  { icon: Mic, title: "Voice-Based Support", text: "Speak your question, get a written answer." },
  { icon: Languages, title: "Multi-language Support", text: "Hindi, Tamil, Telugu, Kannada & English." },
  { icon: Sparkles, title: "Relevant AI Answers", text: "Grounded in official scheme documents." },
];

export default function Home({ onNavigate, onOpenScheme, onOpenMenu }) {
  return (
    <div className="page home-page">
      <header className="page-header mobile-header">
        <button className="icon-btn menu-btn" onClick={onOpenMenu} aria-label="Open menu"><Menu size={20} /></button>
        <div><h2>Home</h2><p>Welcome to JanMitra AI</p></div>
      </header>

      <section className="hero-card">
        <div className="hero-copy">
          <span className="eyebrow">INTELLIGENT CITIZEN ASSISTANCE</span>
          <h1>Welcome to <span className="green-text">JanMitra</span> <span className="saffron-text">AI</span></h1>
          <p className="hero-subtitle">Your AI-powered guide for Indian Government Welfare Schemes.</p>
          <p className="hero-desc">Ask questions in simple text or voice, in your own language, and get clear answers sourced from official scheme documents.</p>
          <div className="hero-actions">
            <button className="btn btn-primary" onClick={() => onNavigate("chat")}>Start Chat <ArrowRight size={17} /></button>
            <button className="btn btn-secondary" onClick={() => onNavigate("voice")}>Try Voice <Mic size={17} /></button>
          </div>
        </div>
        <div className="hero-art"><ParliamentArt /></div>
      </section>

      <section className="feature-strip" aria-label="Key features">
        {features.map(({ icon: Icon, title, text }) => (
          <div className="feature-strip-item" key={title}>
            <span className="feature-icon"><Icon size={22} strokeWidth={1.8} /></span>
            <span><strong>{title}</strong><small>{text}</small></span>
          </div>
        ))}
      </section>

      <section className="feature-panels">
        <article className="feature-panel panel-chat">
          <div className="feature-panel-art"><RobotLaptop /></div>
          <div className="feature-panel-copy">
            <h3>Chat Assistant</h3>
            <p>Ask questions about government schemes and get instant, easy-to-understand answers with sources.</p>
            <button className="btn btn-primary" onClick={() => onNavigate("chat")}>Start Chat <ArrowRight size={16} /></button>
          </div>
        </article>
        <article className="feature-panel panel-voice">
          <div className="feature-panel-art"><MicWave /></div>
          <div className="feature-panel-copy">
            <h3>Voice Assistant</h3>
            <p>Speak your questions and receive AI-powered answers in your preferred language.</p>
            <button className="btn btn-primary" onClick={() => onNavigate("voice")}>Try Voice <ArrowRight size={16} /></button>
          </div>
        </article>
      </section>

      <section className="schemes-preview">
        <div className="section-heading">
          <div><span className="section-mark" /><h3>Popular Government Schemes</h3></div>
          <button className="text-link" onClick={() => onNavigate("schemes")}>View All Schemes <ArrowRight size={16} /></button>
        </div>
        <div className="scheme-grid">
          {schemes.map((s) => {
            return (
              <button className={`scheme-card tint-${s.tint}`} key={s.id} onClick={() => onOpenScheme(s.id)}>
                <span className="scheme-card-icon">
                  {(() => { const Icon = schemeIcons[s.icon]; return Icon ? <Icon size={16} /> : null; })()}
                </span>
                <div className="scheme-card-art">
                  <img src={s.image} alt={s.short} className="scheme-photo" />
                </div>
                <div className="scheme-card-body">
                  <h4>{s.short}</h4>
                  <p>{s.tagline}</p>
                  <span className="scheme-card-btn">View Details <ArrowRight size={15} /></span>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      <div className="trust-note">
        JanMitra AI is an independent academic project.
      </div>
    </div>
  );
}
