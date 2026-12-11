/* Front-end only authentication (Option A): localStorage + SHA-256.
   Educational demo - real apps must hash and verify passwords on a server. */

const USERS_KEY = 'auth_users';
const SESSION_KEY = 'auth_session';

/* ---------- storage helpers ---------- */
function getUsers() {
  try { return JSON.parse(localStorage.getItem(USERS_KEY)) || []; }
  catch (e) { return []; }
}
function saveUsers(users) {
  localStorage.setItem(USERS_KEY, JSON.stringify(users));
}
function getSession() {
  try { return JSON.parse(localStorage.getItem(SESSION_KEY)); }
  catch (e) { return null; }
}

/* ---------- hashing (SHA-256 with a random salt) ---------- */
async function sha256(text) {
  const bytes = new TextEncoder().encode(text);
  const hash = await crypto.subtle.digest('SHA-256', bytes);
  return Array.from(new Uint8Array(hash)).map(b => b.toString(16).padStart(2, '0')).join('');
}
function makeSalt() {
  const arr = crypto.getRandomValues(new Uint8Array(16));
  return Array.from(arr).map(b => b.toString(16).padStart(2, '0')).join('');
}

/* ---------- UI helpers ---------- */
function showMessage(type, text) {
  const box = document.getElementById('message');
  box.className = 'message ' + type;
  box.textContent = text;
}

/* ---------- Register page ---------- */
function initRegister() {
  const form = document.getElementById('registerForm');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const username = form.username.value.trim().toLowerCase();
    const password = form.password.value;

    if (!username || !password) return showMessage('error', 'Please fill in both fields.');
    if (password.length < 8) return showMessage('error', 'Password must be at least 8 characters.');
    if (!/\d/.test(password)) return showMessage('error', 'Password must contain at least one number.');

    const users = getUsers();
    if (users.some(u => u.username === username)) {
      return showMessage('error', 'That username or email is already registered.');
    }

    const salt = makeSalt();
    const hash = await sha256(salt + password);
    users.push({ username, salt, hash });
    saveUsers(users);

    showMessage('success', 'Account created. Redirecting to login...');
    setTimeout(() => { window.location.href = 'login.html'; }, 1200);
  });
}

/* ---------- Login page ---------- */
function initLogin() {
  if (getSession()) { window.location.href = 'dashboard.html'; return; }

  const form = document.getElementById('loginForm');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const username = form.username.value.trim().toLowerCase();
    const password = form.password.value;

    if (!username || !password) return showMessage('error', 'Please fill in both fields.');

    const user = getUsers().find(u => u.username === username);
    const hash = user ? await sha256(user.salt + password) : null;

    // Same message for unknown user and wrong password
    if (!user || hash !== user.hash) {
      return showMessage('error', 'Incorrect username or password.');
    }

    localStorage.setItem(SESSION_KEY, JSON.stringify({ username: user.username, at: Date.now() }));
    window.location.href = 'dashboard.html';
  });
}

/* ---------- Dashboard (protected) ---------- */
function initDashboard() {
  const session = getSession();
  if (!session) { window.location.replace('login.html'); return; }

  document.getElementById('welcome').textContent = 'Welcome, ' + session.username;
  document.getElementById('since').textContent = 'Signed in at ' + new Date(session.at).toLocaleString();
  document.body.hidden = false;

  document.getElementById('logoutBtn').addEventListener('click', () => {
    localStorage.removeItem(SESSION_KEY);
    window.location.href = 'login.html';
  });
}

/* ---------- Router ---------- */
const page = document.body.dataset.page;
if (page === 'register') initRegister();
else if (page === 'login') initLogin();
else if (page === 'dashboard') initDashboard();
