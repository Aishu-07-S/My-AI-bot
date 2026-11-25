const form = document.getElementById("chat-form");
const input = document.getElementById("user-input");
const messagesEl = document.getElementById("chat-messages");
const sendBtn = document.getElementById("send-btn");

function appendMessage(text, sender, sources = []) {
  const bubble = document.createElement("div");
  bubble.className = `message ${sender}-message`;
  bubble.textContent = text;

  if (sender === "bot" && Array.isArray(sources) && sources.length > 0) {
    const meta = document.createElement("div");
    meta.className = "sources";
    meta.textContent = `Sources: ${sources.join(", ")}`;
    bubble.appendChild(meta);
  }

  messagesEl.appendChild(bubble);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return bubble;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = input.value.trim();
  if (!question) return;

  appendMessage(question, "user");
  input.value = "";
  input.disabled = true;
  sendBtn.disabled = true;

  const thinkingBubble = appendMessage("Thinking...", "bot");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: question }),
    });

    const data = await response.json();
    thinkingBubble.remove();

    if (!response.ok) {
      appendMessage(data.error || "Something went wrong.", "bot");
    } else {
      appendMessage(data.reply, "bot", data.sources);
    }
  } catch (err) {
    thinkingBubble.remove();
    appendMessage("Network error while reaching the server.", "bot");
  } finally {
    input.disabled = false;
    sendBtn.disabled = false;
    input.focus();
  }
});