import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Camera,
  ImagePlus,
  Sun,
  Focus,
  ScanLine,
  X,
  Check,
  RefreshCw,
  Info,
  ArrowRight,
} from "lucide-react";
import {
  apiRequest,
  getBackendBaseUrl,
  requestDynamic3DModel,
  resumePendingModel,
  waitForModel,
} from "../utils/apiConfig";
import { captureImage, prepareUploadedImage } from "../utils/captureImage";
import useDeviceCamera from "../utils/useDeviceCamera";
import { PageHeading, CategoryBadge } from "./LearningUI";
import { getCategory } from "../data/learning";
import WasteClassification from "./WasteClassification";
import {
  getWasteClassification,
  biodegradabilityLabels,
} from "../data/wasteTypes";

const stages = ["analyzing", "coding", "building", "exporting"];
const labels = [
  "Understand the item",
  "Create its shape",
  "Build your 3D item",
  "Save your discovery",
];

export default function DynamicModelGenerator({ onComplete }) {
  const navigate = useNavigate();
  const videoRef = useRef(null);
  const controllerRef = useRef(null);
  const completeRef = useRef(onComplete);
  useEffect(() => {
    completeRef.current = onComplete;
  }, [onComplete]);
  const [busy, setBusy] = useState(false);
  const [image, setImage] = useState(null);
  const [hint, setHint] = useState("");
  const [confirmedElectronics, setConfirmedElectronics] = useState(false);
  const [municipality, setMunicipality] = useState("");
  const [references, setReferences] = useState([]);
  const [job, setJob] = useState(null);
  const [error, setError] = useState("");
  const [failedJob, setFailedJob] = useState(null);
  const [connection, setConnection] = useState("checking");
  const camera = useDeviceCamera(videoRef, !busy);
  useEffect(() => {
    const controller = new AbortController();
    controllerRef.current = controller;
    apiRequest("/api/health", { signal: controller.signal, timeout: 6000 })
      .then(async (health) => {
        await apiRequest("/api/connection", {
          signal: controller.signal,
          timeout: 6000,
        });
        setConnection(
          health.apiVersion === 6 && health.generationReady
            ? "online"
            : "offline"
        );
      })
      .catch(() => {
        if (!controller.signal.aborted) setConnection("offline");
      });
    if (localStorage.getItem("pending_model_job")) {
      setBusy(true);
      resumePendingModel({ signal: controller.signal, onProgress: setJob })
        .then((model) => {
          if (model) completeRef.current(model);
        })
        .catch((failure) => {
          if (failure.name !== "AbortError") {
            setError(failure.message);
            setFailedJob(failure.jobId);
          }
        })
        .finally(() => {
          if (!controller.signal.aborted) setBusy(false);
        });
    }
    return () => {
      controller.abort();
      controllerRef.current?.abort();
    };
  }, []);
  const generate = async (captured) => {
    if (busy) return;
    setImage(captured);
    setBusy(true);
    setError("");
    setFailedJob(null);
    setJob({ status: "queued", progress: 0 });
    const controller = new AbortController();
    controllerRef.current = controller;
    try {
      const model = await requestDynamic3DModel(captured, hint, {
        municipality,
        referenceImages: references,
        confirmedElectronics,
        signal: controller.signal,
        onProgress: setJob,
      });
      onComplete(model);
    } catch (failure) {
      if (failure.name !== "AbortError") {
        setError(failure.message);
        setFailedJob(failure.jobId);
      }
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  };
  const capture = () => {
    try {
      generate(captureImage(videoRef.current));
    } catch (failure) {
      setError(failure.message);
    }
  };
  const upload = async (event) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file || busy) {
      camera.restart();
      return;
    }
    try {
      await generate(await prepareUploadedImage(file));
    } catch (failure) {
      setError(failure.message);
      camera.restart();
    }
  };
  const retry = async () => {
    if (busy) return;
    // A retry must use corrected hints and added side views, not the old saved request.
    if (image) {
      generate(image);
      return;
    }
    if (!failedJob) {
      return;
    }
    setBusy(true);
    setError("");
    const controller = new AbortController();
    controllerRef.current = controller;
    try {
      const base = getBackendBaseUrl();
      const next = await apiRequest(`/api/jobs/${failedJob}/retry`, {
        base,
        body: {},
        signal: controller.signal,
      });
      onComplete(
        await waitForModel(next, base, {
          signal: controller.signal,
          onProgress: setJob,
        })
      );
    } catch (failure) {
      if (failure.name !== "AbortError") {
        setError(failure.message);
        if (failure.jobId) setFailedJob(failure.jobId);
      }
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  };
  const stageIndex = Math.max(0, stages.indexOf(job?.status));
  return (
    <div className="page-content scan-page">
      <PageHeading
        eyebrow="A NEW DISCOVERY"
        title={busy ? "Your discovery is taking shape." : "Scan an item."}
        onBack={() => navigate("/")}
      >
        {busy
          ? "We’re identifying the materials and making a new 3D model to explore."
          : "One item. Good light. A little curiosity."}
      </PageHeading>
      {job?.analysis && (
        <section className="card identification-card" aria-live="polite">
          <span className="eyebrow">YOUR FIRST MATERIAL CLUE</span>
          <CategoryBadge category={job.analysis.category} />
          <h2 style={{ marginTop: 13 }}>{job.analysis.objectName}</h2>
          <p>
            {job.analysis.categoryReason ||
              getCategory(job.analysis.category).description}
          </p>
          {job.analysis.wasteClassification && (
            <p className="text-muted">
              Waste type:{" "}
              {
                biodegradabilityLabels[
                  getWasteClassification(job.analysis).biodegradability
                ]
              }
            </p>
          )}
          {job.analysis.visualEvidence?.length > 0 && (
            <p className="text-muted">
              Visible clues: {job.analysis.visualEvidence.join("; ")}
            </p>
          )}
          {job.analysis.identificationConfidence === "medium" && (
            <p className="text-muted">
              Tentative identification. A side view can help distinguish the
              item from similar cases or packaging.
            </p>
          )}
          {job.analysis.needsAnotherView && (
            <p className="text-muted">
              {job.analysis.uncertainty ||
                "Add a sharp side view showing the item's distinguishing details."}
            </p>
          )}
          <Link
            className="text-button"
            to={`/explore?category=${job.analysis.category}`}
          >
            Explore this material
            <ArrowRight size={14} />
          </Link>
          <small
            className="text-muted"
            style={{ display: "block", fontSize: 11 }}
          >
            This is an AI suggestion. Use the material clues and ask a teacher
            when you’re unsure.
          </small>
        </section>
      )}
      {job?.analysis && !busy && <WasteClassification model={job.analysis} />}
      {busy ? (
        <section className="generation-card">
          {image && (
            <img
              className="generation-photo"
              src={image}
              alt="Your captured item"
            />
          )}
          <div className="generation-body">
            <span className="eyebrow">YOUR DISCOVERY IS TAKING SHAPE</span>
            <h2>
              {job?.status === "queued"
                ? "Getting started…"
                : labels[stageIndex]}
            </h2>
            <p>
              Complex items can take a few minutes. You can return to this
              screen to check your discovery.
            </p>
            <div
              className="progress-track"
              role="progressbar"
              aria-label="Generation progress"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={job?.progress || 0}
            >
              <div
                className="progress-fill"
                style={{ width: `${job?.progress || 0}%` }}
              />
            </div>
            <ol className="generation-stages">
              {labels.map((label, index) => (
                <li
                  key={label}
                  className={
                    index < stageIndex
                      ? "done"
                      : index === stageIndex
                      ? "active"
                      : ""
                  }
                >
                  <span className="stage-number">
                    {index < stageIndex ? <Check size={13} /> : index + 1}
                  </span>
                  {label}
                </li>
              ))}
            </ol>
            {job?.aiFallbacks?.length > 0 && (
              <div className="notice" role="status">
                <RefreshCw size={16} />
                <span>
                  Trying another AI service to complete your discovery.
                </span>
              </div>
            )}
          </div>
        </section>
      ) : (
        <>
          <div className="camera-preview">
            <video ref={videoRef} autoPlay playsInline muted />
            <div className="frame-corners" />
            <span className="camera-badge">
              <Camera size={12} />
              LIVE CAMERA
            </span>
            <span className="camera-guide">
              Keep the whole item inside the frame
            </span>
            {!camera.ready && (
              <div className="camera-status">
                {camera.error ? (
                  <>
                    <Camera size={28} />
                    <span>{camera.error}</span>
                    <button className="btn-secondary" onClick={camera.restart}>
                      Try camera again
                    </button>
                  </>
                ) : (
                  <>
                    <RefreshCw size={23} className="animate-spin" />
                    <span>Opening your camera…</span>
                  </>
                )}
              </div>
            )}
          </div>
          <div className="scan-tips">
            <span>
              <Sun size={13} />
              Good light
            </span>
            <span>
              <Focus size={13} />
              Hold steady
            </span>
            <span>
              <ScanLine size={13} />
              One item
            </span>
          </div>
          {error && (
            <div className="notice error" role="alert">
              <Info size={17} />
              <span>{error}</span>
            </div>
          )}
          <div className="scan-actions">
            <div className="scan-secondary">
              <label className="photo-upload">
                <Camera size={16} />
                Take a photo
                <input
                  aria-label="Take an item photo"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  capture="environment"
                  onClick={camera.stop}
                  onCancel={camera.restart}
                  onChange={upload}
                />
              </label>
              <label className="photo-upload">
                <ImagePlus size={16} />
                Choose a photo
                <input
                  aria-label="Choose an item photo"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  onChange={upload}
                />
              </label>
            </div>
            {error && (image || failedJob) && (
              <button className="btn-secondary" onClick={retry}>
                <RefreshCw size={16} />
                Retry this discovery
              </button>
            )}
          </div>
          <details className="advanced-capture">
            <summary>
              Help identify your item{" "}
              <span className="optional-label">Optional</span>
            </summary>
            <div className="advanced-fields">
              <label className="field">
                Item name or hint
                <input
                  value={hint}
                  onChange={(event) => setHint(event.target.value)}
                  maxLength={300}
                  placeholder="e.g. earbuds charging case"
                />
                <small>Name the actual item, rather than its packaging.</small>
              </label>
              <label className="electronic-confirmation">
                <input
                  type="checkbox"
                  checked={confirmedElectronics}
                  onChange={(event) =>
                    setConfirmedElectronics(event.target.checked)
                  }
                />
                <span>
                  I know this is an electronic device or charging case.
                  <small>
                    Confirm the device itself, rather than a box or removable
                    cover.
                  </small>
                </span>
              </label>
              <p className="text-muted">
                Side and back photos of the same item help capture its shape.
                Add up to three views.
              </p>
              <div className="reference-photos">
                {references.map((photo, index) => (
                  <figure key={index}>
                    <img src={photo} alt={`Extra view ${index + 1}`} />
                    <button
                      aria-label={`Remove view ${index + 1}`}
                      onClick={() =>
                        setReferences((previous) =>
                          previous.filter((_, i) => i !== index)
                        )
                      }
                    >
                      <X size={13} />
                    </button>
                  </figure>
                ))}
              </div>
              <div className="scan-secondary">
                <button
                  className="btn-secondary"
                  disabled={!camera.ready || references.length >= 3}
                  onClick={() => {
                    try {
                      setReferences((previous) => [
                        ...previous,
                        captureImage(videoRef.current),
                      ]);
                    } catch (failure) {
                      setError(failure.message);
                    }
                  }}
                >
                  Add camera view
                </button>
                <label className="photo-upload">
                  Choose a view
                  <input
                    aria-label="Choose extra reference photo"
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    disabled={references.length >= 3}
                    onChange={async (event) => {
                      const file = event.target.files?.[0];
                      event.target.value = "";
                      if (!file) return;
                      try {
                        const photo = await prepareUploadedImage(file);
                        setReferences((previous) =>
                          [...previous, photo].slice(0, 3)
                        );
                      } catch (failure) {
                        setError(failure.message);
                      }
                    }}
                  />
                </label>
              </div>
              <label className="field">
                Town or municipality (optional)
                <input
                  maxLength={200}
                  value={municipality}
                  onChange={(event) => setMunicipality(event.target.value)}
                  placeholder="For local context"
                />
                <small>
                  Collection rules still need to be checked with your local
                  authority.
                </small>
              </label>
            </div>
          </details>
          <div className="connection-link">
            <span
              className={`status-dot ${
                connection === "online" ? "online" : ""
              }`}
              style={{ display: "inline-block", marginRight: 6 }}
            />
            {connection === "checking"
              ? "Checking scan connection…"
              : connection === "online"
              ? "Scan connection ready"
              : "Scan connection needs attention"}
            <Link to="/profile">Connection settings</Link>
          </div>
          <div className="scan-capture-dock">
            <button
              className="btn-primary wide"
              disabled={!camera.ready}
              onClick={capture}
            >
              <ScanLine size={21} /> Scan & learn <ArrowRight size={18} />
            </button>
          </div>
        </>
      )}
    </div>
  );
}
