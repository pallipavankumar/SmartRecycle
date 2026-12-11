import { useEffect, useState } from "react";
import { Capacitor } from "@capacitor/core";
import {
  apiRequest,
  getBackendBaseUrl,
  getServerAccessToken,
  hasBackendConnection,
  setCustomBackendUrl,
  USB_BACKEND_URL,
} from "../utils/apiConfig";
import { normalizeBackendUrl } from "../utils/backendConnection";

function healthMessage(health, usb = false) {
  if (health.apiVersion !== 6)
    throw new Error(
      "This server needs an app update. Contact the person who manages it."
    );
  if (health.generationReady)
    return usb
      ? "USB connected. Blender is ready and AI providers are configured on your PC."
      : "Ready to scan. The 3D builder is ready and AI providers are configured.";
  if (usb)
    return "PC connected. Check the AI provider configuration and Blender installation on your PC before scanning.";
  return "Connected, but scanning is not ready. The server administrator needs to check its AI service or Blender installation.";
}

export default function BackendSettings() {
  const native = Capacitor.isNativePlatform();
  const [url, setUrl] = useState(getBackendBaseUrl);
  const [token, setToken] = useState(getServerAccessToken);
  const [message, setMessage] = useState("");
  const [testing, setTesting] = useState(false);
  const [connected, setConnected] = useState(false);
  const [needsAccess, setNeedsAccess] = useState(false);
  useEffect(() => {
    if (!hasBackendConnection()) {
      setMessage(
        "Online scanning needs a hosted server. Once set up, it works on Wi-Fi or mobile data without your laptop."
      );
      return;
    }
    const controller = new AbortController();
    setMessage(native ? "Checking USB connection…" : "Checking service…");
    apiRequest("/api/health", { signal: controller.signal, timeout: 6000 })
      .then((health) => {
        setNeedsAccess(Boolean(health.authenticationRequired));
        if (health.authenticationRequired && !getServerAccessToken()) {
          setMessage("Server found. Enter your server access code to connect.");
          return;
        }
        return apiRequest("/api/connection", {
          signal: controller.signal,
          timeout: 6000,
        }).then(() => {
          setMessage(healthMessage(health, native));
          setConnected(health.generationReady);
        });
      })
      .catch((error) => {
        if (error.name !== "AbortError") setMessage(error.message);
      });
    return () => controller.abort();
  }, [native]);
  const save = async (event, selectedUrl = url, usb = false) => {
    event?.preventDefault();
    setTesting(true);
    setConnected(false);
    setMessage(
      usb || native ? "Checking USB connection…" : "Checking service…"
    );
    try {
      const base = normalizeBackendUrl(selectedUrl);
      const selectedToken = usb ? getServerAccessToken(base) : token.trim();
      if (!base && Capacitor.isNativePlatform())
        throw new Error("Enter the HTTPS address of your hosted server.");
      const health = await apiRequest("/api/health", {
        base,
        token: "",
        timeout: 8000,
      });
      setNeedsAccess(Boolean(health.authenticationRequired));
      if (health.authenticationRequired && !selectedToken)
        throw new Error(
          "Server found. Enter its address and server access code below."
        );
      await apiRequest("/api/connection", {
        base,
        token: selectedToken,
        timeout: 8000,
      });
      const status = healthMessage(health, usb || native);
      setCustomBackendUrl(base, { usb, token: selectedToken });
      setUrl(base);
      setToken(selectedToken);
      setConnected(health.generationReady);
      setMessage(status);
    } catch (error) {
      setMessage(error.message);
    } finally {
      setTesting(false);
    }
  };
  if (native) {
    return (
      <section className="card backend-settings">
        <div className="connection-status">
          <span className={`status-dot ${connected ? "online" : ""}`} />
          <span>
            {connected ? "USB connection ready" : "Connect to your PC by USB"}
          </span>
        </div>
        <p role="status">{message}</p>
        <button
          className="btn-primary"
          disabled={testing}
          onClick={() => save(null, USB_BACKEND_URL, true)}
        >
          {testing ? "Checking…" : "Check USB connection"}
        </button>
        <details>
          <summary>USB setup help</summary>
          <p>
            Keep the cable connected and allow USB debugging on the phone. On
            your PC, run <code>npm run android:usb</code>. Keep the PC running
            and connected to the internet while scanning.
          </p>
        </details>
      </section>
    );
  }
  return (
    <section className="card backend-settings">
      <div className="connection-status">
        <span className={`status-dot ${connected ? "online" : ""}`} />
        <span>{connected ? "Ready to discover" : "Online scan service"}</span>
      </div>
      <p role="status">{message}</p>
      <form onSubmit={save}>
        <label className="field" htmlFor="backend-url">
          Server address
          <input
            id="backend-url"
            type="url"
            value={url}
            onChange={(event) => {
              setUrl(event.target.value);
              setToken("");
              setConnected(false);
            }}
            placeholder="https://models.yourschool.org"
            autoCapitalize="none"
            autoCorrect="off"
          />
        </label>
        <label className="field" htmlFor="server-access">
          Server access code {needsAccess ? "(required)" : "(if provided)"}
          <input
            id="server-access"
            type="password"
            value={token}
            onChange={(event) => setToken(event.target.value)}
            placeholder="Provided by your server administrator"
            autoComplete="off"
          />
          <small>
            This is a separate app access code. Never enter a Gemini, Groq or
            Reka API key here. Devices sharing a code share saved discoveries.
          </small>
        </label>
        <button type="submit" className="btn-primary" disabled={testing}>
          {testing ? "Checking…" : "Connect to server"}
        </button>
      </form>
      <details>
        <summary>Developer connection</summary>
        <p>
          For testing with Android Studio, USB forwarding is optional. It only
          works while the PC and cable are connected.
        </p>
        <button
          className="btn-secondary"
          disabled={testing}
          onClick={() => save(null, USB_BACKEND_URL, true)}
        >
          Use USB development server
        </button>
      </details>
    </section>
  );
}
