import { useEffect, useRef, useState } from "react";
import { App as CapacitorApp } from "@capacitor/app";
import { Capacitor } from "@capacitor/core";

export default function useDeviceCamera(videoRef, enabled = true) {
  const streamRef = useRef(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    if (!enabled) return;
    let resumeTimer;
    let listener;
    let disposed = false;
    const resume = () => {
      clearTimeout(resumeTimer);
      resumeTimer = setTimeout(() => {
        if (!disposed) setRevision((value) => value + 1);
      }, 150);
    };
    const visibility = () => {
      if (document.visibilityState === "visible") resume();
      else setReady(false);
    };
    document.addEventListener("visibilitychange", visibility);
    if (Capacitor.isNativePlatform()) {
      CapacitorApp.addListener("appStateChange", ({ isActive }) => {
        if (isActive) resume();
        else setReady(false);
      })
        .then((value) => {
          listener = value;
          if (disposed) value.remove();
        })
        .catch(() => {});
    }
    return () => {
      disposed = true;
      clearTimeout(resumeTimer);
      document.removeEventListener("visibilitychange", visibility);
      listener?.remove();
    };
  }, [enabled]);
  useEffect(() => {
    if (!enabled) return;
    let disposed = false;
    let timer;
    let stream;
    const video = videoRef.current;
    let track;
    setReady(false);
    setError("");
    const loaded = () => {
      if (
        !disposed &&
        video?.videoWidth &&
        video.readyState >= 2 &&
        !video.paused &&
        track?.readyState === "live" &&
        !track.muted
      ) {
        clearTimeout(timer);
        setReady(true);
        setError("");
      }
    };
    const interrupted = () => {
      if (disposed) return;
      setReady(false);
      setError("Camera preview paused. Tap Try camera again to restart it.");
    };
    const start = async () => {
      try {
        if (!navigator.mediaDevices?.getUserMedia)
          throw new Error(
            "Camera needs the installed app or an HTTPS browser page."
          );
        stream = await navigator.mediaDevices.getUserMedia({
          audio: false,
          video: {
            facingMode: { ideal: "environment" },
            width: { ideal: 1920 },
            height: { ideal: 1080 },
          },
        });
        if (disposed)
          return stream.getTracks().forEach((track) => track.stop());
        streamRef.current = stream;
        track = stream.getVideoTracks()[0];
        track?.addEventListener("ended", interrupted);
        track?.addEventListener("mute", interrupted);
        track?.addEventListener("unmute", loaded);
        if (!video)
          throw new Error("Camera preview is not mounted. Tap Restart camera.");
        video.srcObject = stream;
        video.muted = true;
        video.setAttribute("playsinline", "");
        video.addEventListener("loadeddata", loaded);
        video.addEventListener("canplay", loaded);
        video.addEventListener("pause", interrupted);
        timer = setTimeout(() => {
          if (!disposed)
            setError(
              "Camera opened but no preview arrived. Close other camera apps and tap Restart camera. You can also take a photo below."
            );
        }, 10000);
        await video.play();
        loaded();
      } catch (failure) {
        clearTimeout(timer);
        stream?.getTracks().forEach((track) => track.stop());
        if (disposed) return;
        setError(
          failure.name === "NotAllowedError"
            ? "Camera permission denied. Allow Camera for The Recycle App in Android Settings → Apps, then try the camera again."
            : failure.name === "NotReadableError"
            ? "Camera is busy. Close other camera apps, then tap Restart camera."
            : failure.message ||
              "Camera unavailable. Restart it or use Take photo / upload."
        );
      }
    };
    start();
    return () => {
      disposed = true;
      clearTimeout(timer);
      video?.removeEventListener("loadeddata", loaded);
      video?.removeEventListener("canplay", loaded);
      video?.removeEventListener("pause", interrupted);
      track?.removeEventListener("ended", interrupted);
      track?.removeEventListener("mute", interrupted);
      track?.removeEventListener("unmute", loaded);
      stream?.getTracks().forEach((track) => track.stop());
      if (video?.srcObject === stream) video.srcObject = null;
      setReady(false);
    };
  }, [enabled, revision, videoRef]);
  return {
    ready,
    error,
    restart: () => setRevision((value) => value + 1),
    stop: () => {
      streamRef.current?.getTracks().forEach((track) => track.stop());
      setReady(false);
    },
  };
}
