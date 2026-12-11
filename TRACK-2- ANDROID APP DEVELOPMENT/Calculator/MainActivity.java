package com.example.calculator;

import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

import java.math.BigDecimal;
import java.math.MathContext;
import java.util.ArrayList;
import java.util.List;

public class MainActivity extends AppCompatActivity {

    private static final char PLUS = '+', MINUS = '−', MUL = '×', DIV = '÷';
    private static final int MAX_LENGTH = 30;

    private TextView tvDisplay;
    private final StringBuilder expression = new StringBuilder();
    private boolean justEvaluated = false;   // last action was "="
    private boolean showingError = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        tvDisplay = findViewById(R.id.tvDisplay);

        int[] ids = {
                R.id.btn0, R.id.btn1, R.id.btn2, R.id.btn3, R.id.btn4,
                R.id.btn5, R.id.btn6, R.id.btn7, R.id.btn8, R.id.btn9,
                R.id.btnDot, R.id.btnAdd, R.id.btnSub, R.id.btnMul, R.id.btnDiv,
                R.id.btnEq, R.id.btnClear, R.id.btnBack
        };
        View.OnClickListener listener = v -> onButton(((Button) v).getText().toString());
        for (int id : ids) {
            findViewById(id).setOnClickListener(listener);
        }
    }

    private void onButton(String label) {
        if (label.equals("C")) {
            clearAll();
            return;
        }
        if (showingError) clearAll();   // any other key after "Error" starts fresh

        char c = label.charAt(0);
        if (label.equals("⌫")) backspace();
        else if (label.equals("=")) equals();
        else if (label.equals(".")) addDecimal();
        else if (Character.isDigit(c)) addDigit(c);
        else addOperator(c);

        tvDisplay.setText(showingError ? "Error" : (expression.length() == 0 ? "0" : expression.toString()));
    }

    private void clearAll() {
        expression.setLength(0);
        justEvaluated = false;
        showingError = false;
        tvDisplay.setText("0");
    }

    private void backspace() {
        if (expression.length() > 0) expression.deleteCharAt(expression.length() - 1);
        justEvaluated = false;
    }

    private void addDigit(char d) {
        if (justEvaluated) { expression.setLength(0); justEvaluated = false; }
        if (expression.length() >= MAX_LENGTH) return;
        expression.append(d);
    }

    private void addDecimal() {
        if (justEvaluated) { expression.setLength(0); justEvaluated = false; }
        if (expression.length() >= MAX_LENGTH) return;

        // Look at the number currently being typed (text after the last operator)
        int start = 0;
        for (int i = expression.length() - 1; i >= 0; i--) {
            if (isOperator(expression.charAt(i))) { start = i + 1; break; }
        }
        String current = expression.substring(start);
        if (current.contains(".")) return;               // only one decimal point per number
        if (current.isEmpty()) expression.append('0');   // ".5" becomes "0.5"
        expression.append('.');
    }

    private void addOperator(char op) {
        justEvaluated = false;
        int len = expression.length();

        if (len == 0) {
            if (op == MINUS) expression.append(op);      // allow a leading negative number
            return;
        }
        char last = expression.charAt(len - 1);
        if (isOperator(last)) {
            if (len == 1) return;                        // lone "−" cannot be replaced
            expression.setCharAt(len - 1, op);           // swap the operator
        } else if (len < MAX_LENGTH) {
            expression.append(op);
        }
    }

    private void equals() {
        int len = expression.length();
        if (len == 0 || isOperator(expression.charAt(len - 1))) return;

        Double result = evaluate(expression.toString());
        if (result == null) {
            expression.setLength(0);
            showingError = true;                         // division by zero or overflow
            return;
        }
        expression.setLength(0);
        expression.append(format(result));
        justEvaluated = true;
    }

    private boolean isOperator(char c) {
        return c == PLUS || c == MINUS || c == MUL || c == DIV;
    }

    /** Evaluates with correct precedence (x and / before + and -). Returns null on error. */
    private Double evaluate(String expr) {
        List<Double> numbers = new ArrayList<>();
        List<Character> ops = new ArrayList<>();
        StringBuilder num = new StringBuilder();

        try {
            for (int i = 0; i < expr.length(); i++) {
                char c = expr.charAt(i);
                if (isOperator(c) && !(i == 0 && c == MINUS)) {
                    numbers.add(Double.parseDouble(num.toString().replace(MINUS, '-')));
                    ops.add(c);
                    num.setLength(0);
                } else {
                    num.append(c);
                }
            }
            numbers.add(Double.parseDouble(num.toString().replace(MINUS, '-')));
        } catch (NumberFormatException e) {
            return null;
        }

        // Pass 1: multiplication and division
        int i = 0;
        while (i < ops.size()) {
            char op = ops.get(i);
            if (op == MUL || op == DIV) {
                double a = numbers.get(i);
                double b = numbers.get(i + 1);
                if (op == DIV && b == 0) return null;    // division by zero
                numbers.set(i, op == MUL ? a * b : a / b);
                numbers.remove(i + 1);
                ops.remove(i);
            } else {
                i++;
            }
        }

        // Pass 2: addition and subtraction, left to right
        double result = numbers.get(0);
        for (int k = 0; k < ops.size(); k++) {
            double b = numbers.get(k + 1);
            result = (ops.get(k) == PLUS) ? result + b : result - b;
        }

        if (Double.isNaN(result) || Double.isInfinite(result)) return null;
        return result;
    }

    private String format(double value) {
        // Round to 12 significant digits to hide floating-point noise (0.1 + 0.2)
        BigDecimal bd = new BigDecimal(value).round(new MathContext(12)).stripTrailingZeros();
        return bd.toPlainString().replace('-', MINUS);
    }
}
