// Parse only paragraphs and lists. React renders all content as text, never HTML.
export function parseChatReply(text) {
  const blocks = [];
  let current = null;
  for (const rawLine of String(text).split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line) { current = null; continue; }
    const bullet = line.match(/^(?:[-*•]\s+|\d+[.)]\s+)(.+)$/);
    if (bullet) {
      const type = /^\d/.test(line) ? "ordered" : "unordered";
      if (current?.type !== type) {
        current = { type, items: [] };
        blocks.push(current);
      }
      current.items.push(bullet[1]);
    } else {
      const content = line.replace(/^#{1,6}\s+/, "");
      if (current?.type === "paragraph") current.text += ` ${content}`;
      else {
        current = { type: "paragraph", text: content };
        blocks.push(current);
      }
    }
  }
  return blocks;
}
