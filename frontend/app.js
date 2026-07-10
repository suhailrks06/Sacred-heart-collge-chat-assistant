  document.addEventListener("DOMContentLoaded", async () => {

    const sleep = ms => new Promise(r => setTimeout(r, ms));
    const API = "http://localhost:8000";

    /* ================= ELEMENTS ================= */
    const textarea    = document.getElementById("msg");
    const sendBtn     = document.getElementById("sendBtn");
    const chat        = document.getElementById("messages");
    const hero        = document.getElementById("heroWrapper");

    const sidebar     = document.querySelector(".sidebar");
    const toggleBtn   = document.getElementById("toggleSidebar");
    const overlay     = document.getElementById("sidebarOverlay");
    const sessionList = document.getElementById("sessionList");

    const agentBox    = document.getElementById("agentStatus");
    const agentLabel  = document.getElementById("agentStateLabel");

    let activeSession = localStorage.getItem("activeSession");
    let titleSetForSession = false;

    /* ================= HERO ================= */
    function showHero(show) {
      hero.classList.toggle("hidden", !show);
    }

    /* ================= AGENT ================= */
    function setAgent(state, label) {
      agentBox.className = `agent state-${state}`;
      agentLabel.textContent = label;

      // force repaint (Chrome/Safari fix)
      agentBox.style.display = "none";
      agentBox.offsetHeight;
      agentBox.style.display = "";
    }

    /* ================= SIDEBAR ================= */
    function openSidebar() {
      sidebar.classList.add("open");
      overlay.classList.add("show");
    }

    function closeSidebar() {
      sidebar.classList.remove("open");
      overlay.classList.remove("show");
    }

    toggleBtn.onclick = (e) => {
      e.stopPropagation();
      sidebar.classList.contains("open") ? closeSidebar() : openSidebar();
    };

    overlay.onclick = closeSidebar;
    window.addEventListener("resize", closeSidebar);

    /* ================= AUTO TITLE ================= */
    function generateAutoTitle(text) {
      return text
        .replace(/\s+/g, " ")
        .trim()
        .split(" ")
        .slice(0, 6)
        .join(" ")
        .replace(/^\w/, c => c.toUpperCase());
    }

    async function setSessionTitle(id, title) {
      try {
        await fetch(`${API}/session/title/${id}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ title })
        });
      } catch {}
    }

    /* ================= RESPONSE FORMAT ================= */
    function formatResponse(text) {
      if (!text) return "";

      return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/```([\s\S]*?)```/g, "<pre><code>$1</code></pre>")
        .replace(/`([^`]+)`/g, "<code>$1</code>")
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/\n/g, "<br>");
    }

    /* ================= SESSION ITEM ================= */
    function createSessionItem(session) {
      const item = document.createElement("div");
      item.className = "chat-item" + (session.id === activeSession ? " active" : "");

      item.innerHTML = `
        <span class="chat-title">${session.title || "New Chat"}</span>
        <button class="chat-menu-btn">⋯</button>
        <div class="chat-menu">
          <button class="menu-rename">Rename</button>
          <button class="menu-delete danger">Delete</button>
        </div>
      `;

      item.onclick = (e) => {
        if (e.target.closest(".chat-menu")) return;
        loadSession(session.id);
      };

      const menuBtn = item.querySelector(".chat-menu-btn");
      const menu = item.querySelector(".chat-menu");

      menuBtn.onclick = (e) => {
        e.stopPropagation();
        document.querySelectorAll(".chat-menu").forEach(m => m.style.display = "none");
        menu.style.display = "block";
      };

      item.querySelector(".menu-rename").onclick = async () => {
        const title = prompt("Rename chat", session.title || "New Chat");
        if (!title) return;
        await setSessionTitle(session.id, title);
        renderSessions();
      };

      item.querySelector(".menu-delete").onclick = async () => {
        if (!confirm("Delete this chat?")) return;
        await fetch(`${API}/session/${session.id}`, { method: "DELETE" });

        if (session.id === activeSession) {
          activeSession = null;
          localStorage.removeItem("activeSession");
          chat.innerHTML = "";
          showHero(true);
        }
        renderSessions();
      };

      return item;
    }

    document.addEventListener("click", () => {
      document.querySelectorAll(".chat-menu").forEach(m => m.style.display = "none");
    });

    /* ================= SESSIONS ================= */
    async function renderSessions() {
      const res = await fetch(`${API}/sessions`);
      const sessions = await res.json();
      sessionList.innerHTML = "";
      sessions.forEach(s => sessionList.appendChild(createSessionItem(s)));
    }

    async function ensureSession() {
      if (activeSession) return;

      const res = await fetch(`${API}/session`, { method: "POST" });
      const data = await res.json();

      activeSession = data.id;
      titleSetForSession = false;
      localStorage.setItem("activeSession", activeSession);

      await renderSessions();
    }

    async function loadSession(id) {
      activeSession = id;
      titleSetForSession = true;
      localStorage.setItem("activeSession", id);

      chat.innerHTML = "";

      const res = await fetch(`${API}/history/${id}`);
      const messages = await res.json();

      if (messages.length) {
        messages.forEach(m => addMessage(m.content, m.role));
        showHero(false);
      } else {
        showHero(true);
      }

      await renderSessions();
      closeSidebar();
    }

    /* ================= NEW CHAT (FIXED) ================= */
    document.querySelector(".new-chat-btn")?.addEventListener("click", async () => {
      activeSession = null;
      titleSetForSession = false;
      localStorage.removeItem("activeSession");

      chat.innerHTML = "";
      showHero(true);

      const res = await fetch(`${API}/session`, { method: "POST" });
      const data = await res.json();

      activeSession = data.id;
      localStorage.setItem("activeSession", activeSession);

      await renderSessions();
      closeSidebar();
    });

    /* ================= RESTORE ================= */
    async function restoreLastSession() {
      if (!activeSession) {
        showHero(true);
        return;
      }

      const res = await fetch(`${API}/history/${activeSession}`);
      const messages = await res.json();

      chat.innerHTML = "";

      if (messages.length) {
        messages.forEach(m => addMessage(m.content, m.role));
        titleSetForSession = true;
        showHero(false);
      } else {
        showHero(true);
      }
    }

    /* ================= MESSAGES ================= */
    function addMessage(text, role) {
      const div = document.createElement("div");
      div.className = `message ${role === "assistant" ? "assistant" : "user"}`;
      div.innerHTML = role === "assistant"
        ? formatResponse(text)
        : text;

      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
      showHero(false);
    }

    /* ================= INPUT ================= */
    textarea.addEventListener("input", () => {
      textarea.style.height = "auto";
      textarea.style.height = Math.min(textarea.scrollHeight, 160) + "px";
      setAgent(textarea.value.trim() ? "listening" : "ready",
              textarea.value.trim() ? "Listening…" : "Ready");
    });

    /* ================= SEND ================= */
    async function sendMessage() {
      await ensureSession();

      const text = textarea.value.trim();
      if (!text) return;

      textarea.value = "";
      textarea.style.height = "auto";

      addMessage(text, "user");

      // Auto title (first message only)
      if (!titleSetForSession) {
        await setSessionTitle(activeSession, generateAutoTitle(text));
        titleSetForSession = true;
        await renderSessions();
      }

      setAgent("thinking", "Thinking…");
      await sleep(5000);

      setAgent("retrieving", "Retrieving knowledge…");
      await sleep(5000);

      setAgent("responding", "Responding…");

      const botDiv = document.createElement("div");
      botDiv.className = "message assistant";
      const wrap = document.createElement("div");
      const cursor = document.createElement("span");
      cursor.textContent = "▍";
      botDiv.append(wrap, cursor);
      chat.appendChild(botDiv);

      let reply = "";

      try {
        const res = await fetch(`${API}/chat/${activeSession}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text })
        });

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
          
        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          reply += decoder.decode(value, { stream: true });
          wrap.innerHTML = formatResponse(reply);
          chat.scrollTop = chat.scrollHeight;
        }
      } catch {
        wrap.textContent = "⚠️ Error";
      } finally {
        cursor.remove();
        setAgent("finalizing", "Finalizing thoughts…");
        await sleep(5000);
        setAgent("ready", "Ready");
      }
    }

    sendBtn.onclick = sendMessage;

    textarea.addEventListener("keydown", e => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });

    /* ================= INIT ================= */
    setAgent("ready", "Ready");
    await renderSessions();
    await restoreLastSession();

  });
  