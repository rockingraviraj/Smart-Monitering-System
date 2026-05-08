const state = {
  tasks: [],
  analytics: null,
};

const el = {
  toast: document.querySelector("#toast"),
  welcomeText: document.querySelector("#welcomeText"),
  logoutBtn: document.querySelector("#logoutBtn"),
  taskForm: document.querySelector("#taskForm"),
  taskId: document.querySelector("#taskId"),
  title: document.querySelector("#title"),
  description: document.querySelector("#description"),
  priority: document.querySelector("#priority"),
  status: document.querySelector("#status"),
  formMode: document.querySelector("#formMode"),
  resetFormBtn: document.querySelector("#resetFormBtn"),
  taskList: document.querySelector("#taskList"),
  taskCountLabel: document.querySelector("#taskCountLabel"),
  totalTasks: document.querySelector("#totalTasks"),
  completedTasks: document.querySelector("#completedTasks"),
  pendingTasks: document.querySelector("#pendingTasks"),
  completionPercentage: document.querySelector("#completionPercentage"),
  ringProgress: document.querySelector("#ringProgress"),
  ringLabel: document.querySelector("#ringLabel"),
  priorityBars: document.querySelector("#priorityBars"),
  searchInput: document.querySelector("#searchInput"),
  statusFilter: document.querySelector("#statusFilter"),
  priorityFilter: document.querySelector("#priorityFilter"),
  sortSelect: document.querySelector("#sortSelect"),
  exportBtn: document.querySelector("#exportBtn"),
};

function showToast(message) {
  el.toast.textContent = message;
  el.toast.classList.add("show");
  setTimeout(() => el.toast.classList.remove("show"), 2800);
}

async function request(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.message || "Request failed");
  return payload.data;
}

function formatStatus(value) {
  return value.replace("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function formatDate(value) {
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));
}

function queryString() {
  const params = new URLSearchParams();
  if (el.searchInput.value.trim()) params.set("search", el.searchInput.value.trim());
  if (el.statusFilter.value) params.set("status", el.statusFilter.value);
  if (el.priorityFilter.value) params.set("priority", el.priorityFilter.value);
  if (el.sortSelect.value) params.set("sort", el.sortSelect.value);
  return params.toString();
}

async function loadSession() {
  const data = await request("/api/auth/me");
  if (!data.user) {
    window.location.href = "/";
    return;
  }
  el.welcomeText.textContent = `Welcome, ${data.user.name}`;
}

async function loadTasks() {
  const qs = queryString();
  const data = await request(`/api/tasks${qs ? `?${qs}` : ""}`);
  state.tasks = data.tasks;
  renderTasks();
}

async function loadAnalytics() {
  const data = await request("/api/analytics");
  state.analytics = data.analytics;
  renderAnalytics();
}

function renderTasks() {
  el.taskCountLabel.textContent = `${state.tasks.length} item${state.tasks.length === 1 ? "" : "s"}`;
  el.taskList.classList.remove("loading");

  if (!state.tasks.length) {
    el.taskList.innerHTML = '<div class="empty-state">No tasks match this view.</div>';
    return;
  }

  el.taskList.innerHTML = state.tasks
    .map((task) => `
      <article class="task-card" data-id="${task.id}">
        <div>
          <h3>${escapeHtml(task.title)}</h3>
          <p>${escapeHtml(task.description || "No description")}</p>
          <div class="task-meta">
            <span class="badge ${task.priority}">${formatStatus(task.priority)}</span>
            <span class="badge ${task.status}">${formatStatus(task.status)}</span>
            <span class="badge">${formatDate(task.created_date)}</span>
          </div>
        </div>
        <div class="task-actions">
          <button class="icon-btn" type="button" title="Edit task" data-action="edit">✎</button>
          <button class="icon-btn" type="button" title="Delete task" data-action="delete">×</button>
        </div>
      </article>
    `)
    .join("");
}

function renderAnalytics() {
  const analytics = state.analytics;
  el.totalTasks.textContent = analytics.total_tasks;
  el.completedTasks.textContent = analytics.completed_tasks;
  el.pendingTasks.textContent = analytics.pending_tasks;
  el.completionPercentage.textContent = `${analytics.completion_percentage}%`;

  const offset = 314 - (analytics.completion_percentage / 100) * 314;
  el.ringProgress.style.strokeDashoffset = String(offset);
  el.ringLabel.textContent = `${analytics.completion_percentage}%`;

  const max = Math.max(...Object.values(analytics.priority_counts), 1);
  el.priorityBars.innerHTML = Object.entries(analytics.priority_counts)
    .map(([label, value]) => `
      <div class="bar-row">
        <span>${formatStatus(label)}</span>
        <span class="bar-track"><span class="bar-fill" style="width: ${(value / max) * 100}%"></span></span>
        <strong>${value}</strong>
      </div>
    `)
    .join("");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function resetForm() {
  el.taskId.value = "";
  el.taskForm.reset();
  el.priority.value = "medium";
  el.status.value = "pending";
  el.formMode.textContent = "New";
}

function editTask(task) {
  el.taskId.value = task.id;
  el.title.value = task.title;
  el.description.value = task.description;
  el.priority.value = task.priority;
  el.status.value = task.status;
  el.formMode.textContent = "Editing";
  el.title.focus();
}

async function saveTask(event) {
  event.preventDefault();
  const taskId = el.taskId.value;
  const body = {
    title: el.title.value.trim(),
    description: el.description.value.trim(),
    priority: el.priority.value,
    status: el.status.value,
  };

  try {
    if (taskId) {
      await request(`/api/tasks/${taskId}`, { method: "PUT", body: JSON.stringify(body) });
      showToast("Task updated.");
    } else {
      await request("/api/tasks", { method: "POST", body: JSON.stringify(body) });
      showToast("Task created.");
    }
    resetForm();
    await refreshData();
  } catch (error) {
    showToast(error.message);
  }
}

async function deleteTask(taskId) {
  try {
    await request(`/api/tasks/${taskId}`, { method: "DELETE" });
    showToast("Task deleted.");
    await refreshData();
  } catch (error) {
    showToast(error.message);
  }
}

async function refreshData() {
  await Promise.all([loadTasks(), loadAnalytics()]);
}

function exportCsv() {
  if (!state.tasks.length) {
    showToast("No tasks to export.");
    return;
  }
  const rows = [["Title", "Description", "Priority", "Status", "Created Date"]];
  state.tasks.forEach((task) => rows.push([task.title, task.description, task.priority, task.status, task.created_date]));
  const csv = rows.map((row) => row.map((cell) => `"${String(cell).replaceAll('"', '""')}"`).join(",")).join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "smart-tasks.csv";
  link.click();
  URL.revokeObjectURL(url);
}

el.taskForm.addEventListener("submit", saveTask);
el.resetFormBtn.addEventListener("click", resetForm);
el.exportBtn.addEventListener("click", exportCsv);
el.logoutBtn.addEventListener("click", async () => {
  await request("/api/auth/logout", { method: "POST" });
  window.location.href = "/";
});

el.taskList.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const card = event.target.closest(".task-card");
  const task = state.tasks.find((item) => item.id === Number(card.dataset.id));
  if (button.dataset.action === "edit") editTask(task);
  if (button.dataset.action === "delete") deleteTask(task.id);
});

[el.searchInput, el.statusFilter, el.priorityFilter, el.sortSelect].forEach((control) => {
  control.addEventListener("input", () => loadTasks().catch((error) => showToast(error.message)));
});

const socket = io();
socket.on("notification", (payload) => showToast(payload.message));
socket.on("task_update", async () => {
  await refreshData();
});

loadSession()
  .then(refreshData)
  .catch((error) => showToast(error.message));
