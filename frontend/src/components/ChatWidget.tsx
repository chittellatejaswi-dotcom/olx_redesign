import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { ApiError } from "../api/client";
import { chatApi } from "../api/endpoints";
import type { AdSuggestion } from "../api/types";
import { formatPrice } from "../utils/format";

export const OPEN_CHAT_EVENT = "askzo:open-chat";

interface Message {
  role: "user" | "bot";
  text: string;
  ads?: AdSuggestion[];
}

const SUGGESTIONS: [label: string, message: string][] = [
  ["Mobiles under 30k", "Show me mobiles under 30000"],
  ["Bikes in Delhi", "Bikes in Delhi"],
  ["Latest ads", "Show latest ads"],
  ["How to sell", "How do I sell?"],
  ["Payments", "How does payment work?"],
];

const WELCOME: Message = {
  role: "bot",
  text: 'Hi! Tell me what you\'re looking for, e.g. "phones under 30k" or "bikes in Delhi".',
};

export function ChatWidget() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([WELCOME]);
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const openChat = () => setOpen(true);
    window.addEventListener(OPEN_CHAT_EVENT, openChat);
    return () => window.removeEventListener(OPEN_CHAT_EVENT, openChat);
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [messages, open]);

  async function send(text: string) {
    const message = text.trim();
    if (!message || pending) return;
    setMessages((m) => [...m, { role: "user", text: message }]);
    setInput("");
    setPending(true);
    try {
      const reply = await chatApi.ask(message);
      setMessages((m) => [...m, { role: "bot", text: reply.reply, ads: reply.ads }]);
    } catch (e) {
      const text = e instanceof ApiError ? e.message : "Sorry, something went wrong.";
      setMessages((m) => [...m, { role: "bot", text }]);
    } finally {
      setPending(false);
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    void send(input);
  }

  return (
    <div className="chatbot">
      {!open && (
        <button type="button" className="chat-toggle" aria-expanded={false} onClick={() => setOpen(true)}>
          Ask Assistant
        </button>
      )}
      {open && (
        <section className="chat-panel" aria-label="Askzo assistant">
          <div className="chat-header">
            <strong>Askzo Assistant</strong>
            <button type="button" className="chat-close" aria-label="Close chat" onClick={() => setOpen(false)}>
              &times;
            </button>
          </div>
          <div className="chat-messages" aria-live="polite">
            {messages.map((m, i) => (
              <div key={i} className={`chat-msg chat-${m.role}`}>
                <p>{m.text}</p>
                {m.ads?.map((ad) => (
                  <Link key={ad.id} to={`/ads/${ad.id}`} className="chat-ad" onClick={() => setOpen(false)}>
                    <strong>{ad.title}</strong>
                    <span>
                      {formatPrice(ad.price)} &middot; {ad.city}
                    </span>
                  </Link>
                ))}
              </div>
            ))}
            {pending && <div className="chat-msg chat-bot chat-typing">Thinking…</div>}
            <div ref={endRef} />
          </div>
          <div className="chat-suggestions">
            {SUGGESTIONS.map(([label, message]) => (
              <button key={label} type="button" className="chip" onClick={() => void send(message)}>
                {label}
              </button>
            ))}
          </div>
          <form className="chat-form" onSubmit={onSubmit}>
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              maxLength={500}
              autoComplete="off"
              placeholder="Ask me what you're looking for..."
              aria-label="Message"
              required
            />
            <button type="submit" disabled={pending}>
              Send
            </button>
          </form>
        </section>
      )}
    </div>
  );
}
