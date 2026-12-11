import { useEffect } from "react";
import recycleAppLogo from "../assets/recycle-app-logo.png";

export default function WelcomeSplash({ onComplete }) {
  useEffect(() => {
    // A timer also completes the intro when animation events are unavailable.
    const timer = window.setTimeout(onComplete, 3150);
    return () => window.clearTimeout(timer);
  }, [onComplete]);

  return (
    <div className="welcome-splash" aria-label="Welcome to The Recycle App">
      <div className="welcome-greeting" role="status">
        <span className="welcome-eyebrow">A LITTLE CURIOSITY. A GREENER WORLD.</span>
        <h1>Hello Pavan<span>.</span></h1>
        <p>Let’s discover something new.</p>
      </div>
      <div className="welcome-logo-frame" aria-hidden="true">
        <div className="welcome-logo-card">
          <img src={recycleAppLogo} alt="" fetchPriority="high" />
        </div>
        <span className="welcome-app-name">The Recycle App</span>
        <span className="welcome-tagline">LEARN. SORT. MAKE A DIFFERENCE.</span>
      </div>
    </div>
  );
}
