import { useId, useRef, useState } from "react";
import { List, X } from "lucide-react";

export default function SectionMenu({
  sections,
  active,
  onSelect,
  actions = [],
}) {
  const dialog = useRef(null);
  const id = useId();
  const [open, setOpen] = useState(false);
  const close = () => dialog.current?.close();
  return (
    <>
      <button
        className="section-menu-trigger"
        aria-label="Open item sections"
        aria-haspopup="dialog"
        aria-expanded={open}
        aria-controls={id}
        onClick={() => {
          dialog.current.showModal();
          setOpen(true);
        }}
      >
        <List size={23} />
        <span>Sections</span>
      </button>
      <dialog
        ref={dialog}
        id={id}
        data-section-menu
        className="section-menu-dialog"
        aria-labelledby={`${id}-title`}
        onClose={() => setOpen(false)}
        onClick={(event) => {
          if (event.target === event.currentTarget) close();
        }}
      >
        <div className="section-menu-content">
          <header>
            <div>
              <small>YOUR ITEM</small>
              <h2 id={`${id}-title`}>Go straight to…</h2>
            </div>
            <button
              className="icon-button"
              aria-label="Close sections"
              onClick={close}
            >
              <X size={19} />
            </button>
          </header>
          <nav aria-label="Item subsections">
            {sections.map(
              ({ id: sectionId, label, description, icon: Icon }) => (
                <button
                  key={sectionId}
                  className={active === sectionId ? "active" : ""}
                  aria-current={active === sectionId ? "true" : undefined}
                  onClick={() => {
                    close();
                    onSelect(sectionId);
                  }}
                >
                  <Icon size={21} />
                  <span>
                    <strong>{label}</strong>
                    <small>{description}</small>
                  </span>
                </button>
              )
            )}
          </nav>
          {actions.length > 0 && (
            <footer>
              {actions.map(({ label, icon: Icon, onClick }) => (
                <button
                  key={label}
                  onClick={() => {
                    close();
                    onClick();
                  }}
                >
                  <Icon size={18} />
                  {label}
                </button>
              ))}
            </footer>
          )}
        </div>
      </dialog>
    </>
  );
}
