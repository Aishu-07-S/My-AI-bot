
// =====================================
// MY BOT ASSISTANT - CHAT APPLICATION
// =====================================

const userInput = document.getElementById("userInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");

const welcomeScreen = document.getElementById("welcomeScreen");
const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const newChatBtn = document.getElementById("newChatBtn");
const conversationHistoryElement = document.getElementById("conversationHistory");

const root = document.documentElement;
const HISTORY_STORAGE_KEY = "my-bot-assistant-conversations";
const MAX_SAVED_CONVERSATIONS = 20;
let conversations = loadConversations();
let currentConversation = createConversation();

function createConversation() {
    return {
        id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
        title: "New conversation",
        updatedAt: Date.now(),
        messages: []
    };
}

function loadConversations() {
    try {
        const saved = JSON.parse(localStorage.getItem(HISTORY_STORAGE_KEY) || "[]");
        return Array.isArray(saved)
            ? saved.filter(item => item && Array.isArray(item.messages))
            : [];
    } catch (error) {
        console.warn("Could not load saved conversations:", error);
        return [];
    }
}

function saveConversation() {
    if (!currentConversation.messages.length) return;

    currentConversation.updatedAt = Date.now();
    conversations = [
        currentConversation,
        ...conversations.filter(item => item.id !== currentConversation.id)
    ].slice(0, MAX_SAVED_CONVERSATIONS);

    try {
        localStorage.setItem(HISTORY_STORAGE_KEY, JSON.stringify(conversations));
    } catch (error) {
        console.warn("Could not save conversation history:", error);
    }

    renderConversationHistory();
}

function renderConversationHistory() {
    conversationHistoryElement.replaceChildren();

    if (!conversations.length) {
        const empty = document.createElement("p");
        empty.className = "history-empty";
        empty.textContent = "Your conversations will appear here.";
        conversationHistoryElement.appendChild(empty);
        return;
    }

    conversations.forEach(conversation => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "history-item";
        button.classList.toggle("active", conversation.id === currentConversation.id);
        button.title = conversation.title;

        const icon = document.createElement("i");
        icon.setAttribute("data-lucide", "messages-square");

        const title = document.createElement("span");
        title.textContent = conversation.title;

        button.append(icon, title);
        button.addEventListener("click", () => openConversation(conversation.id));
        conversationHistoryElement.appendChild(button);
    });

    refreshIcons();
}

function openConversation(id) {
    const conversation = conversations.find(item => item.id === id);
    if (!conversation) return;

    currentConversation = conversation;
    chatMessages.replaceChildren();
    welcomeScreen.style.display = "none";

    conversation.messages.forEach(message => {
        if (message.role === "user") {
            addUserMessage(message.text);
        } else if (message.role === "assistant") {
            addBotMessage(message.data || { response: message.text, sources: [] });
        }
    });

    renderConversationHistory();
    scrollToBottom();
}

function startNewConversation() {
    currentConversation = createConversation();
    chatMessages.replaceChildren();
    welcomeScreen.style.display = "block";
    userInput.value = "";
    userInput.focus();
    renderConversationHistory();
}


// =====================================
// ICON REFRESH
// =====================================

function refreshIcons() {
    if (window.lucide) {
        lucide.createIcons();
    }
}

refreshIcons();


// =====================================
// LIGHT / DARK MODE
// =====================================

function setTheme(theme) {

    root.setAttribute("data-theme", theme);

    themeIcon.setAttribute(
        "data-lucide",
        theme === "dark" ? "sun" : "moon"
    );

    localStorage.setItem("my-bot-assistant-theme", theme);

    refreshIcons();
}

const savedTheme = localStorage.getItem("my-bot-assistant-theme")
    || localStorage.getItem("nova-theme")
    || "light";

setTheme(savedTheme);

themeToggle.addEventListener("click", () => {

    const currentTheme = root.getAttribute("data-theme");

    setTheme(currentTheme === "light" ? "dark" : "light");

});


// =====================================
// MESSAGE CREATION
// =====================================

function createMessageElement(sender, message) {

    const row = document.createElement("div");

    row.className = `message-row ${
        sender === "user" ? "user-row" : "bot-row"
    }`;

    if (sender === "bot") {

        const avatar = document.createElement("div");

        avatar.className = "bot-avatar";

        const icon = document.createElement("i");

        icon.setAttribute("data-lucide", "sparkles");

        avatar.appendChild(icon);

        row.appendChild(avatar);
    }

    const content = document.createElement("div");

    content.className = "message-content";

    const name = document.createElement("div");

    name.className = "message-name";

    name.textContent = sender === "bot" ? "MY BOT ASSISTANT" : "You";

    const bubble = document.createElement("div");

    bubble.className = "message-bubble";

    bubble.textContent = message;

    content.appendChild(name);
    content.appendChild(bubble);

    row.appendChild(content);

    chatMessages.appendChild(row);

    refreshIcons();

    scrollToBottom();

    return { row, content, bubble };
}


// =====================================
// SHOW USER MESSAGE
// =====================================

function addUserMessage(message) {

    createMessageElement("user", message);
}


// =====================================
// SOURCE CITATIONS
// =====================================

function addSources(content, sources) {

    if (!Array.isArray(sources) || sources.length === 0) {
        return;
    }

    const panel = document.createElement("div");

    panel.className = "source-panel";

    const heading = document.createElement("div");

    heading.className = "source-heading";

    const headingIcon = document.createElement("i");

    headingIcon.setAttribute("data-lucide", "book-open");

    heading.appendChild(headingIcon);

    const headingText = document.createElement("span");

    headingText.textContent = `Sources (${sources.length})`;

    heading.appendChild(headingText);

    panel.appendChild(heading);

    sources.forEach((source, index) => {

        const item = document.createElement("a");

        item.className = "source-item";

        // Only allow safe external links.
        const url = source.url || "";

        const isExternal = /^https?:\/\//i.test(url);

        if (isExternal) {

            item.href = url;

            item.target = "_blank";

            item.rel = "noopener noreferrer";

        } else {

            item.href = "#";

            item.addEventListener("click", event => {
                event.preventDefault();
            });

        }

        const iconBox = document.createElement("div");

        iconBox.className = "source-icon";

        const icon = document.createElement("i");

        icon.setAttribute("data-lucide", "file-text");

        iconBox.appendChild(icon);

        const details = document.createElement("div");

        details.className = "source-details";

        const title = document.createElement("strong");

        title.textContent =
            source.title || `Knowledge document ${index + 1}`;

        const description = document.createElement("small");

        description.textContent =
            source.excerpt || source.category || "Retrieved knowledge-base information";

        details.appendChild(title);

        details.appendChild(description);

        item.appendChild(iconBox);

        item.appendChild(details);

        panel.appendChild(item);

    });

    content.appendChild(panel);

    refreshIcons();
}


// =====================================
// RESPONSE METADATA
// =====================================

function addMetadata(content, data) {

    const meta = document.createElement("div");

    meta.className = "answer-meta";

    if (data.category) {

        const category = document.createElement("span");

        category.textContent = `Category: ${data.category}`;

        meta.appendChild(category);
    }

    if (typeof data.confidence === "number") {

        const confidence = document.createElement("span");

        const percent = Math.round(data.confidence * 100);

        confidence.textContent = `Similarity: ${percent}%`;

        meta.appendChild(confidence);
    }

    if (meta.children.length > 0) {
        content.appendChild(meta);
    }
}


// =====================================
// COPY RESPONSE
// =====================================

function addCopyButton(content, message) {

    const actions = document.createElement("div");

    actions.className = "message-actions";

    const copyButton = document.createElement("button");

    copyButton.className = "action-btn";

    const icon = document.createElement("i");

    icon.setAttribute("data-lucide", "copy");

    copyButton.appendChild(icon);

    const label = document.createElement("span");

    label.textContent = "Copy response";

    copyButton.appendChild(label);

    copyButton.addEventListener("click", async () => {

        try {

            await navigator.clipboard.writeText(message);

            label.textContent = "Copied!";

            setTimeout(() => {
                label.textContent = "Copy response";
            }, 1500);

        } catch (error) {

            label.textContent = "Copy unavailable";

        }

    });

    actions.appendChild(copyButton);

    content.appendChild(actions);

    refreshIcons();
}


// =====================================
// DISPLAY BOT RESPONSE
// =====================================

function addBotMessage(data) {

    const message = data.response ||
        "I couldn't generate a response. Please try again.";

    const elements = createMessageElement("bot", message);

    addSources(elements.content, data.sources);

    addMetadata(elements.content, data);

    addCopyButton(elements.content, message);

    scrollToBottom();
}


// =====================================
// TYPING INDICATOR
// =====================================

function showTypingIndicator() {

    const elements = createMessageElement("bot", "");

    const typing = document.createElement("div");

    typing.className = "typing-indicator";

    for (let i = 0; i < 3; i++) {

        const dot = document.createElement("span");

        typing.appendChild(dot);
    }

    elements.bubble.appendChild(typing);

    return elements.row;
}


// =====================================
// SCROLL TO BOTTOM
// =====================================

function scrollToBottom() {

    const chatArea = document.getElementById("chatArea");

    chatArea.scrollTo({
        top: chatArea.scrollHeight,
        behavior: "smooth"
    });

}


// =====================================
// SEND MESSAGE TO FLASK
// =====================================

async function sendMessage(text = null) {

    const message = (text ?? userInput.value).trim();

    if (!message || sendButton.disabled) {
        return;
    }

    welcomeScreen.style.display = "none";

    addUserMessage(message);

    currentConversation.messages.push({ role: "user", text: message });
    if (currentConversation.messages.filter(item => item.role === "user").length === 1) {
        currentConversation.title = message.length > 32
            ? `${message.slice(0, 32).trim()}…`
            : message;
    }
    saveConversation();

    userInput.value = "";

    userInput.style.height = "auto";

    sendButton.disabled = true;

    const typingElement = showTypingIndicator();

    const controller = new AbortController();

    const timeout = setTimeout(() => {
        controller.abort();
    }, 30000);

    try {

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message,
                top_k: 3
            }),

            signal: controller.signal

        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Unable to process your question."
            );

        }

        typingElement.remove();

        addBotMessage(data);
        currentConversation.messages.push({
            role: "assistant",
            text: data.response || "",
            data
        });
        saveConversation();

    }

    catch (error) {

        typingElement.remove();

        const errorMessage = error.name === "AbortError"
            ? "The request took too long. Please try again."
            : "I'm having trouble connecting to the support service. Please try again.";

        const errorResponse = {
            response: errorMessage,
            category: "system",
            matched: false,
            sources: []
        };
        addBotMessage(errorResponse);
        currentConversation.messages.push({
            role: "assistant",
            text: errorMessage,
            data: errorResponse
        });
        saveConversation();

        console.error("Chat error:", error);

    }

    finally {

        clearTimeout(timeout);

        sendButton.disabled = false;

        userInput.focus();

    }

}


// =====================================
// SEND BUTTON
// =====================================

sendButton.addEventListener("click", () => {
    sendMessage();
});


// =====================================
// ENTER KEY TO SEND
// SHIFT + ENTER FOR NEW LINE
// =====================================

userInput.addEventListener("keydown", event => {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        sendMessage();
    }

});


// =====================================
// AUTO RESIZE TEXTAREA
// =====================================

userInput.addEventListener("input", () => {

    userInput.style.height = "auto";

    userInput.style.height =
        Math.min(userInput.scrollHeight, 120) + "px";

});


// =====================================
// SUGGESTED QUESTIONS
// =====================================

document.querySelectorAll(".suggestion-card").forEach(button => {

    button.addEventListener("click", () => {

        const question = button.dataset.question;

        sendMessage(question);

    });

});


// =====================================
// NEW CHAT
// =====================================

newChatBtn.addEventListener("click", () => {
    startNewConversation();
});


// =====================================
// MOBILE SIDEBAR
// =====================================

const menuBtn = document.getElementById("menuBtn");

const sidebar = document.getElementById("sidebar");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");

function setMenuOpen(isOpen) {
    const isMobile = window.matchMedia("(max-width: 850px)").matches;

    if (isMobile) {
        sidebar.classList.toggle("open", isOpen);
        sidebarBackdrop.classList.toggle("visible", isOpen);
    } else {
        sidebar.classList.toggle("is-collapsed", !isOpen);
    }

    menuBtn.setAttribute("aria-expanded", String(isOpen));
    menuBtn.setAttribute("aria-label", isOpen ? "Close menu" : "Open menu");
}

menuBtn.addEventListener("click", () => {
    const isMobile = window.matchMedia("(max-width: 850px)").matches;
    const isOpen = isMobile
        ? sidebar.classList.contains("open")
        : !sidebar.classList.contains("is-collapsed");

    setMenuOpen(!isOpen);
});

sidebarBackdrop.addEventListener("click", () => setMenuOpen(false));

window.addEventListener("resize", () => {
    sidebar.classList.remove("open");
    sidebarBackdrop.classList.remove("visible");
    sidebar.classList.remove("is-collapsed");
    menuBtn.setAttribute("aria-expanded", "true");
});

// Close sidebar after selecting a navigation item.
document.querySelectorAll(".nav-item").forEach(item => {

    item.addEventListener("click", () => {
        if (window.matchMedia("(max-width: 850px)").matches) {
            setMenuOpen(false);
        }
    });

});


// INITIALIZE
userInput.focus();

renderConversationHistory();

refreshIcons();
