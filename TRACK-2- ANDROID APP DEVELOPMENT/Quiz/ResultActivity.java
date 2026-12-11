package com.example.quizapp;

import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

public class ResultActivity extends AppCompatActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_result);

        int score = getIntent().getIntExtra("score", 0);
        int total = getIntent().getIntExtra("total", 0);

        ((TextView) findViewById(R.id.tvScore)).setText(score + " / " + total);
        ((TextView) findViewById(R.id.tvCorrect)).setText("Correct: " + score);
        ((TextView) findViewById(R.id.tvIncorrect)).setText("Incorrect: " + (total - score));

        Button btnRestart = findViewById(R.id.btnRestart);
        btnRestart.setOnClickListener(v -> {
            startActivity(new Intent(this, QuizActivity.class));   // new shuffle
            finish();
        });
    }
}
