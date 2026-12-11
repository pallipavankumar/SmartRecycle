import assert from "node:assert/strict";
import test from "node:test";
import { visibleCameraRect } from "../src/utils/captureImage.js";

test("landscape camera crop matches a square phone preview", () => {
  assert.deepEqual(visibleCameraRect(1920, 1080, 400, 400), {
    x: 420,
    y: 0,
    width: 1080,
    height: 1080,
  });
});
test("portrait camera crop excludes background outside the preview", () => {
  assert.deepEqual(visibleCameraRect(1080, 1920, 400, 400), {
    x: 0,
    y: 420,
    width: 1080,
    height: 1080,
  });
});
test("same-aspect and unavailable preview dimensions preserve the camera frame", () => {
  const full = { x: 0, y: 0, width: 1920, height: 1080 };
  assert.deepEqual(visibleCameraRect(1920, 1080, 960, 540), full);
  assert.deepEqual(visibleCameraRect(1920, 1080, 0, 0), full);
});
