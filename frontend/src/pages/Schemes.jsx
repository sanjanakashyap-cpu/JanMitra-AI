import { useState } from "react";
import {
  Search, ArrowLeft, ArrowRight, FileText, ShieldCheck,
  ClipboardList, Wallet, BookOpen, HelpCircle, Menu,
  Sprout, HeartPulse, Flame, House,
} from "lucide-react";

const schemeIcons = { farmer: Sprout, health: HeartPulse, cylinder: Flame, house: House };
import { schemes, schemeById } from "../data/schemes";

const tabIcons = {
  objectives: SparkleIcon,
  eligibility: ShieldCheck,
  benefits: Wallet,
  documents: ClipboardList,
  application: FileText,
  faqs: HelpCircle,
};

function SparkleIcon(props) {
  return <BookOpen {...props} />;
}

export default function Schemes({ selectedId, onOpenScheme, onAsk, onNavigate, onOpenMenu }) {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All Schemes");
  const [tab, setTab] = useState("objectives");
  const scheme = selectedId ? schemeById[selectedId] : null;

  const filtered = schemes.filter((s) => {
    const matchQuery = `${s.short} ${s.full} ${s.tagline}`.toLowerCase().includes(query.toLowerCase());
    const matchCategory = category === "All Schemes" || s.id === category || category === "All Schemes";
    return matchQuery && matchCategory;
  });

  if (scheme) {
    const activeItems = scheme.sections.find((x) => x.key === tab)?.items || [];
    const faqs = scheme.faqs || [];
    const tabs = [...scheme.sections.map((s) => ({ key: s.key, label: s.label })), { key: "faqs", label: "FAQs" }];
    return (
      <div className="page schemes-page">
        <header className="page-header mobile-header">
          <button className="icon-btn menu-btn" onClick={onOpenMenu} aria-label="Open menu"><Menu size={20} /></button>
          <div><h2>Scheme Details</h2><p>{scheme.full}</p></div>
        </header>

        <button className="back-link" onClick={() => onOpenScheme(null)}><ArrowLeft size={16} /> Back to Schemes</button>

        <section className={`detail-hero tint-${scheme.tint}`}>
          <div className="detail-hero-art">
            <img src={scheme.image} alt={scheme.short} className="scheme-photo" />
          </div>
          <div>
            <span className="eyebrow">{scheme.ministry}</span>
            <h2>{scheme.short}</h2>
            <p>{scheme.full}</p>
            <p className="detail-tagline">{scheme.tagline}</p>
          </div>
          <button className="btn btn-primary" onClick={() => onAsk(`What is ${scheme.short}?`)}>Ask JanMitra AI <ArrowRight size={16} /></button>
        </section>

        <div className="detail-tabs" role="tablist">
          {tabs.map((t) => (
            <button
              key={t.key}
              role="tab"
              aria-selected={tab === t.key}
              className={tab === t.key ? "tab-active" : ""}
              onClick={() => setTab(t.key)}
            >
              {t.label}
            </button>
          ))}
        </div>

        <section className="detail-content">
          <div className="detail-list">
            <h3>{tabs.find((t) => t.key === tab)?.label}</h3>
            {tab === "faqs" ? (
              faqs.map((f, i) => (
                <details key={i} className="faq-item">
                  <summary>{f.q}</summary>
                  <p>{f.a}</p>
                </details>
              ))
            ) : (
              <ul className="fact-list">
                {activeItems.map((item, i) => <li key={i}>{item}</li>)}
              </ul>
            )}
          </div>
          <aside className="detail-aside">
            <div className="source-card">
              <FileText size={20} />
              <strong>Official source</strong>
              <p>Every fact above is taken from <b>{scheme.source}</b>, included in this project's knowledge base.</p>
            </div>
          </aside>
        </section>
      </div>
    );
  }

  return (
    <div className="page schemes-page">
      <header className="page-header mobile-header">
        <button className="icon-btn menu-btn" onClick={onOpenMenu} aria-label="Open menu"><Menu size={20} /></button>
        <div><h2>Government Schemes</h2><p>Explore schemes, understand eligibility and explore benefits.</p></div>
      </header>

      <section className="catalogue-head">
        <div>
          <h3>Explore Government Welfare Schemes</h3>
          <p>Discover schemes, understand eligibility and explore benefits.</p>
        </div>
        <div className="catalogue-controls">
          <label className="search-field">
            <Search size={17} />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search for a scheme..." aria-label="Search schemes" />
          </label>
          <select value={category} onChange={(e) => setCategory(e.target.value)} aria-label="Filter schemes">
            <option>All Schemes</option>
            {schemes.map((s) => <option key={s.id} value={s.id}>{s.short}</option>)}
          </select>
        </div>
      </section>

      {filtered.length === 0 ? (
        <div className="empty-state">No schemes match your search. Try another term.</div>
      ) : (
        <div className="scheme-grid catalogue-grid">
          {filtered.map((s) => {
            return (
              <button className={`scheme-card tint-${s.tint}`} key={s.id} onClick={() => { setTab("objectives"); onOpenScheme(s.id); }}>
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
      )}

      <div className="trust-note">Content is drawn from the official scheme documents in this project. JanMitra AI is not an official government portal.</div>
    </div>
  );
}
