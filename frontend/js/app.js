const state = {
  token: localStorage.getItem("taskflow_token"),
  user: JSON.parse(localStorage.getItem("taskflow_user") || "null"),
  projects: [],
  tasks: []
};

const authView = document.querySelector("#authView");
const appView = document.querySelector("#appView");
const toastEl = document.querySelector("#toast");
const toast = new bootstrap.Toast(toastEl);

function showToast(message, type = "primary") {
  toastEl.className = `toast align-items-center text-bg-${type} border-0`;
  document.querySelector("#toastBody").textContent = message;
  toast.show();
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(state.token ? { Authorization: `Bearer ${state.token}` } : {}),
      ...(options.headers || {})
    }
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.error || "Request failed");
  }
  return payload;
}

function formData(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function saveSession(payload) {
  state.token = payload.access_token;
  state.user = payload.user;
  localStorage.setItem("taskflow_token", state.token);
  localStorage.setItem("taskflow_user", JSON.stringify(state.user));
}

function renderShell() {
  const loggedIn = Boolean(state.token);
  authView.classList.toggle("d-none", loggedIn);
  appView.classList.toggle("d-none", !loggedIn);
  document.querySelector("#logoutBtn").classList.toggle("d-none", !loggedIn);
  document.querySelector("#userEmail").textContent = state.user?.email || "";
}

function renderMetrics(data) {
  const metrics = [
    ["Total", data.total_tasks],
    ["Completed", data.completed_tasks],
    ["Open", data.pending_tasks],
    ["Completion", `${data.completion_rate}%`],
    ["High Priority", data.high_priority_tasks],
    ["Due Today", data.tasks_due_today]
  ];
  document.querySelector("#metrics").innerHTML = metrics.map(([label, value]) => `
    <div class="col-md-4 col-xl-2">
      <div class="metric"><span>${label}</span><strong>${value}</strong></div>
    </div>
  `).join("");
}

function renderProjects() {
  const options = ['<option value="">No project</option>']
    .concat(state.projects.map(project => `<option value="${project.id}">${project.name}</option>`));
  document.querySelector("#taskProject").innerHTML = options.join("");
}

function renderTasks(tasks) {
  const list = document.querySelector("#taskList");
  if (!tasks.length) {
    list.innerHTML = '<div class="panel text-center text-secondary">No tasks match this view.</div>';
    return;
  }
  list.innerHTML = tasks.map(task => `
    <article class="task-card priority-${task.priority.toLowerCase()}">
      <div class="d-flex justify-content-between gap-3 mb-2">
        <div>
          <h2 class="h5 mb-1">${task.title}</h2>
          <p class="mb-2 text-secondary">${task.description || ""}</p>
        </div>
        <button class="btn btn-outline-danger btn-sm align-self-start" data-delete="${task.id}">Delete</button>
      </div>
      <div class="task-meta mb-3">
        <span class="badge badge-status">${task.status}</span>
        <span class="badge text-bg-light">${task.priority}</span>
        <span>${task.project?.name || "No project"}</span>
        <span>${task.due_date || "No due date"}</span>
      </div>
      <div class="d-flex flex-wrap gap-2">
        <button class="btn btn-sm btn-outline-secondary" data-status="${task.id}" data-value="Pending">Pending</button>
        <button class="btn btn-sm btn-outline-secondary" data-status="${task.id}" data-value="In Progress">In Progress</button>
        <button class="btn btn-sm btn-success" data-status="${task.id}" data-value="Completed">Complete</button>
      </div>
    </article>
  `).join("");
}

async function loadData() {
  if (!state.token) return;
  const status = document.querySelector("#statusFilter").value;
  const priority = document.querySelector("#priorityFilter").value;
  const query = new URLSearchParams({ page: "1", per_page: "50" });
  if (status) query.set("status", status);
  if (priority) query.set("priority", priority);

  const [projects, tasks, dashboard] = await Promise.all([
    api("/api/projects"),
    api(`/api/tasks?${query}`),
    api("/api/dashboard")
  ]);
  state.projects = projects;
  state.tasks = tasks.items;
  renderProjects();
  renderTasks(state.tasks);
  renderMetrics(dashboard);
}

document.querySelector("#registerForm").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    await api("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(formData(event.target))
    });
    showToast("Account created. You can log in now.", "success");
    event.target.reset();
  } catch (error) {
    showToast(error.message, "danger");
  }
});

document.querySelector("#loginForm").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    const payload = await api("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(formData(event.target))
    });
    saveSession(payload);
    renderShell();
    await loadData();
  } catch (error) {
    showToast(error.message, "danger");
  }
});

document.querySelector("#logoutBtn").addEventListener("click", () => {
  localStorage.clear();
  state.token = null;
  state.user = null;
  renderShell();
});

document.querySelector("#projectForm").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    await api("/api/projects", {
      method: "POST",
      body: JSON.stringify(formData(event.target))
    });
    event.target.reset();
    await loadData();
  } catch (error) {
    showToast(error.message, "danger");
  }
});

document.querySelector("#taskForm").addEventListener("submit", async event => {
  event.preventDefault();
  const payload = formData(event.target);
  if (!payload.project_id) delete payload.project_id;
  if (!payload.due_date) delete payload.due_date;
  try {
    await api("/api/tasks", {
      method: "POST",
      body: JSON.stringify(payload)
    });
    event.target.reset();
    await loadData();
  } catch (error) {
    showToast(error.message, "danger");
  }
});

document.querySelector("#taskList").addEventListener("click", async event => {
  const deleteId = event.target.dataset.delete;
  const statusId = event.target.dataset.status;
  try {
    if (deleteId) {
      await api(`/api/tasks/${deleteId}`, { method: "DELETE" });
      await loadData();
    }
    if (statusId) {
      await api(`/api/tasks/${statusId}`, {
        method: "PUT",
        body: JSON.stringify({ status: event.target.dataset.value })
      });
      await loadData();
    }
  } catch (error) {
    showToast(error.message, "danger");
  }
});

document.querySelector("#searchInput").addEventListener("input", async event => {
  const term = event.target.value.trim();
  if (!term) {
    renderTasks(state.tasks);
    return;
  }
  try {
    const results = await api(`/api/tasks/search?q=${encodeURIComponent(term)}`);
    renderTasks(results);
  } catch (error) {
    showToast(error.message, "danger");
  }
});

document.querySelector("#statusFilter").addEventListener("change", loadData);
document.querySelector("#priorityFilter").addEventListener("change", loadData);

renderShell();
loadData().catch(error => showToast(error.message, "danger"));
