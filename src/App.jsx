import { useCallback, useEffect, useState } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  NavLink,
  Link,
  Navigate,
  useLocation,
  useNavigate,
} from "react-router-dom";
import {
  Home,
  Shapes,
  BookOpen,
  NotebookPen,
  Settings,
  MessageCircle,
} from "lucide-react";
import { App as CapacitorApp } from "@capacitor/app";
import { Capacitor } from "@capacitor/core";
import Dashboard from "./pages/Dashboard";
import Explore from "./pages/Explore";
import Learn from "./pages/Learn";
import Profile from "./pages/Profile";
import RecycleAI from "./pages/RecycleAI";
import Notebook from "./pages/Notebook";
import DynamicModelGenerator from "./components/DynamicModelGenerator";
import ItemLesson from "./components/ItemLesson";
import ARScene from "./components/ARScene";
import { getFullAssetUrl } from "./utils/apiConfig";
import recycleAppLogo from "./assets/recycle-app-logo.png";
import WelcomeSplash from "./components/WelcomeSplash";

function Shell() {
  const navigate = useNavigate();
  const location = useLocation();
  const [selected, setSelected] = useState(null);
  const [ar, setAr] = useState(false);
  const captureScreen = location.pathname === "/scan";
  const itemScreen = location.pathname === "/item";
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [location.key]);
  const openItem = (model, fresh = false) => {
    setSelected({
      ...model,
      id: model.modelId,
      modelUrl: getFullAssetUrl(model.modelUrl),
      modelPath: getFullAssetUrl(model.modelUrl),
      material: (model.materials || []).join(", "),
    });
    if (fresh) {
      try {
        const stats = JSON.parse(
          localStorage.getItem("recycle_stats") ||
            '{"totalScans":0,"categories":{},"history":[]}'
        );
        if (!stats.history.some((item) => item.modelId === model.modelId)) {
          stats.totalScans += 1;
          stats.categories[model.category] =
            (stats.categories[model.category] || 0) + 1;
          stats.history.unshift({
            modelId: model.modelId,
            name: model.objectName,
            category: model.category,
            date: new Date().toISOString(),
          });
          stats.history = stats.history.slice(0, 100);
          localStorage.setItem("recycle_stats", JSON.stringify(stats));
        }
      } catch {
        /* Local progress is optional; model storage remains on the server. */
      }
    }
    navigate("/item", { replace: fresh });
  };
  useEffect(() => {
    if (!Capacitor.isNativePlatform()) return;
    let subscription;
    let disposed = false;
    CapacitorApp.addListener("backButton", () => {
      const sectionMenu = document.querySelector(
        "dialog[data-section-menu][open]"
      );
      if (sectionMenu) {
        sectionMenu.close();
        return;
      }
      if (ar) {
        setAr(false);
        return;
      }
      if (location.pathname === "/") CapacitorApp.exitApp();
      else if (location.pathname === "/item")
        navigate("/notebook", { replace: true });
      else navigate(-1);
    }).then((value) => {
      subscription = value;
      if (disposed) value.remove();
    });
    return () => {
      disposed = true;
      subscription?.remove();
    };
  }, [ar, location.pathname, navigate]);
  return (
    <div
      className={`app-container ${captureScreen ? "capture-shell" : ""} ${
        itemScreen ? "item-shell" : ""
      }`}
    >
      <header className="top-bar">
        <Link className="brand" to="/" aria-label="The Recycle App home">
          <span className="brand-mark">
            <img src={recycleAppLogo} alt="" aria-hidden="true" />
          </span>
          <span>
            <strong>The Recycle App</strong>
            <small>LEARN. SORT. MAKE A DIFFERENCE.</small>
          </span>
        </Link>
        <div className="header-actions">
          <Link className="icon-button" to="/ai" aria-label="Ask RecycleAI">
            <MessageCircle size={18} />
          </Link>
          <Link className="icon-button" to="/profile" aria-label="Settings">
            <Settings size={18} />
          </Link>
        </div>
      </header>
      <main className="main-content">
        <Routes>
          <Route path="/" element={<Dashboard onOpen={openItem} />} />
          <Route path="/explore" element={<Explore />} />
          <Route path="/learn" element={<Learn />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/ai" element={<RecycleAI />} />
          <Route path="/notebook" element={<Notebook onOpen={openItem} />} />
          <Route
            path="/scan"
            element={
              <DynamicModelGenerator
                onComplete={(model) => openItem(model, true)}
              />
            }
          />
          <Route path="/generate" element={<Navigate to="/scan" replace />} />
          <Route
            path="/item"
            element={
              selected ? (
                <ItemLesson
                  key={selected.modelId}
                  model={selected}
                  onViewAR={() => setAr(true)}
                />
              ) : (
                <Navigate to="/notebook" replace />
              )
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      {!captureScreen && (
        <nav className="bottom-nav" aria-label="Main navigation">
          {[
            { path: "/", label: "Home", icon: Home },
            { path: "/explore", label: "Materials", icon: Shapes },
            { path: "/learn", label: "Practice", icon: BookOpen },
            { path: "/notebook", label: "Notebook", icon: NotebookPen },
          ].map(({ path, label, icon: Icon }) => (
            <NavLink
              key={path}
              end={path === "/"}
              to={path}
              className={({ isActive }) =>
                `nav-item ${
                  isActive ||
                  (path === "/notebook" && location.pathname === "/item")
                    ? "active"
                    : ""
                }`
              }
            >
              <Icon strokeWidth={1.7} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      )}
      {ar && selected && (
        <ARScene activeMaterial={selected} onClose={() => setAr(false)} />
      )}
    </div>
  );
}
export default function App() {
  const [opening, setOpening] = useState(true);
  const finishOpening = useCallback(() => setOpening(false), []);
  return (
    <BrowserRouter>
      {opening ? <WelcomeSplash onComplete={finishOpening} /> : <Shell />}
    </BrowserRouter>
  );
}
