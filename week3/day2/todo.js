const form = document.querySelector("#todo-form");
const input = document.querySelector("#todo-input");
const list = document.querySelector("#todo-list");
const statusElement = document.querySelector("#todo-status");
const remaining = document.querySelector("#remaining");

let tasks = [
  { id: 1, text: "Learn JavaScript basics", done: false },
  { id: 2, text: "Build a counter", done: true },
];
let nextId = 3;

function render() {
  list.textContent = "";

  for (const task of tasks) {
    const item = document.createElement("li");
    item.className = "todo-item";
    if (task.done) {
      item.classList.add("done");
    }

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = task.done;
    checkbox.setAttribute("aria-label", "Done: " + task.text);
    checkbox.addEventListener("change", function () {
      toggleTask(task.id);
    });

    const label = document.createElement("span");
    label.textContent = task.text;

    const removeButton = document.createElement("button");
    removeButton.type = "button";
    removeButton.className = "danger";
    removeButton.textContent = "Remove";
    removeButton.addEventListener("click", function () {
      removeTask(task.id);
    });

    item.append(checkbox, label, removeButton);
    list.append(item);
  }

  const left = tasks.filter((task) => !task.done).length;
  remaining.textContent = left;
}

function addTask(text) {
  tasks.push({ id: nextId, text: text, done: false });
  nextId = nextId + 1;
  render();
}

function removeTask(id) {
  tasks = tasks.filter((task) => task.id !== id);
  render();
}

function toggleTask(id) {
  const task = tasks.find((t) => t.id === id);
  if (task) {
    task.done = !task.done;
    render();
  }
}

form.addEventListener("submit", function (event) {
  event.preventDefault();

  const text = input.value.trim();
  if (text === "") {
    statusElement.textContent = "Please type a task first.";
    return;
  }

  const exists = tasks.some((task) => task.text.toLowerCase() === text.toLowerCase());
  if (exists) {
    statusElement.textContent = "That task is already on the list.";
    return;
  }

  addTask(text);
  statusElement.textContent = "";
  input.value = "";
  input.focus();
});

render();