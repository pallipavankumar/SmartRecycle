import { Capacitor } from "@capacitor/core";
import {
  normalizeBackendUrl,
  selectBackendUrl,
  USB_BACKEND_URL,
} from "./backendConnection";
export { USB_BACKEND_URL } from "./backendConnection";

export function getBackendBaseUrl() {
  return selectBackendUrl({
    saved: localStorage.getItem("backend_url") || "",
    bundled: import.meta.env.VITE_BACKEND_URL || "",
    native: Capacitor.isNativePlatform(),
  });
}

export function setCustomBackendUrl(value, { usb = false, token = "" } = {}) {
  const clean = normalizeBackendUrl(value);
  if (clean) localStorage.setItem("backend_url", clean);
  else localStorage.removeItem("backend_url");
  localStorage.setItem("backend_connection_mode", usb ? "usb" : "custom");
  // Server access codes are separate from AI provider keys and bound to one origin.
  const origin =
    clean || normalizeBackendUrl(import.meta.env.VITE_BACKEND_URL || "");
  if (token.trim())
    localStorage.setItem(`server_access:${origin}`, token.trim());
  else localStorage.removeItem(`server_access:${origin}`);
  window.dispatchEvent(new Event("backend-settings-changed"));
}

export function getServerAccessToken(base = getBackendBaseUrl()) {
  return localStorage.getItem(`server_access:${base}`) || "";
}

export function hasBackendConnection() {
  return !Capacitor.isNativePlatform() || Boolean(getBackendBaseUrl());
}

export function getFullAssetUrl(path, base = getBackendBaseUrl()) {
  if (!path) return "";
  if (/^(https?:|blob:)/.test(path)) return path;
  return `${base}${path.startsWith("/") ? "" : "/"}${path}`;
}

export async function apiRequest(
  path,
  {
    body,
    base = getBackendBaseUrl(),
    token = getServerAccessToken(base),
    signal,
    timeout = 20000,
  } = {}
) {
  if (!base && Capacitor.isNativePlatform()) {
    throw new Error(
      "Connect the phone to your PC by USB and check the connection in Settings."
    );
  }
  const controller = new AbortController();
  const abort = () => controller.abort();
  if (signal?.aborted) controller.abort();
  signal?.addEventListener("abort", abort, { once: true });
  const timer = setTimeout(abort, timeout);
  try {
    const response = await fetch(`${base}${path}`, {
      method: body === undefined ? "GET" : "POST",
      headers: {
        ...(body === undefined ? {} : { "Content-Type": "application/json" }),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok)
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : [502, 503, 504].includes(response.status)
          ? "The scan service is temporarily unavailable. Please try again later. Materials and Practice still work offline."
          : `Server returned HTTP ${response.status}.`
      );
    return data;
  } catch (error) {
    if (signal?.aborted)
      throw new DOMException("Generation view closed.", "AbortError");
    if (error.name === "AbortError" || error instanceof TypeError) {
      throw new Error(
        base === USB_BACKEND_URL
          ? "Cannot reach your PC. Reconnect the USB cable, then check the connection in Settings."
          : "The online service is unavailable. Check your internet connection and retry. Materials and Practice still work offline."
      );
    }
    throw error;
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener("abort", abort);
  }
}

function pause(ms, signal) {
  return new Promise((resolve, reject) => {
    if (signal?.aborted)
      return reject(new DOMException("View closed.", "AbortError"));
    const cancel = () => {
      clearTimeout(timer);
      reject(new DOMException("View closed.", "AbortError"));
    };
    const timer = setTimeout(() => {
      signal?.removeEventListener("abort", cancel);
      resolve();
    }, ms);
    signal?.addEventListener("abort", cancel, { once: true });
  });
}

export async function waitForModel(job, base, { onProgress, signal } = {}) {
  localStorage.setItem(
    "pending_model_job",
    JSON.stringify({ jobId: job.jobId, base })
  );
  const deadline = Date.now() + 30 * 60 * 1000;
  let networkFailures = 0;
  while (Date.now() < deadline) {
    if (signal?.aborted) throw new DOMException("View closed.", "AbortError");
    onProgress?.(job);
    if (job.status === "completed") {
      localStorage.removeItem("pending_model_job");
      return {
        ...job.result,
        modelUrl: getFullAssetUrl(job.result.modelUrl, base),
      };
    }
    if (job.status === "failed") {
      localStorage.removeItem("pending_model_job");
      const error = new Error(job.error || "Generation failed. Please retry.");
      error.jobId = job.jobId;
      throw error;
    }
    await pause(1500, signal);
    try {
      job = await apiRequest(`/api/jobs/${job.jobId}`, { base, signal });
      networkFailures = 0;
    } catch (error) {
      if (signal?.aborted || ++networkFailures >= 3) throw error;
    }
  }
  throw new Error(
    "Generation is still pending. Open the generator again to resume checking this job."
  );
}

export async function requestDynamic3DModel(
  image,
  objectHint = "",
  options = {}
) {
  const base = getBackendBaseUrl();
  const job = await apiRequest("/api/generate-3d", {
    base,
    body: {
      image,
      objectHint,
      municipality: options.municipality || "",
      referenceImages: options.referenceImages || [],
      confirmedElectronics: Boolean(options.confirmedElectronics),
    },
    signal: options.signal,
  });
  return waitForModel(job, base, options);
}

export async function resumePendingModel(options = {}) {
  const pending = JSON.parse(
    localStorage.getItem("pending_model_job") || "null"
  );
  if (!pending) return null;
  if (pending.base !== getBackendBaseUrl()) return null; // Never poll an old PC after switching servers.
  const job = await apiRequest(`/api/jobs/${pending.jobId}`, {
    base: pending.base,
    signal: options.signal,
  });
  return waitForModel(job, pending.base, options);
}

export function requestChat(message, history = [], context = "") {
  return apiRequest("/api/chat", {
    body: { message, history: history.slice(-20), context },
    timeout: 400000,
  });
}
