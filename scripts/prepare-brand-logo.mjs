// Package the supplied rectangular logo on a square canvas without cropping it.
import { readFile, writeFile, mkdir } from "node:fs/promises";

const assetDirectory = new URL("../assets/recycle-app/", import.meta.url);
await mkdir(assetDirectory, { recursive: true });
const original = await readFile(new URL("../src/assets/recycle-app-logo.png", import.meta.url));
const squareLogo = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1024" height="1024" viewBox="0 0 1024 1024">
<rect width="1024" height="1024" fill="#000000"/>
<image x="32" y="195" width="960" height="634" preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,${original.toString("base64")}"/>
</svg>`;
await writeFile(new URL("logo.svg", assetDirectory), squareLogo);
console.log("Prepared square icon source with the full supplied logo centered on black.");
