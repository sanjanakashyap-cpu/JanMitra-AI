import { useState } from "react";
import { Globe, Menu } from "lucide-react";
import Sidebar from "./components/Sidebar";
import Home from "./pages/Home";
import Chat from "./pages/Chat";
import Schemes from "./pages/Schemes";
import VoiceAssistant from "./VoiceAssistant";
import About from "./pages/About";
import "./App.css";

const languages = [
  ["auto", "Auto Detect"],
  ["en", "English"],
  ["hi", "हिंदी"],
  ["ta", "தமிழ்"],
  ["te", "తెలుగు"],
  ["kn", "ಕನ್ನಡ"],
];

const titles = {
  home: ["Home", "Welcome to JanMitra AI"],
  chat: ["Chat Assistant", "Ask about government welfare schemes"],
  schemes: ["Government Schemes", "Explore schemes and their details"],
  voice: ["Voice Assistant", "Speak your query and get instant answers"],
  about: ["About JanMitra", "The project, its purpose and unique value"],
};

export default function App() {
  const [page, setPage] = useState("home");
  const [schemeId, setSchemeId] = useState(null);
  const [language, setLanguage] = useState("auto");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [prefill, setPrefill] = useState("");

  const navigate = (next) => {
    setPage(next);
    if (next !== "schemes") setSchemeId(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };
  const openScheme = (id) => {
    setPage("schemes");
    setSchemeId(id);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };
  const ask = (question) => {
    setPrefill(question);
    setPage("chat");
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <div className="app-shell">
      <Sidebar
        page={page}
        onNavigate={navigate}
        mobileOpen={mobileOpen}
        onClose={() => setMobileOpen(false)}
      />
      <div className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button className="icon-btn menu-btn" onClick={() => setMobileOpen(true)} aria-label="Open menu"><Menu size={20} /></button>
            <div>
              <strong>{titles[page][0]}</strong>
              <small>{titles[page][1]}</small>
            </div>
          </div>
          <label className="topbar-language">
            <Globe size={17} />
            <select value={language} onChange={(e) => setLanguage(e.target.value)} aria-label="Response language">
              {languages.map(([code, name]) => <option key={code} value={code}>{name}</option>)}
            </select>
          </label>
        </header>

        <main className="content-area">
          {page === "home" && <Home onNavigate={navigate} onOpenScheme={openScheme} onOpenMenu={() => setMobileOpen(true)} />}
          {page === "chat" && (
            <Chat
              language={language}
              prefill={prefill}
              onPrefillConsumed={() => setPrefill("")}
              onNavigate={navigate}
              onOpenMenu={() => setMobileOpen(true)}
            />
          )}
          {page === "schemes" && (
            <Schemes
              selectedId={schemeId}
              onOpenScheme={openScheme}
              onAsk={ask}
              onNavigate={navigate}
              onOpenMenu={() => setMobileOpen(true)}
            />
          )}
          {page === "voice" && (
            <VoiceAssistant
              language={language}
              onLanguageChange={setLanguage}
              onOpenMenu={() => setMobileOpen(true)}
            />
          )}
          {page === "about" && <About onOpenMenu={() => setMobileOpen(true)} />}
        </main>
      </div>
    </div>
  );
}
