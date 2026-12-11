// Keep the phone's USB listener separate from common on-device port 8000.
// scripts/start-usb.ps1 maps this port to the PC backend on port 8000.
export const USB_BACKEND_URL = "http://127.0.0.1:18000";

export function normalizeBackendUrl(value) {
  const clean = value.trim().replace(/\/+$/, "");
  if (!clean) return "";
  const url = new URL(clean);
  const local = ["localhost", "127.0.0.1", "[::1]", "10.0.2.2"].includes(
    url.hostname
  );
  if (
    !["http:", "https:"].includes(url.protocol) ||
    url.username ||
    url.password ||
    url.search ||
    url.hash ||
    url.pathname !== "/" ||
    (url.protocol !== "https:" && !local)
  ) {
    throw new Error(
      "Use an HTTPS server address, such as https://models.example.com. Local development may use HTTP on localhost."
    );
  }
  return url.origin;
}

export function selectBackendUrl({ saved = "", bundled = "", native = false }) {
  // The Android app uses ADB reverse to reach this PC. Ignore stale cloud settings.
  if (native) return USB_BACKEND_URL;
  try {
    return normalizeBackendUrl(saved || bundled);
  } catch {
    return normalizeBackendUrl(bundled);
  }
}
