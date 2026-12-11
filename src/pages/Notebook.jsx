import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  NotebookPen,
  ChevronRight,
  Search,
  RefreshCw,
  ScanLine,
  Info,
} from "lucide-react";
import { apiRequest } from "../utils/apiConfig";
import { categories, getCategory, getLearningProgress } from "../data/learning";
import {
  getWasteClassification,
  biodegradabilityLabels,
} from "../data/wasteTypes";
import { PageHeading, CategoryBadge } from "../components/LearningUI";
import DiscoveryThumbnail from "../components/DiscoveryThumbnail";

export default function Notebook({ onOpen }) {
  const navigate = useNavigate();
  const [models, setModels] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("All");
  const progress = getLearningProgress();
  const fetchModels = async (signal) => {
    setLoading(true);
    setError("");
    try {
      const data = await apiRequest("/api/models", { signal });
      setModels(data.models || []);
    } catch (failure) {
      if (failure.name !== "AbortError") setError(failure.message);
    } finally {
      if (!signal?.aborted) setLoading(false);
    }
  };
  useEffect(() => {
    const controller = new AbortController();
    fetchModels(controller.signal);
    return () => controller.abort();
  }, []);
  const filtered = models.filter(
    (model) =>
      (filter === "All" || model.category === filter) &&
      model.objectName.toLowerCase().includes(query.toLowerCase())
  );
  const topics = categories.filter((category) =>
    progress.lessons.includes(category.id)
  ).length;
  return (
    <div className="page-content">
      <PageHeading eyebrow="YOUR LEARNING NOTEBOOK" title="Your discoveries.">
        Every item, a little more understanding.
      </PageHeading>
      <div className="metric-row">
        <div className="metric">
          <strong>{loading ? "—" : models.length}</strong>
          <span>saved items</span>
        </div>
        <div className="metric">
          <strong>
            {topics}
            <span style={{ fontSize: 13 }}>/8</span>
          </strong>
          <span>materials reviewed</span>
        </div>
        <div className="metric">
          <strong>{progress.quizzes.length}</strong>
          <span>quizzes completed</span>
        </div>
      </div>
      <div className="section-title">
        <h2>Your discoveries</h2>
        <button
          className="text-button"
          disabled={loading}
          onClick={() => fetchModels()}
        >
          <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
          Refresh
        </button>
      </div>
      {models.length > 0 && (
        <>
          <label className="search-field">
            <Search size={18} />
            <input
              aria-label="Search saved items"
              placeholder="Find a saved item…"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
          </label>
          <div className="filter-chips" aria-label="Filter saved items">
            {["All", ...new Set(models.map((model) => model.category))].map(
              (category) => (
                <button
                  key={category}
                  className={filter === category ? "active" : ""}
                  onClick={() => setFilter(category)}
                >
                  {category === "All" ? "All" : getCategory(category).name}
                </button>
              )
            )}
          </div>
        </>
      )}
      {error && (
        <div className="notice error" role="alert">
          <Info size={17} />
          <span>{error}</span>
        </div>
      )}
      {loading ? (
        <div className="empty-state">
          <RefreshCw size={25} className="animate-spin" />
          <p>Opening your notebook…</p>
        </div>
      ) : filtered.length ? (
        <div className="notebook-grid">
          {filtered.map((model) => (
            <button
              className="discovery-card"
              key={model.modelId}
              onClick={() => onOpen(model)}
            >
              <DiscoveryThumbnail model={model} large />
              <div className="item-info">
                <h3>{model.objectName.replace(/_/g, " ")}</h3>
                <CategoryBadge category={model.category} />
                {model.wasteClassification && (
                  <small className="notebook-waste-type">
                    {
                      biodegradabilityLabels[
                        getWasteClassification(model).biodegradability
                      ]
                    }
                  </small>
                )}
                <small style={{ display: "block", marginTop: 7 }}>
                  {new Date(model.createdAt).toLocaleDateString(undefined, {
                    day: "numeric",
                    month: "short",
                  })}{" "}
                  · Saved 3D item
                </small>
              </div>
              <span className="discovery-open">
                <ChevronRight size={17} />
              </span>
            </button>
          ))}
        </div>
      ) : (
        <div className="empty-state">
          <NotebookPen size={32} />
          <h2>
            {query || filter !== "All"
              ? "No matching discoveries"
              : "Your next lesson is all around you."}
          </h2>
          <p>
            {query || filter !== "All"
              ? "Try another search or material category."
              : "Scan an everyday item to save its material lesson and generated 3D model here."}
          </p>
          <button className="btn-primary" onClick={() => navigate("/scan")}>
            <ScanLine size={17} />
            Scan an item
          </button>
        </div>
      )}
      {progress.quizzes.length > 0 && (
        <section className="card" style={{ marginTop: 22 }}>
          <span className="eyebrow">
            LATEST PRACTICE ·{" "}
            {progress.quizzes.at(-1).topic === "waste-types"
              ? "WASTE TYPES"
              : "MATERIAL SORTING"}
          </span>
          <h2>
            {progress.quizzes.at(-1).score} of {progress.quizzes.at(-1).total}{" "}
            answers correct
          </h2>
          <p className="text-muted" style={{ marginTop: 8 }}>
            Keep exploring the material guides and practice again when you’re
            ready.
          </p>
          <button className="text-button" onClick={() => navigate("/learn")}>
            Try the sorting quiz
            <ChevronRight size={15} />
          </button>
        </section>
      )}
    </div>
  );
}
