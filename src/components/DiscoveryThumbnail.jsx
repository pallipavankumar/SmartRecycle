import { useState } from "react";
import { Box } from "lucide-react";
import { getCategory } from "../data/learning";
import { getFullAssetUrl } from "../utils/apiConfig";

export default function DiscoveryThumbnail({ model, large = false }) {
  const [failedUrl, setFailedUrl] = useState("");
  const url = getFullAssetUrl(model.thumbnailUrl);
  const category = getCategory(model.category);
  const Icon = category.icon;
  return (
    <span
      className={`discovery-thumbnail ${large ? "large" : ""}`}
      style={{ background: category.tint, color: category.color }}
    >
      {url && failedUrl !== url ? (
        <img
          src={url}
          alt={`Your photo of ${model.objectName}`}
          loading="lazy"
          onError={() => setFailedUrl(url)}
        />
      ) : (
        <Icon size={large ? 40 : 27} strokeWidth={1.4} aria-hidden="true" />
      )}
      {large && (
        <span className="thumbnail-model-mark">
          <Box size={12} /> Saved item
        </span>
      )}
    </span>
  );
}
