// main.js
const API_URL = "http://127.0.0.1:8000/ask";
let sessionId = localStorage.getItem("session_id") || ("sess_" + Math.random().toString(36).substring(2,10));
localStorage.setItem("session_id", sessionId);

const assistInput = document.getElementById("assistInput");
const sendBtn = document.getElementById("sendBtn");
const chatPanel = document.getElementById("chatPanel");
const degradedToggle = document.getElementById("degradedToggle");
const typesPanel = document.getElementById("typesPanel");

// Append chat message
function appendMessage(message, sender="user", meta={}) {
    const bubble = document.createElement("div");
    bubble.className = `chat-bubble mb-2 p-3 rounded-lg max-w-[80%] ${
        sender==="user"
        ? "bg-blue-500 text-white ml-auto"
        : "bg-gray-200 dark:bg-gray-800 text-gray-900 dark:text-gray-100 mr-auto"
    }`;
    bubble.textContent = message;

    // Add meta info for bot (mode + service)
    if(sender==="bot" && meta.mode){
        const info = document.createElement("div");
        info.style.fontSize="0.65rem";
        info.style.marginTop="4px";
        info.style.color="#555";
        info.innerText = `Mode: ${meta.mode} | Service: ${meta.service}`;
        bubble.appendChild(info);
    }

    chatPanel.appendChild(bubble);
    chatPanel.scrollTop = chatPanel.scrollHeight;
}

// Send message to backend
async function sendMessage(msg=null, service=null) {
    const message = msg || assistInput.value.trim();
    if(!message) return;
    appendMessage(message, "user");
    assistInput.value = "";

    const payload = { 
    session_id: sessionId, 
    message: userMessage, 
    degraded: degradedToggle.checked  // reads the toggle
};
    if(service) payload.service_id = service;

    try {
        const res = await fetch(API_URL, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload)
        });
        if(!res.ok) throw new Error("Server error");
        const data = await res.json();
        appendMessage(data.reply, "bot", {mode: data.mode || "rag", service: data.service || "general"});
    } catch(err) {
        console.error(err);
        appendMessage("❌ Unable to reach server.", "bot", {mode:"error", service:"none"});
    }
}

// Event listeners
sendBtn.addEventListener("click", () => sendMessage());
assistInput.addEventListener("keydown", e => { if(e.key==="Enter") sendMessage(); });

// Toggle service panel
document.getElementById("topPill").addEventListener("click", ()=>{
    typesPanel.style.display = typesPanel.style.display === "flex" ? "none" : "flex";
});

// Service buttons
document.querySelectorAll(".type-pill").forEach(btn => {
    btn.addEventListener("click", ()=>{
        sendMessage(`${btn.dataset.val} chatbot`, btn.dataset.val);
        typesPanel.style.display = "none";
        assistInput.focus();
    });
});

// Suggestions
document.querySelectorAll(".suggest-item").forEach(item => {
    item.addEventListener("click", ()=>{
        sendMessage(item.dataset.text);
        assistInput.focus();
    });
});

// Focus input
assistInput.focus();
