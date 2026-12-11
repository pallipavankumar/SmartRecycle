import { writeFile } from "node:fs/promises";
import { normalizeBackendUrl } from "../src/utils/backendConnection.js";

const base = normalizeBackendUrl(process.argv[2] || "");
if (
  !base ||
  new URL(base).protocol !== "https:" ||
  ["localhost", "127.0.0.1", "[::1]"].includes(new URL(base).hostname)
) {
  throw new Error(
    "Usage: npm run android:server -- https://YOUR-DEPLOYED-SERVER"
  );
}
const response = await fetch(`${base}/api/health`, {
  signal: AbortSignal.timeout(15000),
});
if (!response.ok)
  throw new Error(`Server health check failed: HTTP ${response.status}`);
const health = await response.json();
if (
  health.apiVersion !== 6 ||
  !health.generationReady ||
  !health.authenticationRequired
) {
  throw new Error(
    "Deploy API v6 with working AI, isolated Blender and server authentication before configuring the app."
  );
}
await writeFile(
  new URL("../.env.production.local", import.meta.url),
  `# Public origin only; no credentials\nVITE_BACKEND_URL=${base}\n`
);
console.log(
  "Verified online service. Production Android builds will use:",
  base
);
console.log(
  "Run npm run android:sync, then Run in Android Studio. Enter the separate server access code in phone Settings once."
);
