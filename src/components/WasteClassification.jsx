import { Leaf, Info, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";
import {
  getWasteClassification,
  biodegradabilityLabels,
  compostabilityLabels,
  recoveryLabels,
  handlingLabels,
} from "../data/wasteTypes";

export default function WasteClassification({
  model,
  showNextStep = true,
  numbered = true,
}) {
  const value = getWasteClassification(model);
  return (
    <section
      className="card waste-classification"
      aria-labelledby="waste-type-heading"
    >
      <span className="eyebrow">
        {numbered ? "02 · WASTE TYPE" : "WASTE TYPE"}
      </span>
      <h2 id="waste-type-heading">
        <Leaf size={20} /> What type of waste is it?
      </h2>
      <p className="waste-classification-intro">
        One item can have more than one label.
      </p>
      <dl className="waste-property-list">
        <div>
          <dt>Natural breakdown</dt>
          <dd>{biodegradabilityLabels[value.biodegradability]}</dd>
        </div>
        <div>
          <dt>Composting</dt>
          <dd>{compostabilityLabels[value.compostability]}</dd>
        </div>
        <div>
          <dt>Collection to check</dt>
          <dd>{recoveryLabels[value.recovery]}</dd>
        </div>
      </dl>
      {value.special_handling.length > 0 && (
        <div className="waste-handling-tags">
          {value.special_handling.map((key) => (
            <span key={key}>{handlingLabels[key]}</span>
          ))}
        </div>
      )}
      <p>{value.reason}</p>
      {showNextStep && (
        <div className="waste-next-step">
          <Info size={17} />
          <p>{value.disposal_advice}</p>
        </div>
      )}
      <Link className="text-button" to="/explore?view=waste-types">
        Understand these waste types <ArrowRight size={15} />
      </Link>
    </section>
  );
}
