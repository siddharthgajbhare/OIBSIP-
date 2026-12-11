package com.example.quizapp;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

public class Question {
    private final String text;
    private final String answer;
    private final String[] options;   // includes the answer

    public Question(String text, String answer, String wrong1, String wrong2, String wrong3) {
        this.text = text;
        this.answer = answer;
        this.options = new String[]{answer, wrong1, wrong2, wrong3};
    }

    public String getText() { return text; }

    public String getAnswer() { return answer; }

    /** Options in a new random order each time. */
    public List<String> getShuffledOptions() {
        List<String> list = new ArrayList<>(Arrays.asList(options));
        Collections.shuffle(list);
        return list;
    }
}
