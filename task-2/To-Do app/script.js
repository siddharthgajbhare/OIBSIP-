const STORAGE_KEY = 'todo-tasks-v1';

const input = document.getElementById('taskInput');
const addBtn = document.getElementById('addBtn');
const pendingList = document.getElementById('pendingList');
const completedList = document.getElementById('completedList');
const pendingCount = document.getElementById('pendingCount');
const completedCount = document.getElementById('completedCount');

let tasks = load();
let editingId = null;

/* ---------- localStorage (bonus) ---------- */
function load() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
  } catch (e) {
    return [];
  }
}
function save() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(tasks));
  } catch (e) { /* storage unavailable - app still works in memory */ }
}

/* ---------- helpers ---------- */
function stamp(ts) {
  return new Date(ts).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' });
}
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}
function button(label, className, onClick) {
  const b = el('button', className, label);
  b.addEventListener('click', onClick);
  return b;
}

/* ---------- actions ---------- */
function addTask() {
  const text = input.value.trim();
  if (!text) { input.focus(); return; }
  tasks.unshift({ id: Date.now(), text, done: false, added: Date.now(), completedAt: null });
  input.value = '';
  save();
  render();
}
function toggleTask(id) {
  const t = tasks.find(t => t.id === id);
  t.done = !t.done;
  t.completedAt = t.done ? Date.now() : null;
  save();
  render();
}
function deleteTask(id) {
  tasks = tasks.filter(t => t.id !== id);
  if (editingId === id) editingId = null;
  save();
  render();
}
function saveEdit(id, newText) {
  const text = newText.trim();
  if (!text) return;                 // keep editing if empty
  tasks.find(t => t.id === id).text = text;
  editingId = null;
  save();
  render();
}

/* ---------- rendering ---------- */
function buildItem(task) {
  const li = el('li', 'task' + (task.done ? ' done' : ''));
  const main = el('div', 'task-main');

  if (editingId === task.id) {
    const editInput = el('input');
    editInput.type = 'text';
    editInput.value = task.text;
    editInput.maxLength = 120;
    editInput.addEventListener('keydown', e => {
      if (e.key === 'Enter') saveEdit(task.id, editInput.value);
      if (e.key === 'Escape') { editingId = null; render(); }
    });
    main.append(editInput);
    li.append(main);
    li.append(el('div', 'task-actions'));
    li.lastChild.append(
      button('Save', 'ok', () => saveEdit(task.id, editInput.value)),
      button('Cancel', 'ghost', () => { editingId = null; render(); })
    );
    setTimeout(() => editInput.focus(), 0);
    return li;
  }

  main.append(el('div', 'task-text', task.text));
  let info = 'Added ' + stamp(task.added);
  if (task.done) info += ' · Completed ' + stamp(task.completedAt);
  main.append(el('div', 'stamp', info));
  li.append(main);

  const actions = el('div', 'task-actions');
  actions.append(
    button(task.done ? 'Mark Pending' : 'Mark Complete', task.done ? 'ghost' : 'ok', () => toggleTask(task.id)),
    button('Edit', 'ghost', () => { editingId = task.id; render(); }),
    button('Delete', 'danger', () => deleteTask(task.id))
  );
  li.append(actions);
  return li;
}

function fillList(listEl, items, emptyMessage) {
  listEl.replaceChildren();
  if (items.length === 0) {
    const empty = el('li', 'empty', emptyMessage);
    listEl.append(empty);
    return;
  }
  items.forEach(t => listEl.append(buildItem(t)));
}

function render() {
  const pending = tasks.filter(t => !t.done);
  const completed = tasks.filter(t => t.done);
  pendingCount.textContent = pending.length + ' pending';
  completedCount.textContent = completed.length + ' completed';
  fillList(pendingList, pending, 'Nothing pending. Add a task above to get started.');
  fillList(completedList, completed, 'No completed tasks yet. Finish something and it will show up here.');
}

/* ---------- events ---------- */
addBtn.addEventListener('click', addTask);
input.addEventListener('keydown', e => { if (e.key === 'Enter') addTask(); });

render();
