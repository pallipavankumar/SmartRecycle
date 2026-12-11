import React, { Suspense, useMemo } from "react";
import { Canvas } from "@react-three/fiber";
import { Bounds, Html, OrbitControls, useGLTF } from "@react-three/drei";
import { clone } from "three/examples/jsm/utils/SkeletonUtils.js";
import ModelLighting from "./ModelLighting";

class ViewerBoundary extends React.Component {
  state = { error: null };
  static getDerivedStateFromError(error) {
    return { error };
  }
  render() {
    if (this.state.error)
      return (
        <div role="alert" style={{ padding: 24 }}>
          Unable to load the generated GLB. Check the server connection.
          <button
            onClick={() => {
              useGLTF.clear(this.props.url);
              this.setState({ error: null });
            }}
          >
            Retry loading
          </button>
        </div>
      );
    return this.props.children;
  }
}

function Mesh({ url }) {
  const { scene } = useGLTF(url);
  const object = useMemo(() => clone(scene), [scene]);
  return <primitive object={object} />;
}

export default function ModelViewer({ url, compact = false }) {
  return (
    <ViewerBoundary key={url} url={url}>
      <Canvas
        dpr={[1, 1.5]}
        gl={{ antialias: true, toneMappingExposure: 1 }}
        camera={{ position: [1, 1, 2], fov: 45 }}
        style={{
          height: compact
            ? "clamp(200px, 32svh, 300px)"
            : "clamp(280px, 45vw, 350px)",
          background: "#eff2e9",
        }}
      >
        <ModelLighting />
        <Suspense fallback={<Html center>Loading generated model…</Html>}>
          <Bounds fit clip observe margin={1.3}>
            <Mesh url={url} />
          </Bounds>
        </Suspense>
        <OrbitControls makeDefault />
      </Canvas>
    </ViewerBoundary>
  );
}
