import * as THREE from 'https://unpkg.com/three@0.158.0/build/three.module.js';
import { ARButton } from 'https://unpkg.com/three@0.158.0/examples/jsm/webxr/ARButton.js';
import { GLTFLoader } from 'https://unpkg.com/three@0.158.0/examples/jsm/loaders/GLTFLoader.js';

let camera, scene, renderer;
let controller;
let reticle;
let currentModel = null;
let modelsMap = {};
let materialDb = [];

init();
animate();

async function init() {
    const container = document.createElement('div');
    document.body.appendChild(container);

    scene = new THREE.Scene();

    camera = new THREE.PerspectiveCamera(70, window.innerWidth / window.innerHeight, 0.01, 20);

    const light = new THREE.HemisphereLight(0xffffff, 0xbbbbff, 3);
    light.position.set(0.5, 1, 0.25);
    scene.add(light);

    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.xr.enabled = true;
    container.appendChild(renderer.domElement);

    const arButton = ARButton.createButton(renderer, { requiredFeatures: ['hit-test'] });
    arButton.id = 'ar-button-three';
    arButton.style.display = 'none'; // We use our own UI button
    document.body.appendChild(arButton);
    
    // Wire custom button
    const customButton = document.getElementById('ar-button');
    if ('xr' in navigator) {
        navigator.xr.isSessionSupported('immersive-ar').then((supported) => {
            if (supported) {
                customButton.disabled = false;
                customButton.textContent = 'Start AR';
                customButton.addEventListener('click', () => {
                    arButton.click();
                    customButton.style.display = 'none';
                    document.getElementById('status').textContent = 'Scan environment and tap to place model.';
                });
            }
        });
    }

    // Reticle (cursor for placing objects)
    reticle = new THREE.Mesh(
        new THREE.RingGeometry(0.15, 0.2, 32).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({ color: 0x00ff00 })
    );
    reticle.matrixAutoUpdate = false;
    reticle.visible = false;
    scene.add(reticle);

    controller = renderer.xr.getController(0);
    controller.addEventListener('select', onSelect);
    scene.add(controller);

    window.addEventListener('resize', onWindowResize);

    // Load configs
    try {
        const mapRes = await fetch('./config/model_mapping.json');
        modelsMap = await mapRes.json();
        
        const dbRes = await fetch('./config/material_db.json');
        materialDb = await dbRes.json();
        console.log("Loaded configurations successfully.");
    } catch (error) {
        console.error("Error loading configs:", error);
    }

    // Simulate AI Recognition every 10 seconds for demo
    setInterval(simulateAIRecognition, 10000);
}

function simulateAIRecognition() {
    if (materialDb.length === 0) return;
    // Pick random item
    const item = materialDb[Math.floor(Math.random() * materialDb.length)];
    
    document.getElementById('status').textContent = `Recognized: ${item.objectName}`;
    
    const panel = document.getElementById('info-panel');
    panel.classList.remove('hidden');
    document.getElementById('object-name').textContent = item.objectName;
    document.getElementById('material-info').textContent = `Material: ${item.material} (${item.category})`;
    document.getElementById('recyclability-info').textContent = `Recyclability: ${item.recyclability}`;
    
    loadModel(item.id);
}

function loadModel(objectId) {
    const modelPath = modelsMap[objectId];
    if (!modelPath) return;

    const loader = new GLTFLoader();
    loader.load(modelPath, (gltf) => {
        if (currentModel) {
            scene.remove(currentModel);
        }
        currentModel = gltf.scene;
        // Scale down typical models just in case
        currentModel.scale.set(0.1, 0.1, 0.1); 
        console.log(`Loaded model from ${modelPath}`);
    }, undefined, (error) => {
        console.error("Error loading model:", error);
    });
}

function onSelect() {
    if (reticle.visible && currentModel) {
        currentModel.position.setFromMatrixPosition(reticle.matrix);
        currentModel.quaternion.setFromRotationMatrix(reticle.matrix);
        scene.add(currentModel);
    }
}

function onWindowResize() {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
}

function animate() {
    renderer.setAnimationLoop(render);
}

function render(timestamp, frame) {
    if (frame) {
        const referenceSpace = renderer.xr.getReferenceSpace();
        const session = renderer.xr.getSession();

        let hitTestSource = session.hitTestSource;

        if (!hitTestSource) {
            session.requestReferenceSpace('viewer').then((referenceSpace) => {
                session.requestHitTestSource({ space: referenceSpace }).then((source) => {
                    session.hitTestSource = source;
                });
            });
        }

        if (hitTestSource) {
            const hitTestResults = frame.getHitTestResults(hitTestSource);
            if (hitTestResults.length > 0) {
                const hit = hitTestResults[0];
                reticle.visible = true;
                reticle.matrix.fromArray(hit.getPose(referenceSpace).transform.matrix);
            } else {
                reticle.visible = false;
            }
        }
    }
    renderer.render(scene, camera);
}
