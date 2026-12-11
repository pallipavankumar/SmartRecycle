import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

// Native WebXR camera poses and hit-test coordinates replace screen-space orbit controls.
export default function SurfaceAR({ modelUrl, onClose }) {
  const hostRef = useRef(null);
  const contextRef = useRef(null);
  const controlsRef = useRef(null);
  const [loaded, setLoaded] = useState(false);
  const [running, setRunning] = useState(false);
  const [message, setMessage] = useState('Loading model. Start AR, move slowly to find a surface, then tap to place.');

  useEffect(() => {
    let disposed = false;
    const preventSelection = event => event.preventDefault();
    const controls = controlsRef.current;
    controls.addEventListener('beforexrselect', preventSelection);
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.xr.enabled = true;
    renderer.xr.setReferenceSpaceType('local');
    hostRef.current.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.01, 30);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x888888, 3));
    const light = new THREE.DirectionalLight(0xffffff, 2);
    light.position.set(1, 3, 2);
    scene.add(light);
    const root = new THREE.Group();
    root.matrixAutoUpdate = false;
    root.visible = false;
    scene.add(root);
    const reticle = new THREE.Mesh(new THREE.RingGeometry(0.07, 0.09, 32).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ color: 0x22c55e, side: THREE.DoubleSide }));
    reticle.matrixAutoUpdate = false;
    reticle.visible = false;
    scene.add(reticle);
    const context = { renderer, scene, root, reticle, session: null, hitSource: null, surfaceVisible: false };
    contextRef.current = context;
    new GLTFLoader().load(modelUrl, gltf => {
      if (disposed) {
        gltf.scene.traverse(object => { object.geometry?.dispose(); });
        return;
      }
      const box = new THREE.Box3().setFromObject(gltf.scene);
      const size = box.getSize(new THREE.Vector3());
      const center = box.getCenter(new THREE.Vector3());
      const scale = 0.25 / Math.max(size.x, size.y, size.z, 0.001);
      gltf.scene.scale.multiplyScalar(scale);
      gltf.scene.position.set(-center.x * scale, -box.min.y * scale, -center.z * scale);
      root.add(gltf.scene);
      setLoaded(true);
    }, undefined, () => { if (!disposed) setMessage('Could not load GLB. Check the model server connection.'); });
    renderer.setAnimationLoop((time, frame) => {
      if (frame && context.hitSource) {
        const results = frame.getHitTestResults(context.hitSource);
        const pose = results[0]?.getPose(renderer.xr.getReferenceSpace());
        reticle.visible = Boolean(pose);
        if (pose) reticle.matrix.fromArray(pose.transform.matrix);
        if (context.surfaceVisible !== Boolean(pose)) {
          context.surfaceVisible = Boolean(pose);
          setMessage(pose ? 'Surface found. Tap the scene to place or reposition.' : 'Move slowly to find a table or floor.');
        }
      }
      renderer.render(scene, camera);
    });
    return () => {
      disposed = true;
      controls.removeEventListener('beforexrselect', preventSelection);
      context.hitSource?.cancel();
      context.session?.end().catch(() => {});
      renderer.setAnimationLoop(null);
      scene.traverse(object => {
        object.geometry?.dispose();
        const materials = Array.isArray(object.material) ? object.material : [object.material];
        materials.filter(Boolean).forEach(material => material.dispose());
      });
      renderer.dispose();
      renderer.domElement.remove();
      window.dispatchEvent(new Event('surface-ar-end'));
    };
  }, [modelUrl]);

  const start = async () => {
    const context = contextRef.current;
    if (!context || context.session || !loaded) return;
    try {
      // requestSession must originate directly from this user gesture.
      const session = await navigator.xr.requestSession('immersive-ar', {
        requiredFeatures: ['hit-test'], optionalFeatures: ['dom-overlay'], domOverlay: { root: hostRef.current },
      });
      context.session = session;
      window.dispatchEvent(new Event('surface-ar-start'));
      session.addEventListener('end', () => {
        context.hitSource?.cancel();
        context.hitSource = null;
        context.session = null;
        context.root.visible = false;
        setRunning(false);
        window.dispatchEvent(new Event('surface-ar-end'));
      }, { once: true });
      const viewer = await session.requestReferenceSpace('viewer');
      context.hitSource = await session.requestHitTestSource({ space: viewer });
      session.addEventListener('select', () => {
        if (!context.reticle.visible) return;
        context.root.matrix.copy(context.reticle.matrix);
        context.root.visible = true;
        setMessage('Placed. Move your phone to view from other angles. Tap a new surface to reposition.');
      });
      await context.renderer.xr.setSession(session);
      setRunning(true);
    } catch (error) {
      await context.session?.end().catch(() => {});
      setMessage(`Surface AR unavailable: ${error.message}`);
    }
  };

  return <div ref={hostRef} style={{ position: 'fixed', inset: 0, zIndex: 1000, background: running ? 'transparent' : '#0f172a' }}>
    <div ref={controlsRef} style={{ position: 'absolute', top: 20, left: 16, right: 16, zIndex: 1, color: 'white', background: 'rgba(15,23,42,.8)', padding: 12 }}>
      <p role="status">{message}</p>
      {!running && <button disabled={!loaded} onClick={start}>Start surface AR</button>}{' '}
      <button onClick={onClose}>Back to viewer</button>
    </div>
  </div>;
}
