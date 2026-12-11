import { parseChatReply } from "../utils/chatReply";

function InlineText({ text }) {
  return text.split(/(\*\*[^*]+\*\*|__[^_]+__)/g).map((part, index) =>
    /^(\*\*|__)/.test(part) ? (
      <strong key={index}>{part.slice(2, -2)}</strong>
    ) : part
  );
}

export default function ChatReply({ text }) {
  return (
    <div className="chat-answer">
      {parseChatReply(text).map((block, index) => {
        if (block.type === "paragraph") {
          return <p key={index}><InlineText text={block.text} /></p>;
        }
        const List = block.type === "ordered" ? "ol" : "ul";
        return (
          <List key={index}>
            {block.items.map((item, itemIndex) => (
              <li key={itemIndex}><InlineText text={item} /></li>
            ))}
          </List>
        );
      })}
    </div>
  );
}
