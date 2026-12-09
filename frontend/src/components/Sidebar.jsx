import {
  Home, MessageCircle, Landmark, Mic, Info, X,
} from "lucide-react";
import { LogoMark, CitizensArt } from "./Illustrations";

const items = [
  { id: "home", label: "Home", icon: Home },
  { id: "chat", label: "Chat Assistant", icon: MessageCircle },
  { id: "schemes", label: "Government Schemes", icon: Landmark },
  { id: "voice", label: "Voice Assistant", icon: Mic },
  { id: "about", label: "About JanMitra", icon: Info },
];

export default function Sidebar({ page, onNavigate, mobileOpen, onClose }) {
  return (
    <>
      {mobileOpen && <div className="sidebar-overlay" onClick={onClose} aria-hidden="true" />}
      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`} aria-label="Main navigation">
        <div className="sidebar-brand">
          <LogoMark size={52} />
          <div>
            <div className="brand-name">JanMitra <span>AI</span></div>
            <div className="brand-tagline">Intelligent Citizen Assistance</div>
          </div>
          <button className="sidebar-close" onClick={onClose} aria-label="Close menu">
            <X size={20} />
          </button>
        </div>

        <nav className="sidebar-nav">
          {items.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`nav-item ${page === id ? "nav-item-active" : ""}`}
              onClick={() => { onNavigate(id); onClose(); }}
              aria-current={page === id ? "page" : undefined}
            >
              <Icon size={19} strokeWidth={1.9} />
              <span>{label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-foot">
          <CitizensArt />
          <p className="sidebar-note">An independent academic project</p>
        </div>
      </aside>
    </>
  );
}
