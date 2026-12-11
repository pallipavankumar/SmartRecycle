import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import {
  normalizeBackendUrl,
  selectBackendUrl,
  USB_BACKEND_URL,
} from "../src/utils/backendConnection.js";

test("USB app address matches the helper's phone port and separate PC port", () => {
  const helper = readFileSync(new URL("./start-usb.ps1", import.meta.url), "utf8");
  const phonePort = helper.match(/\$phonePort\s*=\s*(\d+)/)?.[1];
  assert.ok(phonePort, "The USB helper must declare its phone listener port");
  assert.equal(USB_BACKEND_URL, `http://127.0.0.1:${phonePort}`);
  assert.notEqual(phonePort, "8000", "Avoid the conflicting on-device port");
  assert.ok(helper.includes("'tcp:8000'"), "The PC backend must remain on port 8000");
});

test("installed Android app automatically uses USB without a saved setting", () => {
  assert.equal(selectBackendUrl({ native: true }), USB_BACKEND_URL);
  assert.equal(
    selectBackendUrl({ native: true, saved: USB_BACKEND_URL }),
    USB_BACKEND_URL
  );
  assert.equal(
    selectBackendUrl({ native: true, saved: USB_BACKEND_URL, mode: "usb" }),
    USB_BACKEND_URL
  );
});
test("Android ignores stale hosted URLs and bundled cloud defaults in USB mode", () => {
  const bundled = "https://school.example.org";
  assert.equal(
    selectBackendUrl({ native: true, bundled, saved: USB_BACKEND_URL }),
    USB_BACKEND_URL
  );
  assert.equal(
    selectBackendUrl({
      native: true,
      bundled,
      saved: USB_BACKEND_URL,
      mode: "usb",
    }),
    USB_BACKEND_URL
  );
  assert.equal(selectBackendUrl({ native: true, bundled }), USB_BACKEND_URL);
  assert.equal(
    selectBackendUrl({
      native: true,
      bundled,
      saved: "https://old-server.example.org",
      mode: "custom",
    }),
    USB_BACKEND_URL
  );
  assert.equal(
    selectBackendUrl({
      native: true,
      bundled,
      saved: "http://192.168.0.2:8000",
    }),
    USB_BACKEND_URL
  );
});
test("browser development keeps its same-origin proxy and explicit configuration", () => {
  assert.equal(selectBackendUrl({ native: false }), "");
  assert.equal(
    selectBackendUrl({ saved: "https://school.example.org" }),
    "https://school.example.org"
  );
});
test("remote connections require HTTPS and cannot contain credentials or paths", () => {
  assert.equal(
    normalizeBackendUrl(" https://models.example.org/// "),
    "https://models.example.org"
  );
  assert.equal(normalizeBackendUrl(USB_BACKEND_URL), USB_BACKEND_URL);
  for (const bad of [
    "http://models.example.org",
    "https://user:pass@example.org",
    "https://example.org/path",
    "https://example.org?key=value",
    "https://example.org#fragment",
    "file:///secret",
  ]) {
    assert.throws(() => normalizeBackendUrl(bad));
  }
});
