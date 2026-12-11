import { Leaf, Layers, Sprout, Recycle, Trash2, TriangleAlert, CircuitBoard, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";
import { wasteTypes } from "../data/wasteTypes";

const icons = { leaf: Leaf, layers: Layers, sprout: Sprout, recycle: Recycle, bin: Trash2, alert: TriangleAlert, circuit: CircuitBoard };

export default function WasteTypeGuide() {
  return (
    <>
      <section className="card waste-guide-intro">
        <span className="eyebrow">DIFFERENT QUESTIONS. CONNECTED ANSWERS.</span>
        <h2>Material tells you what it is. Waste type helps you choose what happens next.</h2>
        <p>Paper can be biodegradable and recyclable. Electronics may contain recoverable materials and parts needing special handling.</p>
        <p><strong>“Degradable” is a broad word.</strong> Breaking into smaller pieces does not necessarily mean biodegrading or becoming compost.</p>
      </section>
      <div className="waste-guide-list">
        {wasteTypes.map((type) => {
          const Icon = icons[type.symbol];
          return (
            <details className={`card waste-guide-card tone-${type.tone}`} key={type.id}>
              <summary>
                <span className="waste-type-icon"><Icon size={21} /></span>
                <span><strong>{type.name}</strong><small>{type.description}</small></span>
              </summary>
              <div className="waste-guide-detail">
                <p><strong>Examples:</strong> {type.examples}</p>
                <p>{type.remember}</p>
              </div>
            </details>
          );
        })}
      </div>
      <Link className="btn-primary wide" to="/learn?lesson=waste-types">Practise waste types <ArrowRight size={17} /></Link>
      <p className="source-note">Learning labels overlap and do not specify local bins. References: <a href="https://www.epa.gov/trash-free-waters/frequently-asked-questions-about-plastic-recycling-and-composting" target="_blank" rel="noreferrer">biodegradable vs compostable</a>, <a href="https://www.epa.gov/recycle/how-do-i-recycle-common-recyclables" target="_blank" rel="noreferrer">recycling and electronics</a>, <a href="https://www.epa.gov/hw/household-hazardous-waste-hhw" target="_blank" rel="noreferrer">hazardous waste</a>.</p>
    </>
  );
}
