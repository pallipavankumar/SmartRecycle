import React, { useMemo, forwardRef } from "react";
import { useGLTF, Html } from "@react-three/drei";
import * as THREE from "three";
import { clone } from "three/examples/jsm/utils/SkeletonUtils.js";

const InteractiveModel = forwardRef(
  ({ path, materialInfo, disablePopups }, ref) => {
    const { scene } = useGLTF(path);

    const clonedScene = useMemo(() => {
      if (!scene) return null;
      const cloned = clone(scene);

      // 1. Calculate bounding box of original cloned geometry
      const box = new THREE.Box3().setFromObject(cloned);
      const center = new THREE.Vector3();
      const size = new THREE.Vector3();
      box.getCenter(center);
      box.getSize(size);

      // 2. Compute scale factor so object fits comfortably in view (target dimension ~ 1.2 units)
      const maxDim = Math.max(size.x, size.y, size.z);
      let scale = 1.0;
      if (maxDim > 2.5) {
        scale = 1.4 / maxDim;
      } else if (maxDim < 0.3 && maxDim > 0) {
        scale = 1.1 / maxDim;
      } else if (maxDim > 0) {
        scale = 1.2 / maxDim;
      }
      cloned.scale.set(scale, scale, scale);

      // 3. Position offset: MUST multiply center by scale so the scaled object's center lands at (0, 0, 0)!
      cloned.position.set(
        -center.x * scale,
        -center.y * scale,
        -center.z * scale
      );

      // Preserve exported materials and face orientation; never mutate useGLTF's shared cache.
      cloned.traverse((child) => {
        if (child.isMesh) {
          child.castShadow = true;
          child.receiveShadow = true;
        }
      });

      return cloned;
    }, [scene]);

    return (
      <group ref={ref} position={[0, 0, 0]}>
        {clonedScene && <primitive object={clonedScene} />}
        {materialInfo && materialInfo.objectName && !disablePopups && (
          <Html position={[0, 1.4, 0]} center zIndexRange={[100, 0]}>
            <div
              className="holo-panel"
              style={{
                background: "#ffffff",
                color: "#1e293b",
                border: "1px solid #cbd5e1",
                boxShadow:
                  "0 10px 25px -5px rgba(0,0,0,0.1), 0 8px 10px -6px rgba(0,0,0,0.1)",
              }}
            >
              <h3
                style={{
                  color: "#0f172a",
                  fontWeight: 700,
                  margin: "0 0 4px 0",
                }}
              >
                {materialInfo.objectName}
              </h3>
              <p
                style={{
                  margin: "0 0 6px 0",
                  fontSize: "0.85rem",
                  color: "#64748b",
                }}
              >
                <strong style={{ color: "#334155" }}>Material:</strong>{" "}
                {materialInfo.material || materialInfo.category}
              </p>
              <span
                className="holo-badge"
                style={{
                  background: "#dcfce7",
                  color: "#15803d",
                  fontWeight: 700,
                  border: "1px solid #86efac",
                }}
              >
                {materialInfo.category}
              </span>
            </div>
          </Html>
        )}
      </group>
    );
  }
);

export default InteractiveModel;
