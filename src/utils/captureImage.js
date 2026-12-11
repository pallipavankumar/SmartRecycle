function encodePhoto(canvas) {
  // Keep all four reference views within the backend's 9 MB JSON request limit.
  for (const quality of [0.92, 0.85, 0.75, 0.62]) {
    const encoded = canvas.toDataURL("image/jpeg", quality);
    if (encoded.length <= 1800000) return encoded;
  }
  throw new Error(
    "This photo is too detailed to upload. Move closer to one item and retake it."
  );
}

export function visibleCameraRect(width, height, previewWidth, previewHeight) {
  const aspect =
    previewWidth > 0 && previewHeight > 0
      ? previewWidth / previewHeight
      : width / height;
  const cropWidth = Math.min(width, height * aspect);
  const cropHeight = Math.min(height, width / aspect);
  return {
    x: (width - cropWidth) / 2,
    y: (height - cropHeight) / 2,
    width: cropWidth,
    height: cropHeight,
  };
}

export function captureImage(video) {
  if (!video || video.readyState < 2 || !video.videoWidth)
    throw new Error("Wait for the camera preview before capturing.");
  const canvas = document.createElement("canvas");
  // Match the object-fit: cover preview, rather than sending unseen background outside it.
  const crop = visibleCameraRect(
    video.videoWidth,
    video.videoHeight,
    video.clientWidth,
    video.clientHeight
  );
  const scale = Math.min(1, 1536 / Math.max(crop.width, crop.height));
  canvas.width = Math.max(1, Math.round(crop.width * scale));
  canvas.height = Math.max(1, Math.round(crop.height * scale));
  canvas
    .getContext("2d")
    .drawImage(
      video,
      crop.x,
      crop.y,
      crop.width,
      crop.height,
      0,
      0,
      canvas.width,
      canvas.height
    );
  return encodePhoto(canvas);
}

export async function prepareUploadedImage(file) {
  if (!["image/jpeg", "image/png", "image/webp"].includes(file.type))
    throw new Error("Choose a JPEG, PNG, or WebP image.");
  if (file.size > 20 * 1024 * 1024)
    throw new Error("Choose an image smaller than 20 MB.");
  const bitmap = await createImageBitmap(file);
  const canvas = document.createElement("canvas");
  const scale = Math.min(1, 1536 / Math.max(bitmap.width, bitmap.height));
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  return encodePhoto(canvas);
}
