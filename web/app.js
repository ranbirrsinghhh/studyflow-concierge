const chatLog = document.querySelector("#chatLog");
const chatForm = document.querySelector("#chatForm");
const messageInput = document.querySelector("#messageInput");
const planList = document.querySelector("#planList");
const reminderList = document.querySelector("#reminderList");
const taskGrid = document.querySelector("#taskGrid");
const refreshBtn = document.querySelector("#refreshBtn");
const clearBtn = document.querySelector("#clearBtn");
const seedBtn = document.querySelector("#seedBtn");

const demoPrompt = "I have my AI capstone writeup due next Friday, a YouTube demo video due in 5 days, and a DBMS assignment due tomorrow. Make me a plan.";

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    "\"": "&quot;",
    "'": "&#39;"
  }[char]));
}

function addMessage(role, text, details = []) {
  const article = document.createElement("article");
  article.className = `message ${role}`;
  const name = role === "user" ? "You" : "StudyFlow";
  const detailHtml = details.length
    ? `<ul>${details.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`
    : "";
  article.innerHTML = `<strong>${name}</strong><p>${escapeHtml(text)}</p>${detailHtml}`;
  chatLog.appendChild(article);
  chatLog.scrollTop = chatLog.scrollHeight;
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

function renderPlan(plan) {
  if (!plan.length) {
    planList.className = "plan-list empty";
    planList.textContent = "No open tasks yet.";
    return;
  }
  planList.className = "plan-list";
  planList.innerHTML = plan.map((item) => `
    <article class="plan-item">
      <strong>${escapeHtml(item.title)}</strong>
      <p>${escapeHtml(item.next_action)}</p>
      <div class="meta">
        <span class="badge ${escapeHtml(item.priority)}">${escapeHtml(item.priority)}</span>
        <span class="badge">Due ${escapeHtml(item.due_date)}</span>
        <span class="badge">${escapeHtml(item.days_left)} day(s)</span>
      </div>
    </article>
  `).join("");
}

function renderReminders(reminders) {
  reminderList.innerHTML = reminders.length
    ? reminders.map((item) => `<li>${escapeHtml(item)}</li>`).join("")
    : "<li>Add a deadline to generate reminders.</li>";
}

function renderTasks(tasks) {
  if (!tasks.length) {
    taskGrid.innerHTML = `<p class="empty">Your local task board is empty.</p>`;
    return;
  }
  taskGrid.innerHTML = tasks.map((task) => `
    <article class="task-card">
      <strong>${escapeHtml(task.title)}</strong>
      <p>${escapeHtml(task.notes || "No notes")}</p>
      <div class="meta">
        <span class="badge ${escapeHtml(task.priority)}">${escapeHtml(task.priority)}</span>
        <span class="badge">${escapeHtml(task.status)}</span>
        <span class="badge">Due ${escapeHtml(task.due_date)}</span>
      </div>
      <div class="task-actions">
        <button class="done" data-status="done" data-id="${escapeHtml(task.id)}" type="button">Done</button>
        <button data-status="todo" data-id="${escapeHtml(task.id)}" type="button">Reopen</button>
        <button data-delete="${escapeHtml(task.id)}" type="button">Delete</button>
      </div>
    </article>
  `).join("");
}

async function refreshDashboard() {
  const dashboard = await api("/api/dashboard");
  renderPlan(dashboard.plan);
  renderReminders(dashboard.reminders);
  renderTasks(dashboard.tasks);
}

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = messageInput.value.trim();
  if (!message) return;
  addMessage("user", message);
  messageInput.value = "";
  try {
    const result = await api("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message })
    });
    addMessage("agent", result.reply, result.reminders);
    await refreshDashboard();
  } catch (error) {
    addMessage("agent", "I could not process that request. Check the local server and try again.");
  }
});

taskGrid.addEventListener("click", async (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  if (button.dataset.status) {
    await api("/api/task/status", {
      method: "POST",
      body: JSON.stringify({ id: button.dataset.id, status: button.dataset.status })
    });
  }
  if (button.dataset.delete) {
    await api("/api/task/delete", {
      method: "POST",
      body: JSON.stringify({ id: button.dataset.delete })
    });
  }
  await refreshDashboard();
});

refreshBtn.addEventListener("click", refreshDashboard);

clearBtn.addEventListener("click", async () => {
  await api("/api/tasks", { method: "DELETE" });
  await refreshDashboard();
  addMessage("agent", "Demo data cleared. The local task board is ready for a fresh recording.");
});

seedBtn.addEventListener("click", () => {
  messageInput.value = demoPrompt;
  messageInput.focus();
});

refreshDashboard();
