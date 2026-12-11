package com.example.stopwatch;

import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.ListView;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

import java.util.ArrayList;
import java.util.Locale;

public class MainActivity extends AppCompatActivity {

    private TextView tvTime;
    private Button btnStart, btnStop, btnLap, btnReset;

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final ArrayList<String> laps = new ArrayList<>();
    private ArrayAdapter<String> lapAdapter;

    private boolean running = false;
    private long startTime = 0;   // SystemClock.elapsedRealtime() value that matches 00:00:00
    private long elapsedMs = 0;   // time shown on screen
    private long lastLapMs = 0;

    // Refreshes the display every 10 ms. The time itself comes from the system clock,
    // so it stays accurate even if the UI is not being updated.
    private final Runnable tick = new Runnable() {
        @Override
        public void run() {
            elapsedMs = SystemClock.elapsedRealtime() - startTime;
            tvTime.setText(format(elapsedMs));
            handler.postDelayed(this, 10);
        }
    };

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        tvTime = findViewById(R.id.tvTime);
        btnStart = findViewById(R.id.btnStart);
        btnStop = findViewById(R.id.btnStop);
        btnLap = findViewById(R.id.btnLap);
        btnReset = findViewById(R.id.btnReset);
        ListView listLaps = findViewById(R.id.listLaps);

        lapAdapter = new ArrayAdapter<>(this, android.R.layout.simple_list_item_1, laps);
        listLaps.setAdapter(lapAdapter);

        if (savedInstanceState != null) {          // e.g. after screen rotation
            running = savedInstanceState.getBoolean("running");
            elapsedMs = savedInstanceState.getLong("elapsed");
            startTime = savedInstanceState.getLong("startTime");
            lastLapMs = savedInstanceState.getLong("lastLap");
            ArrayList<String> saved = savedInstanceState.getStringArrayList("laps");
            if (saved != null) laps.addAll(saved);
            lapAdapter.notifyDataSetChanged();
        }

        btnStart.setOnClickListener(v -> start());
        btnStop.setOnClickListener(v -> stop());
        btnLap.setOnClickListener(v -> lap());
        btnReset.setOnClickListener(v -> reset());

        tvTime.setText(format(elapsedMs));
        updateButtons();
    }

    private void start() {
        if (running) return;
        running = true;
        startTime = SystemClock.elapsedRealtime() - elapsedMs;   // continue from paused time
        handler.removeCallbacks(tick);
        handler.post(tick);
        updateButtons();
    }

    private void stop() {
        if (!running) return;
        handler.removeCallbacks(tick);
        elapsedMs = SystemClock.elapsedRealtime() - startTime;
        running = false;
        tvTime.setText(format(elapsedMs));
        updateButtons();
    }

    private void reset() {
        handler.removeCallbacks(tick);
        running = false;
        elapsedMs = 0;
        lastLapMs = 0;
        laps.clear();
        lapAdapter.notifyDataSetChanged();
        tvTime.setText(format(0));
        updateButtons();
    }

    private void lap() {
        if (!running) return;
        long now = SystemClock.elapsedRealtime() - startTime;
        long split = now - lastLapMs;
        lastLapMs = now;
        laps.add(0, "Lap " + (laps.size() + 1) + "    " + format(now) + "    +" + format(split));
        lapAdapter.notifyDataSetChanged();
    }

    /** Greys out buttons that make no sense in the current state. */
    private void updateButtons() {
        btnStart.setEnabled(!running);
        btnStart.setText(elapsedMs > 0 ? "Resume" : "Start");
        btnStop.setEnabled(running);
        btnLap.setEnabled(running);
        btnReset.setEnabled(running || elapsedMs > 0);
    }

    private String format(long ms) {
        long hours = ms / 3600000;
        long minutes = (ms / 60000) % 60;
        long seconds = (ms / 1000) % 60;
        long hundredths = (ms / 10) % 100;
        return String.format(Locale.US, "%02d:%02d:%02d.%02d", hours, minutes, seconds, hundredths);
    }

    /* ---------- lifecycle ---------- */

    @Override
    protected void onPause() {
        super.onPause();
        handler.removeCallbacks(tick);   // stop redrawing while the screen is hidden
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (running) {
            // The timer kept counting in the background, so catch up immediately
            elapsedMs = SystemClock.elapsedRealtime() - startTime;
            handler.removeCallbacks(tick);
            handler.post(tick);
        }
        tvTime.setText(format(elapsedMs));
        updateButtons();
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        outState.putBoolean("running", running);
        outState.putLong("elapsed", elapsedMs);
        outState.putLong("startTime", startTime);
        outState.putLong("lastLap", lastLapMs);
        outState.putStringArrayList("laps", laps);
    }
}
