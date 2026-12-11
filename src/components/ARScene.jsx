import { Component, Suspense, useEffect, useRef, useState } from "react";
import { Canvas } from "@react-three/fiber";
import { Bounds, Html, OrbitControls, useGLTF } from "@react-three/drei";
import { X, RotateCcw, Camera, Box, Move3d } from "lucide-react";
import Model from "./InteractiveModel";
import SurfaceAR from "./SurfaceAR";
import useDeviceCamera from "../utils/useDeviceCamera";
import ModelLighting from "./ModelLighting";

class ViewerBoundary extends Component {
  state = { error: null };
  static getDerivedStateFromError(error) {
    return { error };
  }
  render() {
    if (this.state.error)
      return (
        <div
          className="empty-state"
          style={{ margin: "110px 24px", position: "relative", zIndex: 2 }}
        >
          <h2>Let’s reconnect your 3D item.</h2>
          <p>The model could not be loaded. Check the PC connection.</p>
          <button
            className="btn-secondary"
            onClick={() => {
              useGLTF.clear(this.props.url);
              this.setState({ error: null });
            }}
          >
            Retry model
          </button>
        </div>
      );
    return this.props.children;
  }
}

export default function ARScene({ activeMaterial, onClose }) {
  const [cameraMode, setCameraMode] = useState(false);
  const [xrSupported, setXrSupported] = useState(false);
  const [surfaceAR, setSurfaceAR] = useState(false);
  const controls = useRef(null);
  const closeButton = useRef(null);
  const video = useRef(null);
  const camera = useDeviceCamera(video, cameraMode && !surfaceAR);
  const path = activeMaterial.modelPath || activeMaterial.modelUrl;
  useEffect(() => {
    const previousOverflow = document.body.style.overflow;
    const previousFocus = document.activeElement;
    document.body.style.overflow = "hidden";
    closeButton.current?.focus();
    const closeOnEscape = (event) => {
      if (event.key === "Escape") onClose();
    };
    window.addEventListener("keydown", closeOnEscape);
    return () => {
      document.body.style.overflow = previousOverflow;
      window.removeEventListener("keydown", closeOnEscape);
      if (previousFocus?.isConnected) previousFocus.focus();
    };
  }, [onClose]);
  useEffect(() => {
    let disposed = false;
    navigator.xr
      ?.isSessionSupported("immersive-ar")
      .then((value) => {
        if (!disposed) setXrSupported(value);
      })
      .catch(() => {});
    return () => {
      disposed = true;
    };
  }, []);
  if (surfaceAR)
    return <SurfaceAR modelUrl={path} onClose={() => setSurfaceAR(false)} />;
  return (
    <div
      className={`ar-container ${cameraMode ? "camera-mode" : ""}`}
      role="dialog"
      aria-modal="true"
      aria-label="Explore your item in 3D"
    >
      {cameraMode && (
        <div className="camera-overlay">
          <video ref={video} autoPlay muted playsInline />
        </div>
      )}
      <header className="ar-heading">
        <div>
          <h2 style={{ color: cameraMode ? "#fff" : undefined }}>
            {activeMaterial.objectName.replace(/_/g, " ")}
          </h2>
          <p style={{ color: cameraMode ? "#fff" : undefined }}>
            YOUR 3D DISCOVERY
          </p>
        </div>
        <button
          ref={closeButton}
          className="icon-button"
          aria-label="Back to item lesson"
          onClick={onClose}
        >
          <X size={20} />
        </button>
      </header>
      <ViewerBoundary url={path}>
        <Canvas
          dpr={[1, 1.5]}
          camera={{ position: [1, 1, 2], fov: 45 }}
          gl={{ alpha: true, antialias: true, toneMappingExposure: 1 }}
        >
          <ModelLighting />
          <Suspense
            fallback={
              <Html center>
                <span className="ar-loading">Opening your 3D item…</span>
              </Html>
            }
          >
            <Bounds fit clip observe margin={1.5}>
              <Model path={path} disablePopups />
            </Bounds>
          </Suspense>
          <OrbitControls ref={controls} makeDefault />
        </Canvas>
      </ViewerBoundary>
      <div className="ar-bottom-panel">
        <p className="ar-help">
          {cameraMode
            ? camera.error ||
              "Camera overlay · the item is not anchored to a real surface."
            : "Drag to turn · Pinch to zoom"}
        </p>
        <div className="ar-toolbar">
          <button className="ar-tool" onClick={() => controls.current?.reset()}>
            <RotateCcw size={16} />
            Reset
          </button>
          <button
            className="ar-tool"
            aria-pressed={cameraMode}
            onClick={() => setCameraMode((previous) => !previous)}
          >
            {cameraMode ? <Box size={16} /> : <Camera size={16} />}
            {cameraMode ? "Studio" : "Camera"}
          </button>
          {xrSupported && (
            <button
              className="ar-tool surface-tool"
              onClick={() => setSurfaceAR(true)}
            >
              <Move3d size={16} />
              Place
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
