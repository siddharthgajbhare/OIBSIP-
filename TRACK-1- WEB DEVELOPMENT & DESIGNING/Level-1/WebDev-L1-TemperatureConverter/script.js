

// ---------- 1. Grab DOM elements ----------
const valueInput = document.getElementById('value');
const unitSelect = document.getElementById('unit');
const convertBtn = document.getElementById('convertBtn');
const errorEl = document.getElementById('error');
const resultEl = document.getElementById('result');

// ---------- 2. Constants ----------
const ABSOLUTE_ZERO_C = -273.15;
const EPSILON = 1e-9; // avoids false errors from floating-point rounding

// ---------- 3. Conversion helpers ----------
// Every input is first converted to Celsius, then to the other units.
function toCelsius(value, unit) {
  switch (unit) {
    case 'C': return value;
    case 'F': return (value - 32) * 5 / 9;
    case 'K': return value - 273.15;
    default: return NaN;
  }
}

function celsiusToFahrenheit(c) {
  return c * 9 / 5 + 32;
}

function celsiusToKelvin(c) {
  return c + 273.15;
}

// ---------- 4. UI helpers ----------
function showError(message) {
  errorEl.textContent = message;
  resultEl.innerHTML = '';
}

function clearMessages() {
  errorEl.textContent = '';
  resultEl.innerHTML = '';
}

function showResult(c, f, k) {
  resultEl.innerHTML = `
<p>${c.toFixed(2)} °C</p>
<p>${f.toFixed(2)} °F</p>
<p>${k.toFixed(2)} K</p>
`;
}

// ---------- 5. Main convert function ----------
function convert() {
  clearMessages();

  const raw = valueInput.value.trim();
  const value = Number(raw);

  // Validation: empty or non-numeric input
  if (raw === '' || isNaN(value)) {
    showError('Please enter a valid number.');
    return;
  }

  const unit = unitSelect.value;
  const celsius = toCelsius(value, unit);

  // Edge case: below absolute zero
  if (celsius < ABSOLUTE_ZERO_C - EPSILON) {
    showError('Temperature cannot be below absolute zero (−273.15°C / −459.67°F /
  0 K).'); return; } // Convert and display all three units const fahrenheit=celsiusToFahrenheit(celsius); const
<<<<<<< HEAD
    kelvin = celsiusToKelvin(celsius); showResult(celsius, fahrenheit, kelvin);
  } // ---------- 6. Event listeners
  ----------convertBtn.addEventListener('click', convert); valueInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') convert();
  });
=======
  kelvin=celsiusToKelvin(celsius); showResult(celsius, fahrenheit, kelvin); } // ---------- 6. Event listeners
  ---------- convertBtn.addEventListener('click', convert); valueInput.addEventListener('keydown', (e)=> {
  if (e.key === 'Enter') convert();
  });
>>>>>>> 22724567ffb96f8f661468d3c36798572fec1670
