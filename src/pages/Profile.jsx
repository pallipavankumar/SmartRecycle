import { useState } from "react";
import { Check, MonitorSmartphone, Info, Leaf } from "lucide-react";
import { PageHeading } from "../components/LearningUI";
import BackendSettings from "../components/BackendSettings";

export default function Profile() {
  const [name, setName] = useState(localStorage.getItem("student_name") || "");
  const [saved, setSaved] = useState(false);
  return (
    <div className="page-content">
      <PageHeading eyebrow="MAKE YOURSELF AT HOME" title="Settings">
        A few simple preferences for your learning space.
      </PageHeading>
      <div className="settings-list">
        <section className="card">
          <h2>Your learning space</h2>
          <label className="field">
            What should we call you?{" "}
            <input
              value={name}
              maxLength={40}
              placeholder="Your first name (optional)"
              onChange={(event) => {
                setName(event.target.value);
                setSaved(false);
              }}
            />
            <small>Saved on this device. No account needed.</small>
          </label>
          <button
            className="btn-primary"
            style={{ marginTop: 16 }}
            onClick={() => {
              localStorage.setItem("student_name", name.trim());
              setSaved(true);
            }}
          >
            <Check size={16} />
            {saved ? "Saved" : "Save preference"}
          </button>
        </section>
        <section>
          <div className="section-title">
            <h2 style={{ display: "flex", gap: 8, alignItems: "center" }}>
              <MonitorSmartphone size={20} />
              Scan connection
            </h2>
          </div>
          <BackendSettings />
          <p className="text-muted" style={{ marginTop: 13 }}>
            Scanning uses Blender and AI services on your PC through the USB
            cable. Keep the cable connected and the PC running. Material guides
            and the sorting quiz also work offline.
          </p>
        </section>
        <section className="card">
          <span
            className="material-icon"
            style={{
              background: "#e6eee2",
              color: "#527a46",
              marginBottom: 14,
            }}
          >
            <Leaf size={23} />
          </span>
          <h2>Learn something. Change one habit.</h2>
          <p style={{ marginTop: 9 }}>
            The Recycle App helps you recognize materials and understand reduce,
            reuse and recycle choices. Your scanned items become new 3D models
            to explore.
          </p>
          <div className="notice" style={{ marginBottom: 0 }}>
            <Info size={17} />
            <span>
              Image analysis can be uncertain. Ask a teacher when you’re unsure,
              and follow local collection rules.
            </span>
          </div>
        </section>
      </div>
    </div>
  );
}
