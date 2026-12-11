# SmartRecycle AR — camera to generated GLB

This is the existing React/Three.js/Capacitor Android app, updated to generate
fresh Blender geometry from photographs. Android Studio and a USB cable are used
to install updates and connect the phone to the PC backend during scanning.
**Docker and Unity are not required or used.**

## Clone this repository

```powershell
git clone https://github.com/pavanpalli721-dotcom/SmartRecycle.git
cd SmartRecycle
npm ci
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
Copy-Item backend/.env.example backend/.env
python -m backend.install_blender
```

Enter your own provider keys in `backend/.env`, then follow the USB / Android
Studio steps below. Copy the example only on a fresh clone; preserve an existing
environment file. No credentials are included in the repository.

Git tracks the React app, Android Studio project, backend, setup scripts and
research code with summary metrics and split manifests. Dependencies, portable
Blender, APKs, captured photos, generated model history, downloaded datasets,
trained weights and temporary report outputs stay on the local PC. The current
generation workflow does not use the legacy static model catalog, so those
large legacy assets are excluded too. Download datasets and train checkpoints
using the experiment instructions when reproducing the research. Historical
verification records describe the original local experiment and its artifacts.

The final paper source and its figures are in `docs/paper/`. Other report-building
scripts can refer to local `output/` artifacts that are not bundled in a clone.

The installed app is named **The Recycle App**, with Android application ID
`com.therecycleapp.android`. This is separate from the older `com.smartwaste.ar`
installation, so installing this APK keeps the older app and its local data.
The Java namespace remains `com.smartwaste.ar`; it is the application ID that
identifies the installed app. Future Android Studio runs update The Recycle App.

APKs for side-by-side installation are saved under `output/android/`.
`SmartRecycle.apk` is a backup of the existing SmartRecycle 1.1 (version code 2)
installation; it was not rebuilt or downgraded. `The_Recycle_App.apk` is the
separate app built from this project. Keep using the older app's original
Android Studio project when changing SmartRecycle itself.

The Recycle App uses the supplied silver P1 logo on black. The original is
preserved in `src/assets/recycle-app-logo.png`; `assets/recycle-app/logo.svg`
adds square padding for native icons, preserving the complete mark.
Launcher icons and day/night splash screens use that source; the app header
and browser icon use the same branding.

**Current mode: USB only on Android.** The app automatically uses
`http://127.0.0.1:18000` through ADB reverse to PC port 8000; old hosted settings are ignored on
the phone. Run `npm run android:usb` after connecting the authorized device.
Keep the cable connected and the PC/backend running. Material guides and
practice work offline. Hosting notes under `deploy/` are retained for reference;
that alternative is not active in the Android app.

## Pipeline

1. Capture/upload the main photo; optionally add up to three side/back photos of
   the same object before generating.
2. The PC FastAPI backend sends the photos through the configured Reka → Groq →
   Gemini provider order. A structured brief records silhouette, proportions, estimated
   dimensions, colors, materials, visible details and uncertainty.
3. The brief **and original reference photos** go through the same provider order
   for procedural Blender Python generation. No predefined GLB, object catalog or asset library
   is selected.
4. Python AST validation rejects unsafe operations before execution. Small mesh
   loops accept literal bounds or provably unmodified module-level integer
   constants, still limited to 512 iterations. Up to three code candidates can
   repair validation, Blender runtime or missing-part failures. Repairs receive
   the previous script and all earlier errors; the final attempt prefers another
   configured provider after repeated failures. Original photos stay attached.
   Blender exceptions include the generated line and API error for repair.
5. Local Blender 4.5 runs inside a Windows AppContainer with no network
   capabilities. A Windows Job Object limits execution to one process, 2 GB of
   memory and a configurable timeout. Job permissions grant read access to the
   Blender runtime/input files and write access to the output folder. Provider
   API keys are not inherited. The isolation probe checks private-host-file and
   network denial using the actual worker process.
6. A trusted wrapper checks every named part in the image-specific plan, rejects
   faceless geometry, repairs normals/sharp edges, fills missing materials,
   centers/grounds the object, limits the final mesh to 30,000 triangles and
   exports a self-contained GLB.
7. Each capture/retry gets a new UUID folder. Completed GLBs appear in model
   history, the Three.js viewer and **Open 3D / AR view**.

Provider defaults (editable in `backend/.env`):

| Provider | Image analysis | Blender code |
| --- | --- | --- |
| Reka | `glm5.3-flash` | `glm5.3-flash` |
| Groq | `qwen/qwen3.8-27b` | `qwen/qwen3.8-27b` |
| Gemini | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite` |

See [Reka models](https://docs.reka.ai/chat/models),
[Groq vision](https://console.groq.com/docs/vision), and
[Gemini models](https://ai.google.dev/gemini-api/docs/models).
Each stage independently tries the provider order. Authentication/permission,
quota/credit/rate-limit, network, unavailable model, malformed JSON and truncated
output failures trigger the next provider. Recently failed provider/model/key
combinations get a 30-second cooldown. The UI reports switching and successful
results retain the actual analysis/code providers, models and fallback history.
The captured photos are retained throughout; no provider receives another
provider's key. Content refusals stop the request. Unsafe Python is rejected and
can be regenerated within the three-candidate limit; every executed script must
pass validation.

Groq's current vision model accepts at most three photos. A four-photo job skips
Groq and tries the other providers with all four views, rather than dropping a
photo. OpenAI credentials and GPT-6 models are no longer used by this configuration.

## Student learning interface

The mobile layout uses cream surfaces, deep-green actions, 44–58 px controls and
safe-area spacing around the bottom navigation. Home centres on **Scan an item**,
the next material guide and three recent discoveries. The dedicated scan screen
has a fixed capture action; hints, device confirmation and reference photos are
inside **Help identify your item**. Item lessons show one section at a time:
**Overview, Waste type, The 3 Rs, 3D / AR, and Practice**. Use the top shortcuts or
the floating **Sections** button to switch directly; the side menu also offers
Ask AI and Scan another item. The 3D preview loads when its section is selected.

Notebook and recent-item cards show small, metadata-free capture previews.
`thumbnail.jpg` uses the same authentication/signed-link checks as the GLB;
original captures are not public. Missing previews fall back to a material icon.

### Waste-type learning

New scans include a separate `wasteClassification` assessment alongside the
existing material category: biological breakdown, compostability, a potential
recovery route, special handling, a brief explanation and a collection next step.
These labels overlap; they are not seven interchangeable municipal bins.
Electronics keep an e-waste route regardless of their outer casing. Unclear
items remain unknown, and manufactured compostability claims require checking
the label and receiving facility rather than trusting appearance.

Open **Materials → Waste types** for seven offline guides, or **Practice → Waste
types** for a five-question quiz. New assessments are stored with generated models
and appear again in Notebook. Older discoveries remain accessible and show
“not confirmed” until scanned again; no properties are fabricated for old photos.
The classification is available after image analysis even if later Blender
generation fails. It uses the existing backend-only AI provider configuration.

Run `npm run test:waste-types` and `npm run test:backend` for regression checks.

The app centers on identifying an item's material and understanding its category.
Its four main sections are **Home**, **Materials**, **Practice**, and **Notebook**.

- **Home:** scan an item, explore material clues, and discover the 3 Rs.
- **Materials:** eight category guides with examples, recognition clues and
  reduce/reuse/recycle actions. Guides and practice work without the model server.
- **Practice:** a five-question sorting quiz with explanations after each answer,
  no timer, and real saved results. The 3 Rs have short lessons too.
- **Notebook:** previously generated items, search/category filters, reviewed
  material counts and completed quiz results. Fake XP, badges and streaks were removed.
- **Item lesson:** the generated GLB, suggested category, student-friendly category
  reasoning, materials, uncertainty, 3 R actions, a recall question, and optional
  AI help and 3D/AR exploration. Local bin rules are distinguished from material
  classification. Unverified AI sorting suggestions sit behind an explicit disclosure.
- **Learning while generating:** the suggested category and its explanation appear
  as soon as image analysis completes, before the GLB finishes. The material
  guide remains accessible if 3D generation fails, and the capture can be retried.
- **Settings:** optional first name stored only on the device and a USB connection
  check. The Android app connects to the PC automatically without a hosted URL.

Learning content is in `src/data/learning.js`; local review/quiz progress uses
`learning_progress`. Material guides provide general educational advice and link
to [EPA recycling basics](https://www.epa.gov/recycle/how-do-i-recycle-common-recyclables).
Follow school/local collection instructions. Colors are visual learning cues, not
universal bin standards. AI-generated identifications remain suggestions.

### Better electronics recognition and model detail

The camera snapshot now matches the visible preview crop. Photos retain up to
1536 pixels on the longest side, with compression capped at 1.8 million encoded
characters per view. Keep one item in the frame; add side/back or open-lid views
to show ports, charging contacts, seams and other identifying details.

For CMF Buds, enter **CMF Buds charging case** as the hint. If you know it is the
actual device, select **I know this is an electronic device or charging case**.
This is an explicit user confirmation, kept separate from photographic evidence.
Do not select it for an empty retail box or a separate protective cover. Electronic
devices are taught as E-Waste even when their outer shell is plastic. A logo or
hinge alone does not establish that an unknown object is electronic. Low-confidence
identifications pause before modeling and request a clearer view.

The Blender brief specifies each visible part, proportions, placement, observed
colors and materials. Code must build those named parts, preserving open/closed
state and excluding unseen internals. Missing parts trigger a bounded repair.
The 3D viewer uses balanced lighting and a local reflection map so plastics and
metal are easier to distinguish without downloading an environment image.
Rescan an item to generate a model with these improvements; existing GLBs remain
as originally generated.

## Windows setup

Install Node.js, Python 3.11+ and Android Studio with Android SDK platform-tools.
Open PowerShell in `D:\arvr_project`:

```powershell
npm install
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m backend.install_blender
```

The Blender installer downloads the official portable Windows 4.5 LTS build,
verifies SHA-256 and supports interrupted download recovery. No global Blender
installation is needed. To use an existing Blender installation, set
`BLENDER_PATH=C:/path/to/blender.exe` in the backend environment file.

If `backend/.env` does not exist, copy `backend/.env.example` to `backend/.env`.
Preserve an existing `.env` when updating the app. Edit it locally:

```dotenv
AI_PROVIDER_ORDER=reka,groq,gemini
REKA_API_KEY=your_private_Reka_key
REKA_VISION_MODEL=glm5.3-flash
REKA_CODE_MODEL=glm5.3-flash
GROQ_API_KEY=your_private_Groq_key
GROQ_VISION_MODEL=qwen/qwen3.8-27b
GROQ_CODE_MODEL=qwen/qwen3.8-27b
GEMINI_API_KEY=your_private_Gemini_key
GEMINI_VISION_MODEL=gemini-3.5-flash-lite
GEMINI_CODE_MODEL=gemini-3.5-flash-lite
BLENDER_PATH=
BLENDER_TIMEOUT_SECONDS=120
```

`backend/.env`, generated captures/scripts, and the portable runtime are ignored
by source control and are excluded from Android builds. Never put keys in
`VITE_*` variables, JavaScript, APK files or chat. Restart the backend after
editing its environment file.

At least one configured provider must have model access and sufficient quota or
credit. If all three fail, the app lists their safe failure reasons and offers
image retry. A 403 response means account/key/permission access needs attention;
a 429 can mean rate limits or exhausted account credit. Provider fallback cannot
remove those providers' account limits. Replace keys locally and restart the
backend after configuration changes. Never share secret keys in chat.

## Run/update the existing app with USB and Android Studio

1. For local development, connect the phone by USB, unlock it, enable Developer
   options → USB debugging, and allow this PC if Android prompts.
2. In the project PowerShell terminal, run:

   ```powershell
   npm run android:usb
   npm run android:sync
   npm run android:open
   ```

3. Android Studio opens the existing `android` project. Select the connected
   phone and use **Run app**. This updates the installed app and preserves its
   data. After later frontend edits, run `npm run android:sync` before Run again.
4. The USB helper starts the PC backend in a hidden background process and runs
   `adb reverse tcp:18000 tcp:8000`. Android automatically uses
   `http://127.0.0.1:18000`, which reaches PC port 8000 through ADB. The separate
   phone port avoids conflicts with services already using phone port 8000.
   Use **Settings →
   Scan connection → Check USB connection** if needed. The phone and PC do
   not need matching Wi-Fi networks. The PC needs internet for AI provider calls.
5. USB development requires the cable and PC to stay connected. Re-run
   `npm run android:usb` after reconnecting the cable.
   If upgrading from the old port 8000 app, run `npm run android:sync` and use
   Android Studio **Run app** once to install the updated connection address.
6. Tap **Scan an item** on Home. Capture a photo or choose one; add extra views
   under **Add more views or local context**. On success review the category,
   explore the 3D item and learn reduce/reuse/recycle actions. Saved discoveries
   are in **Notebook**; optional AR is available from the item lesson.

For more than one device:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start-usb.ps1 -DeviceSerial YOUR_DEVICE_SERIAL
```

The background server PID and logs are in `backend/data/server.pid`,
`server.stdout.log`, and `server.stderr.log`. To reload backend code/config,
stop this project's server in its terminal or stop its recorded PID, then run
`npm run android:usb` again. The helper can replace an older API version that it
started. It does not stop unrelated programs using port 8000.

USB mode binds the backend to PC loopback. LAN/remote operation requires an
explicit reachable backend URL and a separately secured server deployment.
Remote mode adds private-instance bearer access and signed GLB links. It is a
shared notebook for authorized devices, not a multi-tenant account system.
See the deployment guide before exposing any server to the internet.

## Browser development

```powershell
npm run backend
# In a second terminal:
npm run dev
```

Open the Vite URL. Vite proxies `/api` and `/generated_models` to the PC backend.
For the Android emulator use `http://10.0.2.2:8000` in Scan connection settings.

## Project structure

```text
src/
  App.jsx                         scan results and generated-model AR flow
  pages/Dashboard.jsx             student home, scan, 3 Rs and material discovery
  pages/RecycleAI.jsx              backend-only AI chat with fallback
  components/DynamicModelGenerator.jsx  camera/upload, reference views, progress/retry
  components/BackendSettings.jsx  native USB status/check and browser settings
  components/ModelViewer.jsx      GLB loading, framing, material preservation
  components/ModelLighting.jsx    shared local reflection map and balanced lighting
  components/ItemLesson.jsx       category explanation, 3 Rs, recall and GLB
  components/LearningUI.jsx       shared material badges and learning UI
  pages/Notebook.jsx              saved discoveries and real progress
  pages/Explore.jsx               offline material guides
  pages/Learn.jsx                 functioning sorting quiz and 3 R lessons
  data/learning.js                categories, lesson text and progress storage
  components/ARScene.jsx          focused 3D/camera view and optional WebXR
  components/SurfaceAR.jsx        WebXR hit testing and placement
  utils/apiConfig.js              backend URL, requests, job polling/resume
  utils/useDeviceCamera.js        permission/lifecycle/readiness handling
  utils/captureImage.js           camera/upload image preparation
backend/
  server.py                       FastAPI, jobs, storage, GLB routes, chat/tips
  settings.py                     backend-only configuration
  access.py                       private-instance auth and signed GLB links
  configure_remote.py             generate a separate app access code locally
  ai_client.py                    Reka/Groq/Gemini adapters and failover
  schemas.py                      analysis/code/tips structured output schemas
  errors.py                       safe user-facing errors
  script_validation.py            Python AST preflight
  sandbox.py                      local Blender discovery and GLB verification
  windows_worker.py               AppContainer and Job Object isolation
  blender_runner.py               trusted optimization/export wrapper
  install_blender.py              official portable Blender installer
  test_pipeline.py                offline pipeline/security/error tests
  test_ai_client.py               provider failover and credential routing tests
  smoke_blender.py                actual local Blender export check
  smoke_quality.py                actual named-part, normals and material checks
  smoke_isolation.py              actual private-file/network/environment probe
  smoke_live.py                   live multi-provider + Blender integration test
  .env.example                   configuration template without credentials
  .env                           private configuration, not distributed
  runtime/                       ignored portable Blender installation
  data/<uuid>/                   ignored per-capture generated artifacts
scripts/start-usb.ps1             PC backend + ADB reverse helper
scripts/configure-server.mjs      verify a deployed server and bundle its origin
deploy/                          standalone Windows HTTPS/service setup
android/                         existing Android Studio/Capacitor project
```

Each successful job stores `capture.jpg`, optional `reference_*.jpg`,
`request.json`, `analysis.json`, `candidate_*.py`, `input/model.py`,
`blender.log`, `job.json`, `output/model.glb`, and `output/metrics.json`.
Only completed `model.glb` files are exposed as assets. Captures, environment
files and worker scripts are not publicly served.

## API and verification

| Route | Purpose |
| --- | --- |
| `GET /api/health` | Local prerequisites, API version, configured provider order and stage models |
| `GET /api/connection` | Validate the server access code |
| `POST /api/generate-3d` | New image job; `image`, optional `objectHint`, `municipality`, `referenceImages`, `confirmedElectronics` |
| `GET /api/jobs/{id}` | Stage/progress/error or completed result |
| `POST /api/jobs/{id}/retry` | Retry failed capture as a fresh job |
| `GET /api/models` | Completed model history |
| `GET /generated_models/{id}/model.glb` | Completed GLB |
| `POST /api/chat`, `POST /api/tips` | AI recycling advice with fallback |

```powershell
npm run lint
npm run build
npm run test:connection
node --test scripts/test-capture.mjs
python -m unittest backend.test_pipeline backend.test_ai_client backend.test_access -v
python -m backend.smoke_blender
python -m backend.smoke_quality
python -m backend.smoke_isolation
# Live test; requires provider quota/credit and model access:
python -m backend.smoke_live C:/path/to/object.jpg
# Test a known electronic device with another view:
python -m backend.smoke_live C:/path/to/case.jpg --hint "CMF Buds charging case" --reference C:/path/to/side.jpg --confirmed-electronics --expect-category E-Waste
# Without an image argument it uses a synthetic test photograph.
```

Failure handling covers invalid images, oversized requests, queue capacity,
missing credentials/Blender, authentication/model-access/billing errors, transient
provider errors, refused/truncated responses, rejected Python, Blender timeouts,
and missing/invalid GLBs. UI retry retains the captured image. Pending generator
jobs resume polling after reopening the generator. Stored unfinished jobs become
retryable failures after backend restart.

## Accuracy and AR limits

The generated geometry is an AI procedural approximation, not a measured 3D
scan. Several sharp views improve visible shape, color and feature matching;
one photo cannot reveal hidden surfaces or establish exact dimensions. Materials
and color estimates also depend on lighting. This pipeline does not perform
photogrammetry, Gaussian splatting, or continuous 30 FPS object detection.

WebXR surface placement is used where the browser supports immersive AR and hit
testing. Android's Capacitor WebView can lack those features; then the app uses
the camera overlay viewer. That mode does not promise physical floor/table
anchoring. Native ARCore tracking requires additional Android integration.

Composite items retain composite/uncertain sorting guidance rather than being
forced into an unsuitable single-material bin. Municipal collection rules still
need local verification. The dashboard now focuses on scanning, generated
history and RecycleAI; promotional duplicates and unsupported accuracy/scan
statistics were removed.
