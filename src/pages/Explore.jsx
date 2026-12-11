import { useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import {
  Search,
  ArrowUpRight,
  TrendingDown,
  Repeat2,
  Recycle,
  Info,
  Check,
} from "lucide-react";
import {
  categories,
  getCategory,
  saveLesson,
  getLearningProgress,
} from "../data/learning";
import { PageHeading, MaterialIcon } from "../components/LearningUI";
import WasteTypeGuide from "../components/WasteTypeGuide";

export default function Explore() {
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [reviewed, setReviewed] = useState(getLearningProgress().lessons);
  const id = params.get("category");
  const wasteView = params.get("view") === "waste-types";
  if (id && categories.some((category) => category.id === id)) {
    const category = getCategory(id);
    return (
      <div className="page-content">
        <PageHeading
          eyebrow="MATERIAL GUIDE"
          title={category.name}
          onBack={() => setParams({})}
        >
          Start with the material, then choose an action.
        </PageHeading>
        <section className="card lesson-summary">
          <MaterialIcon category={id} large />
          <h2>How to recognize it</h2>
          <p>{category.description}</p>
          <p style={{ marginTop: 10 }}>{category.clue}</p>
          <div className="examples">
            {category.examples.map((example) => (
              <span key={example}>{example}</span>
            ))}
          </div>
        </section>
        <div className="lesson-list">
          {[
            ["reduce", TrendingDown],
            ["reuse", Repeat2],
            ["recycle", Recycle],
          ].map(([key, Icon]) => (
            <section className="lesson-step" key={key}>
              <span
                className="step-icon"
                style={{
                  background: ["#e5eee1", "#f8ecd9", "#e8edf8"][
                    ["reduce", "reuse", "recycle"].indexOf(key)
                  ],
                }}
              >
                <Icon size={19} strokeWidth={1.8} />
              </span>
              <div>
                <h3>{key[0].toUpperCase() + key.slice(1)}</h3>
                <p>{category[key]}</p>
              </div>
            </section>
          ))}
        </div>
        <div className="notice">
          <Info size={17} />
          <span>{category.watch}</span>
        </div>
        <button
          className="text-button"
          onClick={() => setParams({ view: "waste-types" })}
        >
          Biodegradable, recyclable or special collection?{" "}
          <ArrowUpRight size={16} />
        </button>
        <div className="page-actions">
          <button
            className="btn-primary"
            onClick={() => {
              saveLesson(id);
              setReviewed(getLearningProgress().lessons);
            }}
            disabled={reviewed.includes(id)}
          >
            <Check size={17} />
            {reviewed.includes(id) ? "Lesson reviewed" : "Mark as reviewed"}
          </button>
          <button className="btn-secondary" onClick={() => navigate("/learn")}>
            Try the sorting quiz
          </button>
        </div>
        <p className="source-note">
          These are learning categories. Follow your school or local collector’s
          instructions for disposal. General reference:{" "}
          <a
            href="https://www.epa.gov/recycle/how-do-i-recycle-common-recyclables"
            target="_blank"
            rel="noreferrer"
          >
            EPA recycling basics
          </a>
          .
        </p>
      </div>
    );
  }
  const filtered = categories.filter((category) =>
    `${category.name} ${category.examples.join(" ")}`
      .toLowerCase()
      .includes(query.toLowerCase())
  );
  return (
    <div className="page-content">
      <PageHeading
        eyebrow="KNOW YOUR MATERIALS"
        title="Know what you’re holding."
      >
        Materials, waste types and a better way to sort.
      </PageHeading>
      <div className="tabs" role="tablist" aria-label="Learning guide">
        <button
          role="tab"
          aria-selected={!wasteView}
          className={!wasteView ? "active" : ""}
          onClick={() => setParams({})}
        >
          Materials
        </button>
        <button
          role="tab"
          aria-selected={wasteView}
          className={wasteView ? "active" : ""}
          onClick={() => setParams({ view: "waste-types" })}
        >
          Waste types
        </button>
      </div>
      {wasteView ? (
        <WasteTypeGuide />
      ) : (
        <>
          <label className="search-field">
            <Search size={18} />
            <input
              aria-label="Search materials"
              placeholder="Search a material or item…"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
          </label>
          <div className="category-grid">
            {filtered.map((category) => (
              <button
                className="category-card"
                key={category.id}
                onClick={() => setParams({ category: category.id })}
              >
                <MaterialIcon category={category.id} />
                <ArrowUpRight size={16} className="corner-arrow" />
                <div>
                  <h2>{category.name}</h2>
                  <p style={{ marginTop: 6 }}>{category.clue}</p>
                </div>
                {reviewed.includes(category.id) && (
                  <small style={{ color: "#54805c" }}>✓ Reviewed</small>
                )}
              </button>
            ))}
          </div>
          {!filtered.length && (
            <div className="empty-state">
              <Search size={26} />
              <h2>No materials found</h2>
              <p>Try a material name such as paper or plastic.</p>
              <button className="btn-secondary" onClick={() => setQuery("")}>
                Clear search
              </button>
            </div>
          )}
          <p className="app-footer-note">
            Bin colors vary. Learn the material and check local collection
            rules.
          </p>
        </>
      )}
    </div>
  );
}
