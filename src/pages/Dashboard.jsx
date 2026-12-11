import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ScanLine,
  ArrowRight,
  TrendingDown,
  Repeat2,
  Recycle,
  BookOpen,
  ChevronRight,
  Leaf,
} from "lucide-react";
import { CategoryBadge, SectionTitle } from "../components/LearningUI";
import { categories, getLearningProgress, principles } from "../data/learning";
import DiscoveryThumbnail from "../components/DiscoveryThumbnail";
import { apiRequest } from "../utils/apiConfig";

function ScanIllustration() {
  return (
    <div className="scan-art" aria-hidden="true">
      <svg viewBox="0 0 180 225" fill="none">
        <ellipse
          cx="101"
          cy="206"
          rx="67"
          ry="10"
          fill="#b6c7a4"
          opacity=".36"
        />
        <path d="M65 81 122 66 159 83 103 99Z" fill="#f4c48d" />
        <path d="m65 81 38 18v70l-38-18Z" fill="#e7ab6b" />
        <path d="m103 99 56-16v70l-56 16Z" fill="#d99456" />
        <path d="m91 75 38 17v26l-15 4V98L76 80Z" fill="#ffe0af" />
        <path d="m127 130 12-3v13l-12 3Z" fill="#bb7945" opacity=".6" />
        <path
          d="M49 120v-13h20v13l8 10v61c0 8-8 12-18 12s-18-4-18-12v-61Z"
          fill="#85ac8b"
        />
        <path d="M49 119h20" stroke="#648d6d" strokeWidth="3" />
        <rect x="48" y="102" width="22" height="8" rx="3" fill="#366d50" />
        <path d="M42 150h34v25H42Z" fill="#f0f1dc" />
        <path
          d="M52 155h15m-15 5h10m-10 5h15"
          stroke="#aab99b"
          strokeWidth="2"
        />
        <path d="M126 176c-8-17 9-30 24-26 3 17-8 31-24 26Z" fill="#4e8456" />
        <path d="m126 176 20-22" stroke="#96b68c" strokeWidth="1.8" />
        <path d="M111 176c-12-1-22-13-18-24 13-2 22 11 18 24Z" fill="#79a170" />
        <path d="m111 176-12-18m12 18v22" stroke="#547a4e" strokeWidth="2" />
        <path
          d="M27 55V38h17m105 0h17v17M27 184v17h17m122-17v17h-17"
          stroke="#416e45"
          strokeWidth="2"
          strokeLinecap="round"
          opacity=".55"
        />
        <circle cx="143" cy="33" r="13" fill="#fff" />
        <path
          d="m137 33 4 4 7-8"
          stroke="#537c49"
          strokeWidth="2"
          strokeLinecap="round"
        />
      </svg>
    </div>
  );
}
export default function Dashboard({ onOpen }) {
  const navigate = useNavigate();
  const name = localStorage.getItem("student_name")?.trim() || "Pavan";
  const [recent, setRecent] = useState([]);
  const [recentState, setRecentState] = useState("loading");
  const progress = getLearningProgress();
  const nextMaterial = categories.find(
    (category) => !progress.lessons.includes(category.id)
  );
  const lessonPath = nextMaterial
    ? `/explore?category=${nextMaterial.id}`
    : "/explore?view=waste-types";
  useEffect(() => {
    const controller = new AbortController();
    apiRequest("/api/models?limit=3", {
      signal: controller.signal,
      timeout: 5000,
    })
      .then((data) => {
        setRecent((data.models || []).slice(0, 3));
        setRecentState("ready");
      })
      .catch(() => {
        if (!controller.signal.aborted) setRecentState("offline");
      });
    return () => controller.abort();
  }, []);
  return (
    <div className="page-content home-page">
      <div className="home-heading">
        <div>
          <span className="eyebrow">YOUR EVERYDAY IMPACT</span>
          <h1>
            Hello {name}
            <span className="heading-dot">.</span>
          </h1>
          <p>Something new to learn. Something better to do.</p>
        </div>
      </div>
      <section className="scan-hero">
        <div className="hero-copy">
          <span className="eyebrow">ONE ITEM. A NEW DISCOVERY.</span>
          <h2>
            A small scan.
            <br />A smarter choice.
          </h2>
          <p>Discover its material, waste type and next step.</p>
        </div>
        <ScanIllustration />
        <button
          className="btn-primary hero-scan-button"
          onClick={() => navigate("/scan")}
        >
          <ScanLine size={20} /> Scan an item <ArrowRight size={18} />
        </button>
      </section>
      <SectionTitle
        title="Continue learning"
        action="All guides"
        onAction={() => navigate("/explore")}
      />
      <button className="continue-card" onClick={() => navigate(lessonPath)}>
        <span className="continue-icon">
          <BookOpen size={24} strokeWidth={1.7} />
        </span>
        <span className="continue-copy">
          <small>YOUR NEXT SHORT LESSON</small>
          <strong>
            {nextMaterial
              ? `Get to know ${nextMaterial.name.toLowerCase()}`
              : "Beyond the material"}
          </strong>
          <span>
            {nextMaterial
              ? "Clues, examples and a better way to sort."
              : "Biodegradable, recyclable and more."}
          </span>
        </span>
        <ChevronRight size={20} />
      </button>
      <button
        className="waste-guide-shortcut"
        onClick={() => navigate("/explore?view=waste-types")}
      >
        <Leaf size={18} /> Biodegradable or recyclable? Learn the difference.{" "}
        <ArrowRight size={16} />
      </button>
      <SectionTitle title="Small habits, big difference" />
      <div className="principles-grid compact-principles">
        {Object.entries(principles).map(([key, value], index) => {
          const Icon = [TrendingDown, Repeat2, Recycle][index];
          return (
            <button
              className="principle-tile"
              key={key}
              style={{ background: value.color }}
              onClick={() => navigate(`/learn?lesson=${key}`)}
            >
              <Icon size={22} strokeWidth={1.7} />
              <strong>{value.title}</strong>
            </button>
          );
        })}
      </div>
      <SectionTitle
        title="Recent discoveries"
        action="Notebook"
        onAction={() => navigate("/notebook")}
      />
      {recent.length ? (
        <div className="recent-discoveries">
          {recent.map((model) => (
            <button
              className="recent-discovery"
              key={model.modelId}
              onClick={() => onOpen(model)}
            >
              <DiscoveryThumbnail model={model} />
              <span>
                <strong>{model.objectName.replace(/_/g, " ")}</strong>
                <CategoryBadge category={model.category} />
              </span>
              <ChevronRight size={18} />
            </button>
          ))}
        </div>
      ) : (
        <div className="home-empty-discoveries">
          <ScanLine size={22} />
          <p>
            {recentState === "loading"
              ? "Opening your discoveries…"
              : recentState === "offline"
              ? "Your saved items are in your notebook."
              : "Your discoveries will find a home here."}
            <br />
            <span>
              {recentState === "offline"
                ? "Connect to your PC to revisit them."
                : "Start with an item around you."}
            </span>
          </p>
        </div>
      )}
    </div>
  );
}
