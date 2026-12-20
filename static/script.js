
const chatArea = document.getElementById("chatArea");
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const sendButton = document.getElementById("sendButton");
const welcome = document.getElementById("welcome");

let sessionId = localStorage.getItem("healthchat_session");

if (!sessionId) {
    sessionId = crypto.randomUUID();
    localStorage.setItem("healthchat_session", sessionId);
}

function hideWelcome() {
    if (welcome) {
        welcome.style.display = "none";
    }
}

function addMessage(text, sender) {

    hideWelcome();

    const message = document.createElement("div");
    message.className = "message " +
        (sender === "user" ? "user-message" : "bot-message");

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = sender === "user" ? "You" : "✚";

    const content = document.createElement("div");
    content.className = "message-content";

    // Safe text rendering; no HTML execution.
    content.textContent = text;

    if (sender === "user") {
        message.appendChild(content);
        message.appendChild(avatar);
    } else {
        message.appendChild(avatar);
        message.appendChild(content);
    }

    chatArea.appendChild(message);

    chatArea.scrollTop = chatArea.scrollHeight;
}

function showTyping() {

    const typing = document.createElement("div");

    typing.id = "typing";
    typing.className = "typing";
    typing.textContent = "HealthChat is thinking...";

    chatArea.appendChild(typing);

    chatArea.scrollTop = chatArea.scrollHeight;
}

function removeTyping() {

    const typing = document.getElementById("typing");

    if (typing) {
        typing.remove();
    }
}

async function sendMessage(message) {

    message = message.trim();

    if (!message || sendButton.disabled) return;

    addMessage(message, "user");

    userInput.value = "";
    userInput.style.height = "auto";

    sendButton.disabled = true;
    showTyping();

    try {

        const response = await fetch("/chat", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        const data = await response.json();

        removeTyping();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        addMessage(data.reply, "bot");

    } catch (error) {

        removeTyping();

        addMessage(
            "Sorry! " + error.message,
            "bot"
        );

    } finally {

        sendButton.disabled = false;
        userInput.focus();

    }
}

chatForm.addEventListener("submit", function(event) {

    event.preventDefault();

    sendMessage(userInput.value);

});

function sendSuggestion(text) {
    sendMessage(text);
}

async function loadHistory() {

    try {

        const response = await fetch(
            "/history/" + encodeURIComponent(sessionId)
        );

        const data = await response.json();

        if (data.messages && data.messages.length > 0) {

            data.messages.forEach(message => {

                const sender =
                    message.role === "user" ? "user" : "bot";

                addMessage(message.content, sender);

            });

        }

    } catch (error) {
        console.error("Could not load chat history:", error);
    }
}

async function clearChat() {

    if (!confirm("Do you want to clear this chat history?")) {
        return;
    }

    try {

        const response = await fetch("/clear", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                session_id: sessionId
            })
        });

        if (!response.ok) {
            throw new Error("Could not clear chat.");
        }

        chatArea.innerHTML = `
            <div class="welcome" id="welcome">
                <div class="welcome-icon">✚</div>
                <h1>Hello! Welcome to HealthChat</h1>
                <p>Your AI healthcare information assistant.
                How can I help you today?</p>
            </div>
        `;

    } catch (error) {

        alert(error.message);

    }
}

function newChat() {

    sessionId = crypto.randomUUID();

    localStorage.setItem("healthchat_session", sessionId);

    chatArea.innerHTML = `
        <div class="welcome" id="welcome">
            <div class="welcome-icon">✚</div>
            <h1>Hello! Welcome to HealthChat</h1>
            <p>Your AI healthcare information assistant.
            How can I help you today?</p>
        </div>
    `;

    userInput.focus();
}

// Enter sends; Shift + Enter creates a new line.
userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        chatForm.requestSubmit();

    }

});

userInput.addEventListener("input", function() {

    this.style.height = "auto";

    this.style.height =
        Math.min(this.scrollHeight, 130) + "px";

});

loadHistory();
