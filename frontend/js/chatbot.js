import {
    apiRequest,
    showToast
} from "./api.js";


function addMessage(message, sender) {

    const container = document.getElementById("chatMessages");

    const bubble = document.createElement("div");

    bubble.className = `chat-bubble ${sender}`;

    bubble.textContent = message;

    container.appendChild(bubble);

    container.scrollTop = container.scrollHeight;
}


async function sendMessage() {

    const input = document.getElementById("chatInput");

    const question = input.value.trim();

    if (!question) return;

    addMessage(question, "user");

    input.value = "";

    const sendButton = document.getElementById("sendChatBtn");

    sendButton.disabled = true;

    try {
        const result = await apiRequest(
            "/api/chat",
            "POST",
            { question }
        );

        addMessage(
            `[${result.agent.toUpperCase()} AGENT]\n\n${result.answer}`,
            "bot"
        );

    } catch (error) {
        showToast(error.message);
        addMessage("Unable to process your request.", "bot");

    } finally {
        sendButton.disabled = false;
    }
}


export function initializeChatbot() {

    document.getElementById("sendChatBtn")
        .addEventListener("click", sendMessage);

    document.getElementById("chatInput")
        .addEventListener("keydown", event => {

            if (event.key === "Enter") {
                sendMessage();
            }
        });
}