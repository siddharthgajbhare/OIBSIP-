// No eval() - all logic is handled with variables and a switch statement.
const displayEl = document.getElementById('display');
const expressionEl = document.getElementById('expression');

const SYMBOLS = { '+': '+', '-': '−', '*': '×', '/': '÷' };

let current = '0';      // number being typed (string)
let previous = null;    // stored left-hand number
let operator = null;    // pending operator
let resetNext = false;  // next digit starts a new number
let hasError = false;

function calculate(a, b, op) {
  switch (op) {
    case '+': return a + b;
    case '-': return a - b;
    case '*': return a * b;
    case '/': return b === 0 ? null : a / b;   // null signals division by zero
    default:  return b;
  }
}

// Trim floating-point noise (0.1 + 0.2 -> 0.3)
function format(n) {
  return String(parseFloat(n.toPrecision(12)));
}

function updateScreen() {
  displayEl.classList.toggle('error', hasError);
  displayEl.textContent = current;
  expressionEl.textContent = operator !== null
    ? `${format(previous)} ${SYMBOLS[operator]}`
    : '';
}

function showError() {
  hasError = true;
  current = 'Cannot divide by zero';
  previous = null;
  operator = null;
  resetNext = true;
  updateScreen();
}

function inputDigit(d) {
  if (resetNext) {
    current = d;
    resetNext = false;
  } else {
    current = current === '0' ? d : current + d;
  }
  updateScreen();
}

function inputDecimal() {
  if (resetNext) {
    current = '0.';
    resetNext = false;
  } else if (!current.includes('.')) {
    current += '.';
  }
  updateScreen();
}

// Operator chaining: 5 + 3 x 2 -> (5 + 3) = 8, then 8 x 2 = 16 (left to right)
function inputOperator(op) {
  if (operator !== null && !resetNext) {
    const result = calculate(previous, parseFloat(current), operator);
    if (result === null) return showError();
    current = format(result);
    previous = parseFloat(current);
  } else if (operator === null) {
    previous = parseFloat(current);
  }
  operator = op;      // pressing two operators in a row just swaps the operator
  resetNext = true;
  updateScreen();
}

function evaluate() {
  if (operator === null || resetNext) return;
  const result = calculate(previous, parseFloat(current), operator);
  if (result === null) return showError();
  current = format(result);
  previous = null;
  operator = null;
  resetNext = true;
  updateScreen();
}

function clearAll() {
  current = '0';
  previous = null;
  operator = null;
  resetNext = false;
  hasError = false;
  updateScreen();
}

function backspace() {
  if (resetNext) return;   // don't edit a finished result
  const tooShort = current.length === 1 || (current.length === 2 && current[0] === '-');
  current = tooShort ? '0' : current.slice(0, -1);
  updateScreen();
}

// Event listeners on every button (no inline onclick)
document.querySelectorAll('.keys button').forEach(btn => {
  btn.addEventListener('click', () => {
    const { digit, op, action } = btn.dataset;
    if (action === 'clear') return clearAll();
    if (hasError) return;               // only C works after an error
    if (digit !== undefined) inputDigit(digit);
    else if (op) inputOperator(op);
    else if (action === 'decimal') inputDecimal();
    else if (action === 'equals') evaluate();
    else if (action === 'backspace') backspace();
  });
});

// Bonus: keyboard support
document.addEventListener('keydown', e => {
  const k = e.key;
  const map = { '+': '+', '-': '-', '*': '*', '/': '/' };
  if (/^[0-9]$/.test(k)) { if (!hasError) inputDigit(k); }
  else if (k === '.') { if (!hasError) inputDecimal(); }
  else if (map[k]) { e.preventDefault(); if (!hasError) inputOperator(map[k]); }
  else if (k === 'Enter' || k === '=') { e.preventDefault(); if (!hasError) evaluate(); }
  else if (k === 'Backspace') { if (!hasError) backspace(); }
  else if (k === 'Escape' || k.toLowerCase() === 'c') clearAll();
});

updateScreen();
