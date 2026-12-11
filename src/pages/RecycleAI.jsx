import { useEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { Bot, Send, Sparkles, RefreshCw, Info } from "lucide-react";
import { requestChat } from "../utils/apiConfig";
import { PageHeading } from "../components/LearningUI";
import ChatReply from "../components/ChatReply";

export default function RecycleAI() {
  const location = useLocation();
  const context = location.state?.objectContext || "";
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [messages, setMessages] = useState([]);
  const [error, setError] = useState("");
  const end = useRef(null);
  useEffect(() => {
    end.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [messages, busy]);
  const send = async (text) => {
    if (!text.trim() || busy) return;
    const value = text.trim();
    setInput("");
    setBusy(true);
    setError("");
    const history = messages
      .filter((message) => !message.error)
      .map(({ role, text }) => ({ role, text }));
    setMessages((previous) => [...previous, { role: "user", text: value }]);
    try {
      const response = await requestChat(value, history, context);
      setMessages((previous) => [
        ...previous,
        { role: "model", text: response.text },
      ]);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="page-content chat-page">
      <PageHeading
        eyebrow="CURIOUS? ASK AWAY."
        title="Ask RecycleAI."
      >
        Quick answers to help you sort, reuse and recycle.
      </PageHeading>
      {messages.length === 0 && <div className="chat-intro">
        <Sparkles size={20} color="#638353" style={{ flexShrink: 0 }} />
        <p>
          {context
            ? "Ask about this item’s material, category or next step."
            : "One question. A clear answer. A practical next step."}
        </p>
      </div>}
      <div className="chat-messages" aria-live="polite">
        {messages.map((message, index) => (
          <div
            className={`chat-message ${message.role === "user" ? "user" : ""}`}
            key={index}
          >
            {message.role === "model" && (
              <span className="chat-avatar">
                <Bot size={17} />
              </span>
            )}
            <div className={`chat-bubble ${message.role === "model" ? "assistant" : ""}`}>
              {message.role === "model" ? <ChatReply text={message.text} /> : message.text}
            </div>
          </div>
        ))}
        {busy && (
          <div className="chat-message">
            <span className="chat-avatar">
              <Bot size={17} />
            </span>
            <div
              className="chat-bubble"
              style={{ display: "flex", alignItems: "center", gap: 8 }}
            >
              <RefreshCw size={14} className="animate-spin" />
              Thinking…
            </div>
          </div>
        )}
        <div ref={end} />
      </div>
      {error && (
        <div className="notice error" role="alert">
          <Info size={16} />
          <span>{error}</span>
        </div>
      )}
      <div className="chat-composer">
        <div className="chat-suggestions">
          {(context
            ? [
                "What material clues should I look for?",
                "How could I reuse this item?",
              ]
            : [
                "What are the 3 Rs?",
                "Why are mixed materials tricky?",
                "What do plastic numbers mean?",
              ]
          ).map((prompt) => (
            <button key={prompt} disabled={busy} onClick={() => send(prompt)}>
              {prompt}
            </button>
          ))}
        </div>
        <form
          className="chat-form"
          onSubmit={(event) => {
            event.preventDefault();
            send(input);
          }}
        >
          <input
            aria-label="Your recycling question"
            placeholder="What would you like to learn?"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            maxLength={4000}
            disabled={busy}
          />
          <button
            type="submit"
            aria-label="Send question"
            disabled={busy || !input.trim()}
          >
            <Send size={17} />
          </button>
        </form>
        <small>
          AI can make mistakes. Check uncertain answers with your teacher.
        </small>
      </div>
    </div>
  );
}
