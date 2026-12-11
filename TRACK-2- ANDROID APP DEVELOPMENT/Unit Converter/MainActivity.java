package com.example.unitconverter;

import android.os.Bundle;
import android.view.View;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

import java.text.DecimalFormat;
import java.text.DecimalFormatSymbols;
import java.util.Locale;

public class MainActivity extends AppCompatActivity {

    private static final String[] CATEGORIES = {"Length", "Weight", "Temperature"};

    private static final String[][] UNITS = {
            {"Millimetre", "Centimetre", "Metre", "Kilometre", "Inch", "Foot", "Mile"},
            {"Milligram", "Gram", "Kilogram", "Ounce", "Pound"},
            {"Celsius", "Fahrenheit", "Kelvin"}
    };

    // Each factor converts the unit to the base unit (metre for length, gram for weight)
    private static final double[][] FACTORS = {
            {0.001, 0.01, 1, 1000, 0.0254, 0.3048, 1609.344},
            {0.001, 1, 1000, 28.349523125, 453.59237},
            {}   // temperature uses formulas instead
    };

    private Spinner spinnerCategory, spinnerFrom, spinnerTo;
    private EditText editValue;
    private TextView txtResult;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        spinnerCategory = findViewById(R.id.spinnerCategory);
        spinnerFrom = findViewById(R.id.spinnerFrom);
        spinnerTo = findViewById(R.id.spinnerTo);
        editValue = findViewById(R.id.editValue);
        txtResult = findViewById(R.id.txtResult);
        Button btnConvert = findViewById(R.id.btnConvert);

        setAdapter(spinnerCategory, CATEGORIES);

        // Switching category reloads both unit dropdowns
        spinnerCategory.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            @Override
            public void onItemSelected(AdapterView<?> parent, View view, int position, long id) {
                loadUnits(position);
            }

            @Override
            public void onNothingSelected(AdapterView<?> parent) { }
        });

        btnConvert.setOnClickListener(v -> convert());
    }

    private void setAdapter(Spinner spinner, String[] items) {
        ArrayAdapter<String> adapter =
                new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, items);
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spinner.setAdapter(adapter);
    }

    private void loadUnits(int category) {
        setAdapter(spinnerFrom, UNITS[category]);
        setAdapter(spinnerTo, UNITS[category]);
        spinnerTo.setSelection(1);
        txtResult.setText("");
    }

    private void convert() {
        String input = editValue.getText().toString().trim();

        if (input.isEmpty()) {
            Toast.makeText(this, "Please enter a value", Toast.LENGTH_SHORT).show();
            return;
        }

        double value;
        try {
            value = Double.parseDouble(input);
        } catch (NumberFormatException e) {
            Toast.makeText(this, "Please enter a valid number", Toast.LENGTH_SHORT).show();
            return;
        }

        int category = spinnerCategory.getSelectedItemPosition();
        int from = spinnerFrom.getSelectedItemPosition();
        int to = spinnerTo.getSelectedItemPosition();

        double result;
        if (category == 2) {
            if (from == 2 && value < 0) {
                Toast.makeText(this, "Kelvin cannot be negative", Toast.LENGTH_SHORT).show();
                return;
            }
            result = fromCelsius(toCelsius(value, from), to);
        } else {
            result = value * FACTORS[category][from] / FACTORS[category][to];
        }

        DecimalFormat df = new DecimalFormat("0.######", DecimalFormatSymbols.getInstance(Locale.US));
        txtResult.setText(df.format(value) + " " + UNITS[category][from]
                + "\n= " + df.format(result) + " " + UNITS[category][to]);
    }

    private double toCelsius(double v, int unit) {
        switch (unit) {
            case 1:  return (v - 32) * 5 / 9;   // Fahrenheit
            case 2:  return v - 273.15;         // Kelvin
            default: return v;                  // Celsius
        }
    }

    private double fromCelsius(double c, int unit) {
        switch (unit) {
            case 1:  return c * 9 / 5 + 32;
            case 2:  return c + 273.15;
            default: return c;
        }
    }
}
