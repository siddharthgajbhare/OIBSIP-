package com.example.quizapp;

import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

import java.util.List;

public class QuizActivity extends AppCompatActivity {

    private static final int NEUTRAL = Color.parseColor("#455A64");
    private static final int CORRECT = Color.parseColor("#2E7D32");
    private static final int WRONG = Color.parseColor("#C62828");

    private List<Question> questions;
    private int index = 0;
    private int score = 0;
    private boolean answered = false;

    private TextView tvCounter, tvQuestion;
    private Button[] optionButtons;
    private Button btnNext;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_quiz);

        questions = QuestionBank.getShuffledQuestions();

        tvCounter = findViewById(R.id.tvCounter);
        tvQuestion = findViewById(R.id.tvQuestion);
        btnNext = findViewById(R.id.btnNext);
        optionButtons = new Button[]{
                findViewById(R.id.btnOption1), findViewById(R.id.btnOption2),
                findViewById(R.id.btnOption3), findViewById(R.id.btnOption4)
        };

        for (Button b : optionButtons) {
            b.setOnClickListener(v -> onOptionSelected((Button) v));
        }
        btnNext.setOnClickListener(v -> nextQuestion());

        showQuestion();
    }

    private void showQuestion() {
        Question q = questions.get(index);
        answered = false;

        tvCounter.setText("Question " + (index + 1) + " of " + questions.size());
        tvQuestion.setText(q.getText());

        List<String> options = q.getShuffledOptions();
        for (int i = 0; i < optionButtons.length; i++) {
            optionButtons[i].setText(options.get(i));
            optionButtons[i].setBackgroundTintList(ColorStateList.valueOf(NEUTRAL));
        }
        btnNext.setVisibility(View.INVISIBLE);
        btnNext.setText(index == questions.size() - 1 ? "See results" : "Next");
    }

    private void onOptionSelected(Button chosen) {
        if (answered) return;       // ignore extra taps after answering
        answered = true;

        String correctAnswer = questions.get(index).getAnswer();
        if (chosen.getText().toString().equals(correctAnswer)) {
            score++;
            chosen.setBackgroundTintList(ColorStateList.valueOf(CORRECT));
        } else {
            chosen.setBackgroundTintList(ColorStateList.valueOf(WRONG));
            // also reveal the right answer in green
            for (Button b : optionButtons) {
                if (b.getText().toString().equals(correctAnswer)) {
                    b.setBackgroundTintList(ColorStateList.valueOf(CORRECT));
                }
            }
        }
        btnNext.setVisibility(View.VISIBLE);
    }

    private void nextQuestion() {
        index++;
        if (index < questions.size()) {
            showQuestion();
        } else {
            Intent i = new Intent(this, ResultActivity.class);
            i.putExtra("score", score);
            i.putExtra("total", questions.size());
            startActivity(i);
            finish();
        }
    }
}
