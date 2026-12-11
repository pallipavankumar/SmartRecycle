import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Box,
  Info,
  Leaf,
  TrendingDown,
  Repeat2,
  Recycle,
  Check,
  Sparkles,
  MessageCircle,
  ScanLine,
  ArrowLeft,
  Download,
  Rotate3d,
  GraduationCap,
  ArrowRight,
} from "lucide-react";
import {
  getCategory,
  categories,
  principles,
  saveLesson,
  getLearningProgress,
} from "../data/learning";
import { CategoryBadge } from "./LearningUI";
import ModelViewer from "./ModelViewer";
import DiscoveryThumbnail from "./DiscoveryThumbnail";
import SectionMenu from "./SectionMenu";
import { apiRequest } from "../utils/apiConfig";
import WasteClassification from "./WasteClassification";
import {
  getWasteClassification,
  biodegradabilityLabels,
  recoveryLabels,
} from "../data/wasteTypes";

const sections = [
  {
    id: "overview",
    label: "Overview",
    description: "Materials and visible clues",
    icon: Info,
  },
  {
    id: "waste",
    label: "Waste type",
    description: "Breakdown and collection guidance",
    icon: Leaf,
  },
  {
    id: "actions",
    label: "The 3 Rs",
    description: "Reduce, reuse and recycle",
    icon: Recycle,
  },
  {
    id: "model",
    label: "3D / AR",
    description: "Explore your generated model",
    icon: Box,
  },
  {
    id: "practice",
    label: "Practice",
    description: "Check what you learned",
    icon: GraduationCap,
  },
];

export default function ItemLesson({ model, onViewAR }) {
  const navigate = useNavigate();
  const category = getCategory(model.category);
  const wasteType = getWasteClassification(model);
  const [active, setActive] = useState("overview");
  const [tab, setTab] = useState("recycle");
  const [tips, setTips] = useState(null);
  const [loading, setLoading] = useState(false);
  const [tipError, setTipError] = useState("");
  const [answer, setAnswer] = useState(null);
  const [reviewed, setReviewed] = useState(
    getLearningProgress().lessons.includes(category.id)
  );
  const controller = useRef(null);
  const panel = useRef(null);
  const tabButtons = useRef([]);
  useEffect(() => () => controller.current?.abort(), []);
  const selectSection = (id, focusPanel = false) => {
    setActive(id);
    window.scrollTo({ top: 0, behavior: "instant" });
    if (focusPanel)
      requestAnimationFrame(() =>
        panel.current?.focus({ preventScroll: true })
      );
  };
  const navigateTabs = (event, index) => {
    let next;
    if (event.key === "ArrowRight") next = (index + 1) % sections.length;
    else if (event.key === "ArrowLeft")
      next = (index + sections.length - 1) % sections.length;
    else if (event.key === "Home") next = 0;
    else if (event.key === "End") next = sections.length - 1;
    else return;
    event.preventDefault();
    selectSection(sections[next].id);
    tabButtons.current[next]?.focus();
  };
  const askAboutItem = () =>
    navigate("/ai", {
      state: {
        objectContext: `Item: ${model.objectName}. Materials: ${(
          model.materials || []
        ).join(", ")}. Category: ${model.category}. Waste type: ${
          biodegradabilityLabels[wasteType.biodegradability]
        }. Recovery: ${recoveryLabels[wasteType.recovery]}. Special handling: ${
          wasteType.special_handling.join(", ") || "not confirmed"
        }. Sorting: ${(model.sortingAdvice || "").slice(0, 300)}`.slice(
          0,
          1000
        ),
      },
    });
  const getTips = async () => {
    setLoading(true);
    setTipError("");
    const request = new AbortController();
    controller.current = request;
    try {
      setTips(
        await apiRequest("/api/tips", {
          body: { objectName: model.objectName },
          timeout: 400000,
          signal: request.signal,
        })
      );
    } catch (failure) {
      if (failure.name !== "AbortError")
        setTipError(
          "An item-specific idea is unavailable. The material guide is still available below."
        );
    } finally {
      if (!request.signal.aborted) setLoading(false);
    }
  };
  const Icon = { reduce: TrendingDown, reuse: Repeat2, recycle: Recycle }[tab];
  const alternatives = categories.filter(
    (value) => value.id !== "Unknown" && value.id !== category.id
  );
  const options = [alternatives[0].id, category.id, alternatives[2].id];
  const action =
    tab === "recycle" ? category.recycle : tips?.[tab] || category[tab];

  return (
    <div className="page-content item-workspace">
      <button className="back-link" onClick={() => navigate("/notebook")}>
        <ArrowLeft size={17} /> Notebook
      </button>
      <header className="item-context">
        <DiscoveryThumbnail model={model} />
        <div>
          <span className="eyebrow">YOUR DISCOVERY</span>
          <h1>{model.objectName.replace(/_/g, " ")}</h1>
          <CategoryBadge category={model.category} />
        </div>
      </header>
      <nav
        className="lesson-section-tabs"
        role="tablist"
        aria-label="Explore this item"
      >
        {sections.map(({ id, label, icon: SectionIcon }, index) => (
          <button
            key={id}
            id={`item-tab-${id}`}
            ref={(element) => {
              tabButtons.current[index] = element;
            }}
            role="tab"
            aria-selected={active === id}
            aria-controls="item-section-panel"
            tabIndex={active === id ? 0 : -1}
            className={active === id ? "active" : ""}
            onClick={() => selectSection(id)}
            onKeyDown={(event) => navigateTabs(event, index)}
          >
            <SectionIcon size={19} />
            <span>{label}</span>
          </button>
        ))}
      </nav>
      <div
        ref={panel}
        id="item-section-panel"
        className="item-section-panel"
        role="tabpanel"
        aria-labelledby={`item-tab-${active}`}
        tabIndex={0}
      >
        {active === "overview" && (
          <>
            {(model.identificationConfidence === "medium" ||
              model.needsAnotherView) && (
              <div className="notice">
                <Info size={17} />
                <span>
                  This identification is tentative. Check the clues or add
                  another view.
                </span>
              </div>
            )}
            <section className="card identification-card">
              <span className="eyebrow">OVERVIEW</span>
              <h2>What’s it made of?</h2>
              <p>{model.categoryReason || category.description}</p>
              <div className="material-tags">
                {(model.materials || []).map((material, index) => (
                  <span key={index}>{material}</span>
                ))}
              </div>
              <details className="result-evidence">
                <summary>Clues and uncertainties</summary>
                {model.visualEvidence?.length > 0 && (
                  <ul>
                    {model.visualEvidence.map((clue, index) => (
                      <li key={index}>{clue}</li>
                    ))}
                  </ul>
                )}
                {model.alternativeIdentifications?.length > 0 && (
                  <p className="text-muted">
                    Other possibilities:{" "}
                    {model.alternativeIdentifications.join(", ")}. These are not
                    confirmed identifications.
                  </p>
                )}
                {model.uncertainty && (
                  <p className="text-muted">
                    What the photo cannot confirm: {model.uncertainty}
                  </p>
                )}
                <p className="text-muted">
                  This is an AI suggestion. Ask a teacher when you are unsure.
                </p>
              </details>
              <details className="result-evidence">
                <summary>Full object description</summary>
                <p>{model.description}</p>
              </details>
              <button
                className="text-button"
                onClick={() => navigate(`/explore?category=${category.id}`)}
              >
                Open the material guide <ArrowRight size={15} />
              </button>
            </section>
            <div className="section-forward-actions">
              <button
                className="btn-primary"
                onClick={() => selectSection("waste", true)}
              >
                See waste type <ArrowRight size={17} />
              </button>
              <button
                className="btn-secondary"
                onClick={() => selectSection("model", true)}
              >
                <Box size={17} /> View 3D
              </button>
            </div>
          </>
        )}
        {active === "waste" && (
          <>
            <WasteClassification model={model} numbered={false} />
            <button
              className="btn-primary wide"
              onClick={() => selectSection("actions", true)}
            >
              Explore the 3 Rs <ArrowRight size={17} />
            </button>
          </>
        )}
        {active === "actions" && (
          <>
            <div className="section-pane-heading">
              <span className="eyebrow">SMALL ACTIONS, BETTER HABITS</span>
              <h2>The 3 Rs</h2>
              <p>Choose one action to learn about.</p>
            </div>
            <div
              className="tabs three-r-tabs"
              role="tablist"
              aria-label="Reduce reuse recycle choices"
            >
              {Object.keys(principles).map((key) => (
                <button
                  key={key}
                  role="tab"
                  aria-selected={tab === key}
                  className={tab === key ? "active" : ""}
                  onClick={() => setTab(key)}
                >
                  {principles[key].title}
                </button>
              ))}
            </div>
            <section className="card action-lesson">
              <span
                className="step-icon"
                style={{ background: principles[tab].color }}
              >
                <Icon size={20} />
              </span>
              <h2>
                {tab === "recycle"
                  ? "Choose the right collection route."
                  : principles[tab].subtitle}
              </h2>
              <p>
                {tab === "recycle" && wasteType.assessed
                  ? wasteType.disposal_advice
                  : action}
              </p>
              {tab !== "recycle" && !tips && (
                <button
                  className="text-button"
                  disabled={loading}
                  onClick={getTips}
                >
                  <Sparkles size={14} />
                  {loading ? "Finding an idea…" : "Get an idea for this item"}
                </button>
              )}
              {tipError && (
                <p className="text-muted" role="status">
                  {tipError}
                </p>
              )}
              {tab === "recycle" && model.sortingAdvice && (
                <details className="result-evidence">
                  <summary>More sorting guidance</summary>
                  <p>{model.sortingAdvice}</p>
                  <p>
                    Check this AI suggestion with a teacher or local collector.
                  </p>
                </details>
              )}
            </section>
            <div className="notice">
              <Info size={17} />
              <span>
                {tab === "recycle"
                  ? "Follow your school or local collector’s rules. Bin colours and category labels do not guarantee acceptance."
                  : category.watch}
              </span>
            </div>
          </>
        )}
        {active === "model" && (
          <>
            <div className="section-pane-heading">
              <span className="eyebrow">YOUR GENERATED MODEL</span>
              <h2>Explore in 3D.</h2>
            </div>
            <div className="lesson-viewer">
              <ModelViewer url={model.modelUrl} compact />
              <p className="viewer-caption">
                Drag to turn · Pinch to zoom · AI shape approximation
              </p>
            </div>
            <button className="btn-primary wide" onClick={onViewAR}>
              <Rotate3d size={19} /> Open full-screen 3D / AR
            </button>
            <a
              className="text-button"
              href={model.modelUrl}
              download={`${model.modelId}.glb`}
            >
              <Download size={16} /> Download 3D model
            </a>
          </>
        )}
        {active === "practice" && (
          <>
            <section className="card micro-quiz">
              <span className="eyebrow">A QUICK CHECK</span>
              <h2>What did you discover?</h2>
              {category.id !== "Unknown" ? (
                <>
                  <p>
                    According to this scan, which material category was
                    identified?
                  </p>
                  <div className="quiz-options">
                    {options.map((option) => (
                      <button
                        key={option}
                        className={`quiz-option ${
                          answer !== null && option === category.id
                            ? "correct"
                            : answer === option
                            ? "incorrect"
                            : ""
                        }`}
                        disabled={answer !== null}
                        onClick={() => setAnswer(option)}
                      >
                        {getCategory(option).name}
                        {answer !== null && option === category.id && (
                          <Check size={15} />
                        )}
                      </button>
                    ))}
                  </div>
                  {answer !== null && (
                    <div className="quiz-feedback" role="status">
                      <strong>
                        {answer === category.id
                          ? "You remembered it!"
                          : `The scan suggested ${category.name.toLowerCase()}.`}
                      </strong>
                      <p>
                        Use the material clues and ask a teacher if the
                        suggestion seems uncertain.
                      </p>
                    </div>
                  )}
                </>
              ) : (
                <p>
                  This item has not been confidently identified. Try another
                  view before choosing its category.
                </p>
              )}
              <button
                className="btn-primary wide lesson-review-button"
                disabled={reviewed || category.id === "Unknown"}
                onClick={() => {
                  saveLesson(category.id);
                  setReviewed(true);
                }}
              >
                <Check size={17} />
                {reviewed ? "Lesson reviewed" : "Mark lesson as reviewed"}
              </button>
            </section>
            <button
              className="text-button"
              onClick={() => navigate("/learn?lesson=waste-types")}
            >
              Practise more waste types <ArrowRight size={16} />
            </button>
          </>
        )}
      </div>
      <SectionMenu
        sections={sections}
        active={active}
        onSelect={(id) => selectSection(id, true)}
        actions={[
          {
            label: "Ask about this item",
            icon: MessageCircle,
            onClick: askAboutItem,
          },
          {
            label: "Scan another item",
            icon: ScanLine,
            onClick: () => navigate("/scan"),
          },
        ]}
      />
    </div>
  );
}
