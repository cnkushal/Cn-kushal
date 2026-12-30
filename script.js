const toast = document.getElementById("toast");
let toastTimer;
function showToast(message) {
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
}
document.getElementById("todayDate").textContent =
  new Date().toLocaleDateString(undefined, {weekday:"short", month:"short", day:"numeric", year:"numeric"});

document.getElementById("taskForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = document.getElementById("taskTitle").value.trim();
  const due = document.getElementById("taskDue").value.trim();
  const res = await fetch("/api/tasks", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({title,due})});
  const data = await res.json();
  if (!res.ok) return showToast(data.error || "Could not add task.");
  const row = document.createElement("div");
  row.className = "task-row";
  row.dataset.id = data.id;
  row.innerHTML = `<button class="check" aria-label="Mark task complete"></button><div class="task-copy"><b></b><small></small></div>`;
  row.querySelector("b").textContent = data.title;
  row.querySelector("small").textContent = data.due || "No due date";
  document.getElementById("taskList").prepend(row);
  document.getElementById("taskTitle").value = "";
  document.getElementById("taskDue").value = "";
  updateTaskCount();
  showToast("Task added to your planner.");
});

document.getElementById("taskList").addEventListener("click", async (e) => {
  const btn = e.target.closest(".check");
  if (!btn) return;
  const row = btn.closest(".task-row");
  const res = await fetch(`/api/tasks/${row.dataset.id}/toggle`, {method:"POST"});
  const data = await res.json();
  if (!res.ok) return showToast(data.error || "Could not update task.");
  btn.classList.toggle("checked", !!data.done);
  btn.textContent = data.done ? "✓" : "";
  row.querySelector(".task-copy").classList.toggle("done", !!data.done);
});
function updateTaskCount() {
  document.getElementById("taskCount").textContent = document.querySelectorAll(".task-row").length;
}

document.getElementById("lostForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    item: document.getElementById("itemName").value.trim(),
    details: document.getElementById("itemDetails").value.trim(),
    contact: document.getElementById("itemContact").value.trim()
  };
  const res = await fetch("/api/lost-items", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload)});
  const data = await res.json();
  if (!res.ok) return showToast(data.error || "Could not post item.");
  const card = document.createElement("div");
  card.className = "listing";
  card.innerHTML = '<div class="listing-symbol">⌕</div><div><b></b><p></p><small></small></div>';
  card.querySelector("b").textContent = data.item;
  card.querySelector("p").textContent = data.details;
  card.querySelector("small").textContent = `Contact: ${data.contact} · ${data.status}`;
  document.getElementById("itemList").prepend(card);
  document.getElementById("lostForm").reset();
  document.getElementById("itemCount").textContent = document.querySelectorAll(".listing").length;
  showToast("Your item has been posted.");
});

document.getElementById("helpForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const category = document.getElementById("helpCategory").value;
  const details = document.getElementById("helpDetails").value.trim();
  const res = await fetch("/api/complaints", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({category,details})});
  const data = await res.json();
  if (!res.ok) return showToast(data.error || "Could not submit feedback.");
  document.getElementById("helpForm").reset();
  document.getElementById("helpMessage").textContent = "Thank you! Your feedback has been saved in this demo.";
  showToast("Feedback submitted successfully.");
});
