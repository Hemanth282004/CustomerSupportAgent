
import { useState, useRef, useEffect } from "react";
import "./App.css";

function App() {
  const [message, setMessage] = useState("");

const [messages, setMessages] = useState(() => {
  const savedMessages = localStorage.getItem("customer_chat");

  return savedMessages
    ? JSON.parse(savedMessages).map((msg) => ({
        ...msg,
        time: new Date(msg.time),
      }))
    : [
        {
          role: "bot",
          text: "Hello! Welcome to Customer Support. How can I assist you today?",
          time: new Date(),
        },
      ];
});

useEffect(() => {
  localStorage.setItem("customer_chat", JSON.stringify(messages));
}, [messages]);

  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const customerId = "CUST001";

  // Automatically scroll to the latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  async function handleSend() {
    if (!message.trim() || loading) return;

    const userMessage = message.trim();

    setMessages((prev) => [
      ...prev,
      {
        role: "user",
        text: userMessage,
        time: new Date(),
      },
    ]);

    setMessage("");
    setLoading(true);

    try {
      const response = await fetch("https://customer-support-api.politeocean-dd5ef011.centralindia.azurecontainerapps.io/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          customer_id: customerId,
          customer_message: userMessage,
        }),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        {
          role: "bot",
          text: data.response,
          time: new Date(),
        },
      ]);
    } catch (error) {
      console.error("Chat API error:", error);

      setMessages((prev) => [
        ...prev,
        {
          role: "bot",
          text: "Sorry, something went wrong. Please try again.",
          time: new Date(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header>
        <h1>Customer Support Assistant</h1>
        <p>How can we help you today?</p>
      </header>

      <main className="chat-container">
        <div className="chat-messages">
          {messages.map((msg, index) => (
            <div
              key={index}
              className={`message-wrapper ${msg.role}`}
            >
              <div className={`message ${msg.role}`}>
                {msg.text}
              </div>

              <span className="timestamp">
                {msg.time.toLocaleTimeString([], {
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </span>
            </div>
          ))}

          {loading && (
            <div className="message-wrapper bot">
              <div className="message bot">Thinking...</div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        <div className="chat-input">
          <input
            type="text"
            placeholder="Type your message..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") handleSend();
            }}
          />

          <button onClick={handleSend} disabled={loading}>
            {loading ? "Sending..." : "Send"}
          </button>
        </div>
      </main>
    </div>
  );
}

export default App;
