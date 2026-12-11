import { Environment, Lightformer } from "@react-three/drei";

// A local, one-frame reflection map keeps metal readable without downloading an HDR asset.
export default function ModelLighting() {
  return (
    <>
      <ambientLight intensity={0.25} />
      <hemisphereLight args={["#ffffff", "#b1b6aa", 0.55]} />
      <directionalLight position={[4, 7, 5]} intensity={1.35} />
      <directionalLight position={[-3, 2, -4]} intensity={0.45} />
      <Environment resolution={128} frames={1} environmentIntensity={0.65}>
        <Lightformer
          form="rect"
          intensity={3}
          position={[0, 5, 2]}
          scale={[8, 5]}
          target={[0, 0, 0]}
        />
        <Lightformer
          form="rect"
          intensity={2}
          position={[-5, 1, -2]}
          scale={[3, 6]}
          target={[0, 0, 0]}
        />
      </Environment>
    </>
  );
}
