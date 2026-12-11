import { ArrowLeft, ArrowUpRight } from "lucide-react";
import { getCategory } from "../data/learning";

export function PageHeading({ eyebrow, title, children, onBack }) {
  return (
    <header className="page-heading">
      {onBack && (
        <button className="back-link" onClick={onBack}>
          <ArrowLeft size={17} /> Back
        </button>
      )}
      {eyebrow && <span className="eyebrow">{eyebrow}</span>}
      <h1>{title}</h1>
      {children && <p>{children}</p>}
    </header>
  );
}
export function CategoryBadge({ category }) {
  const data = getCategory(category);
  const Icon = data.icon;
  return (
    <span
      className="category-badge"
      style={{ color: data.color, background: data.tint }}
    >
      <Icon size={15} />
      {data.name}
    </span>
  );
}
export function MaterialIcon({ category, large = false }) {
  const data = getCategory(category);
  const Icon = data.icon;
  return (
    <span
      className={`material-icon ${large ? "large" : ""}`}
      style={{ color: data.color, background: data.tint }}
    >
      <Icon size={large ? 32 : 23} strokeWidth={1.6} />
    </span>
  );
}
export function SectionTitle({ title, action, onAction }) {
  return (
    <div className="section-title">
      <h2>{title}</h2>
      {action && (
        <button className="text-button" onClick={onAction}>
          {action}
          <ArrowUpRight size={15} />
        </button>
      )}
    </div>
  );
}
