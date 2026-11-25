const form = document.getElementById("chat-form");
const input = document.getElementById("user-input");
const messagesEl = document.getElementById("chat-messages");
const sendBtn = document.getElementById("send-btn");
const clearBtn = document.getElementById("clear-btn");

function appendMessage(text, sender, sources = []) {
  const row = document.createElement("div");
  row.className = `message-row ${sender}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = sender === "user" ? "YOU" : "AI";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  const body = document.createElement("p");
  body.textContent = text;
  bubble.appendChild(body);

  if (sender === "bot") {
    const metaBar = document.createElement("div");
    metaBar.className = "meta-bar";

    const pillWrap = document.createElement("div");
    pillWrap.className = "source-pills";

    if (Array.isArray(sources) && sources.length > 0) {
      sources.forEach((src) => {
        const pill = document.createElement("span");
        pill.className = "source-pill";
        pill.textContent = src;
        pillWrap.appendChild(pill);
      });
    }

    const copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.className = "copy-btn";
    copyBtn.textContent = "Copy";
    copyBtn.addEventListener("click", async () => {
      await navigator.clipboard.writeText(text);
      copyBtn.textContent = "Copied!";
      setTimeout(() => (copyBtn.textContent = "Copy"), 1500);
    });

    metaBar.appendChild(pillWrap);
    metaBar.appendChild(copyBtn);
    bubble.appendChild(metaBar);
  }

  row.appendChild(avatar);
  row.appendChild(bubble);
  messagesEl.appendChild(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return row;
}

function appendTypingIndicator() {
  const row = document.createElement("div");
  row.className = "message-row bot";

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = "AI";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = `<div class="typing-dots"><span></span><span></span><span></span></div>`;

  row.appendChild(avatar);
  row.appendChild(bubble);
  messagesEl.appendChild(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return row;
}

async function sendQuestion(question) {
  const trimmed = question.trim();
  if (!trimmed) return;

  appendMessage(trimmed, "user");
  input.value = "";
  input.disabled = true;
  sendBtn.disabled = true;

  const typingRow = appendTypingIndicator();

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: trimmed }),
    });

    const data = await response.json();
    typingRow.remove();

    if (!response.ok) {
      appendMessage(data.error || "Something went wrong.", "bot");
    } else {
      appendMessage(data.reply, "bot", data.sources);
    }
  } catch (err) {
    typingRow.remove();
    appendMessage("Network error while reaching the server.", "bot");
  } finally {
    input.disabled = false;
    sendBtn.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  sendQuestion(input.value);
});

document.addEventListener("click", (e) => {
  const chip = e.target.closest(".chip");
  if (chip) {
    sendQuestion(chip.dataset.prompt || chip.textContent);
  }
});

clearBtn.addEventListener("click", () => {
  messagesEl.innerHTML = "";
  appendMessage("Conversation cleared. Ask another question from your knowledge base!", "bot");
});