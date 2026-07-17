/* ==========================================================================
   Email Agent — Dashboard application logic (vanilla JS, no build step)
   ========================================================================== */

const API = {
  inbox: "/api/inbox",
  agentTools: "/api/agent/tools",
  agentRun: "/api/agent/run",
  agentStream: "/api/agent/stream",
  history: (sessionId) => `/api/history/${encodeURIComponent(sessionId)}`,
  templates: "/api/templates",
  preferences: "/api/settings/preferences",
  status: "/api/settings/status",
};

const state = {
  emails: [],
  selectedEmailId: null,
  tools: [],
  templates: [],
  sessionId: "default",
};

/* ---------------------------------------------------------------------- */
/* Theme                                                                    */
/* ---------------------------------------------------------------------- */

function initTheme() {
  const saved = localStorage.getItem("email-agent-theme") || "dark";
  document.documentElement.setAttribute("data-theme", saved);
  updateThemeLabel(saved);

  document.getElementById("theme-toggle").addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme");
    const next = current === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("email-agent-theme", next);
    updateThemeLabel(next);
  });
}

function updateThemeLabel(theme) {
  document.getElementById("theme-label").textContent = theme === "dark" ? "Dark mode" : "Light mode";
}

/* ---------------------------------------------------------------------- */
/* Navigation                                                                */
/* ---------------------------------------------------------------------- */

function initNav() {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });
}

function switchView(view) {
  document.querySelectorAll(".nav-item").forEach((b) => b.classList.toggle("is-active", b.dataset.view === view));
  document.querySelectorAll(".view").forEach((v) => v.classList.toggle("is-active", v.id === `view-${view}`));
  if (view === "history") loadHistory();
  if (view === "templates") loadTemplates();
  if (view === "settings") loadSettings();
}

/* ---------------------------------------------------------------------- */
/* Helpers                                                                   */
/* ---------------------------------------------------------------------- */

function fmtTime(iso) {
  try {
    const d = new Date(iso);
    return d.toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
  } catch {
    return iso;
  }
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

async function apiGet(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`GET ${url} failed: ${res.status}`);
  return res.json();
}

async function apiSend(url, method, body) {
  const res = await fetch(url, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`${method} ${url} failed: ${res.status} ${detail}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

/* ---------------------------------------------------------------------- */
/* Inbox                                                                     */
/* ---------------------------------------------------------------------- */

async function loadInbox() {
  state.emails = await apiGet(API.inbox);
  renderEmailList();
  populateEmailSelect();
}

function renderEmailList() {
  const list = document.getElementById("email-list");
  list.innerHTML = "";
  if (state.emails.length === 0) {
    list.innerHTML = `<li class="manifest-empty">No emails yet. Add a sample email to get started.</li>`;
    return;
  }
  for (const email of state.emails) {
    const li = document.createElement("li");
    li.className = "email-row" + (email.id === state.selectedEmailId ? " is-active" : "");
    li.innerHTML = `
      <div class="email-row-top">
        <span class="email-sender">${escapeHtml(email.sender)}</span>
        <span class="email-time">${fmtTime(email.received_at)}</span>
      </div>
      <div class="email-subject">${escapeHtml(email.subject || "(no subject)")}</div>
      <div class="email-tags">
        <span class="tag status-${email.status}">${email.status}</span>
        <span class="tag category-${email.category}">${email.category}</span>
      </div>
    `;
    li.addEventListener("click", () => selectEmail(email.id));
    list.appendChild(li);
  }
}

function selectEmail(emailId) {
  state.selectedEmailId = emailId;
  renderEmailList();
  renderEmailDetail();
}

function renderEmailDetail() {
  const detail = document.getElementById("email-detail");
  const email = state.emails.find((e) => e.id === state.selectedEmailId);
  if (!email) {
    detail.innerHTML = `<div class="empty-state"><p>Select an email to read it.</p></div>`;
    return;
  }
  detail.innerHTML = `
    <div class="email-detail-header">
      <div>
        <h2 class="email-detail-subject">${escapeHtml(email.subject || "(no subject)")}</h2>
        <div class="email-detail-meta">From ${escapeHtml(email.sender)} to ${escapeHtml(email.recipient)} - ${fmtTime(email.received_at)}</div>
      </div>
      <span class="tag category-${email.category}">${email.category}</span>
    </div>
    <div class="email-detail-body">${escapeHtml(email.body)}</div>
    ${email.summary ? `<div class="email-summary"><strong>Agent summary:</strong> ${escapeHtml(email.summary)}</div>` : ""}
    <div class="email-detail-actions">
      <button class="btn btn-primary btn-small" data-action="reply">Reply with agent</button>
      <button class="btn btn-ghost btn-small" data-action="summarize_email">Summarize</button>
      <button class="btn btn-ghost btn-small" data-action="categorize_email">Categorize</button>
      <button class="btn btn-ghost btn-small" data-action="extract_action_items">Extract action items</button>
      <button class="btn btn-ghost btn-small" data-action="grammar_correction">Fix grammar</button>
      <button class="btn btn-ghost btn-small btn-danger" data-action="delete">Delete</button>
    </div>
  `;

  detail.querySelectorAll("[data-action]").forEach((btn) => {
    btn.addEventListener("click", () => handleEmailAction(email, btn.dataset.action));
  });
}

function handleEmailAction(email, action) {
  if (action === "delete") {
    deleteEmail(email.id);
    return;
  }
  const toolMap = { reply: "reply_email" };
  const tool = toolMap[action] || action;
  switchView("compose");
  document.getElementById("email-select").value = email.id;
  document.getElementById("tool-select").value = tool;
  document.getElementById("instruction").value = defaultInstructionFor(tool, email);
  document.getElementById("instruction").focus();
}

function defaultInstructionFor(tool, email) {
  switch (tool) {
    case "reply_email":
      return `Reply to this email from ${email.sender} about "${email.subject}".`;
    case "summarize_email":
      return "Summarize this email into its key points.";
    case "categorize_email":
      return "Categorize this email.";
    case "extract_action_items":
      return "Extract any action items and deadlines from this email.";
    case "grammar_correction":
      return "Fix any grammar or spelling issues in this email.";
    default:
      return "";
  }
}

async function deleteEmail(emailId) {
  if (!confirm("Delete this email? This cannot be undone.")) return;
  await apiSend(`${API.inbox}/${emailId}`, "DELETE");
  if (state.selectedEmailId === emailId) state.selectedEmailId = null;
  await loadInbox();
  renderEmailDetail();
}

async function addSampleEmail() {
  const samples = [
    { sender: "priya.natarajan@acmecorp.com", subject: "Kickoff meeting notes attached", body: "Hi,\n\nAttached are the notes from today's kickoff. Please review the timeline section and let me know if the milestones look right. We need sign-off by Wednesday.\n\nThanks,\nPriya" },
    { sender: "no-reply@devtools-newsletter.com", subject: "5 features you might have missed this month", body: "This month we shipped dark mode, faster search, and a new API. Read the full changelog on our blog." },
    { sender: "tom@freelance-design.co", subject: "Invoice overdue - action needed", body: "Hi,\n\nJust a reminder that invoice #2291 for $850 is now 10 days overdue. Could you let me know when payment will be sent?\n\nThanks,\nTom" },
  ];
  const pick = samples[Math.floor(Math.random() * samples.length)];
  await apiSend(API.inbox, "POST", { sender: pick.sender, recipient: "me@example.com", subject: pick.subject, body: pick.body });
  await loadInbox();
}

/* ---------------------------------------------------------------------- */
/* Compose + Agent                                                          */
/* ---------------------------------------------------------------------- */

async function loadTools() {
  state.tools = await apiGet(API.agentTools);
  const select = document.getElementById("tool-select");
  for (const tool of state.tools) {
    const opt = document.createElement("option");
    opt.value = tool.name;
    opt.textContent = tool.name.replace(/_/g, " ");
    opt.title = tool.description;
    select.appendChild(opt);
  }
}

function populateEmailSelect() {
  const select = document.getElementById("email-select");
  const current = select.value;
  select.innerHTML = `<option value="">— None —</option>`;
  for (const email of state.emails) {
    const opt = document.createElement("option");
    opt.value = email.id;
    opt.textContent = `${email.sender} — ${email.subject || "(no subject)"}`;
    select.appendChild(opt);
  }
  select.value = current;
}

function resetManifest() {
  const list = document.getElementById("manifest-list");
  list.innerHTML = "";
  document.getElementById("agent-result").hidden = true;
  document.getElementById("agent-result-fields").innerHTML = "";
}

function addManifestItem(type, label, detail) {
  const list = document.getElementById("manifest-list");
  const li = document.createElement("li");
  li.className = `manifest-item type-${type}`;
  li.innerHTML = `<span class="manifest-label">${escapeHtml(label)}</span>${
    detail ? `<span class="manifest-detail">${escapeHtml(detail)}</span>` : ""
  }`;
  list.appendChild(li);
  list.scrollTop = list.scrollHeight;
}

function setAgentStatus(status) {
  const el = document.getElementById("agent-status");
  el.textContent = status;
  el.className = "agent-panel-status" + (status === "running" ? " is-running" : status === "done" ? " is-done" : status === "error" ? " is-error" : "");
}

function renderAgentResult(data) {
  const container = document.getElementById("agent-result-fields");
  const resultBox = document.getElementById("agent-result");
  container.innerHTML = "";
  if (!data || typeof data !== "object") {
    resultBox.hidden = true;
    return;
  }
  for (const [key, value] of Object.entries(data)) {
    const wrap = document.createElement("div");
    wrap.className = "result-field";
    const display = Array.isArray(value) ? value.map((v) => `• ${v}`).join("\n") : String(value);
    wrap.innerHTML = `<div class="result-field-label">${escapeHtml(key.replace(/_/g, " "))}</div><div class="result-field-value">${escapeHtml(display)}</div>`;
    container.appendChild(wrap);
  }
  resultBox.hidden = false;
}

function initComposeForm() {
  const form = document.getElementById("compose-form");
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    runAgent();
  });
  document.getElementById("clear-form-btn").addEventListener("click", () => {
    form.reset();
    resetManifest();
    setAgentStatus("idle");
  });
}

async function runAgent() {
  const instruction = document.getElementById("instruction").value.trim();
  if (!instruction) return;

  const payload = {
    session_id: state.sessionId,
    instruction,
    email_id: document.getElementById("email-select").value || null,
    context: document.getElementById("context").value.trim() || null,
    preferred_tool: document.getElementById("tool-select").value || null,
  };

  const runBtn = document.getElementById("run-agent-btn");
  runBtn.disabled = true;
  resetManifest();
  setAgentStatus("running");

  try {
    const response = await fetch(API.agentStream, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok || !response.body) {
      throw new Error(`Agent stream failed: ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      const chunks = buffer.split("\n\n");
      buffer = chunks.pop() ?? "";

      for (const chunk of chunks) {
        handleSseChunk(chunk);
      }
    }
    setAgentStatus("done");
  } catch (err) {
    console.error(err);
    addManifestItem("error", "Something went wrong", String(err));
    setAgentStatus("error");
  } finally {
    runBtn.disabled = false;
    loadInbox();
  }
}

function handleSseChunk(chunk) {
  const lines = chunk.split("\n");
  let event = "message";
  let dataRaw = "";
  for (const line of lines) {
    if (line.startsWith("event:")) event = line.slice(6).trim();
    if (line.startsWith("data:")) dataRaw += line.slice(5).trim();
  }
  if (!dataRaw) return;

  let data;
  try {
    data = JSON.parse(dataRaw);
  } catch {
    return;
  }

  switch (event) {
    case "status":
      addManifestItem("plan", data.message, "");
      break;
    case "plan":
      addManifestItem("plan", `Goal: ${data.goal}`, data.steps);
      break;
    case "tool_call":
      addManifestItem("tool_call", `Calling tool: ${data.tool}`, "");
      break;
    case "tool_result":
      addManifestItem("tool_result", data.summary, "");
      break;
    case "final":
      addManifestItem("final", "Done", data.summary);
      renderAgentResult(data.data);
      break;
    case "error":
      addManifestItem("error", "Error", data.message);
      break;
    default:
      break;
  }
}

/* ---------------------------------------------------------------------- */
/* History                                                                   */
/* ---------------------------------------------------------------------- */

async function loadHistory() {
  const sessionInput = document.getElementById("session-input");
  sessionInput.value = state.sessionId;
  sessionInput.onchange = () => {
    state.sessionId = sessionInput.value.trim() || "default";
    loadHistory();
  };

  const [conversation, steps] = await Promise.all([
    apiGet(`${API.history(state.sessionId)}/conversation`),
    apiGet(`${API.history(state.sessionId)}/steps`),
  ]);

  const convoList = document.getElementById("conversation-list");
  convoList.innerHTML = conversation.length
    ? conversation.map((m) => `<li class="conversation-turn"><span class="turn-role">${m.role}${m.tool_name ? " · " + m.tool_name : ""}</span>${escapeHtml(m.content)}</li>`).join("")
    : `<li class="manifest-empty">No conversation yet for this session.</li>`;

  const traceList = document.getElementById("trace-list");
  traceList.innerHTML = steps.length
    ? steps.map((s) => `<li class="manifest-item type-${s.step_type}"><span class="manifest-label">${escapeHtml(s.label)}</span>${s.detail ? `<span class="manifest-detail">${escapeHtml(s.detail)}</span>` : ""}</li>`).join("")
    : `<li class="manifest-empty">No agent runs yet for this session.</li>`;
}

/* ---------------------------------------------------------------------- */
/* Templates                                                                 */
/* ---------------------------------------------------------------------- */

async function loadTemplates() {
  state.templates = await apiGet(API.templates);
  renderTemplates();
}

function renderTemplates() {
  const grid = document.getElementById("template-grid");
  const tpl = document.getElementById("template-card-tpl");
  grid.innerHTML = "";
  if (state.templates.length === 0) {
    grid.innerHTML = `<p class="manifest-empty">No templates yet. Create one to get started.</p>`;
    return;
  }
  for (const template of state.templates) {
    const node = tpl.content.cloneNode(true);
    node.querySelector(".template-name").textContent = template.name;
    node.querySelector(".template-tool").textContent = template.tool.replace(/_/g, " ");
    node.querySelector(".template-desc").textContent = template.description;
    node.querySelector(".template-prompt").textContent = template.prompt;
    node.querySelector(".use-template-btn").addEventListener("click", () => useTemplate(template));
    node.querySelector(".delete-template-btn").addEventListener("click", () => deleteTemplate(template.id));
    grid.appendChild(node);
  }
}

function useTemplate(template) {
  switchView("compose");
  document.getElementById("tool-select").value = template.tool;
  document.getElementById("instruction").value = template.prompt;
  document.getElementById("instruction").focus();
}

async function deleteTemplate(templateId) {
  if (!confirm("Delete this template?")) return;
  await apiSend(`${API.templates}/${templateId}`, "DELETE");
  await loadTemplates();
}

async function createTemplate() {
  const name = prompt("Template name:");
  if (!name) return;
  const tool = prompt(`Tool (one of: ${state.tools.map((t) => t.name).join(", ")}):`, "draft_email");
  if (!tool) return;
  const description = prompt("Short description:", "") || "";
  const promptText = prompt("Prompt text (what the agent should be told to do):");
  if (!promptText) return;
  await apiSend(API.templates, "POST", { name, tool, description, prompt: promptText });
  await loadTemplates();
}

/* ---------------------------------------------------------------------- */
/* Settings                                                                   */
/* ---------------------------------------------------------------------- */

async function loadSettings() {
  const [prefs, status] = await Promise.all([apiGet(API.preferences), apiGet(API.status)]);
  const prefMap = Object.fromEntries(prefs.map((p) => [p.key, p.value]));

  document.getElementById("pref-tone").value = prefMap.tone || "professional";
  document.getElementById("pref-language").value = prefMap.language || "";
  document.getElementById("pref-signature").value = prefMap.signature || "";

  const statusList = document.getElementById("status-list");
  statusList.innerHTML = `
    <div><dt>Environment</dt><dd>${escapeHtml(status.app_env)}</dd></div>
    <div><dt>Model</dt><dd>${escapeHtml(status.model)}</dd></div>
    <div><dt>OpenAI key configured</dt><dd>${status.openai_configured ? "yes" : "no"}</dd></div>
    <div><dt>OpenAI reachable</dt><dd>${status.openai_reachable ? "yes" : "no"}</dd></div>
    <div><dt>Default tone</dt><dd>${escapeHtml(status.default_tone)}</dd></div>
    <div><dt>Default language</dt><dd>${escapeHtml(status.default_language)}</dd></div>
  `;

  refreshStatusPill(status);
}

async function savePreferences() {
  const tone = document.getElementById("pref-tone").value;
  const language = document.getElementById("pref-language").value.trim();
  const signature = document.getElementById("pref-signature").value.trim();

  await apiSend(API.preferences, "PUT", { key: "tone", value: tone });
  if (language) await apiSend(API.preferences, "PUT", { key: "language", value: language });
  if (signature) await apiSend(API.preferences, "PUT", { key: "signature", value: signature });

  const btn = document.getElementById("save-prefs-btn");
  const original = btn.textContent;
  btn.textContent = "Saved ✓";
  setTimeout(() => (btn.textContent = original), 1500);
}

function refreshStatusPill(status) {
  const dot = document.getElementById("status-dot");
  const text = document.getElementById("status-text");
  if (!status.openai_configured) {
    dot.className = "status-dot bad";
    text.textContent = "No API key set";
  } else if (status.openai_reachable) {
    dot.className = "status-dot ok";
    text.textContent = "Agent ready";
  } else {
    dot.className = "status-dot bad";
    text.textContent = "OpenAI unreachable";
  }
}

async function pollStatusPill() {
  try {
    const status = await apiGet(API.status);
    refreshStatusPill(status);
  } catch {
    document.getElementById("status-dot").className = "status-dot bad";
    document.getElementById("status-text").textContent = "Backend offline";
  }
}

/* ---------------------------------------------------------------------- */
/* Bootstrap                                                                  */
/* ---------------------------------------------------------------------- */

async function init() {
  initTheme();
  initNav();
  initComposeForm();

  document.getElementById("new-email-btn").addEventListener("click", addSampleEmail);
  document.getElementById("new-template-btn").addEventListener("click", createTemplate);
  document.getElementById("save-prefs-btn").addEventListener("click", savePreferences);

  await Promise.all([loadInbox(), loadTools()]);
  await pollStatusPill();
  setInterval(pollStatusPill, 15000);
}

document.addEventListener("DOMContentLoaded", init);
