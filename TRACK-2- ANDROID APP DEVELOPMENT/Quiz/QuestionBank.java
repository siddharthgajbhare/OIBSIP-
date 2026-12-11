package com.example.quizapp;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class QuestionBank {

    /** 10 hardcoded questions, returned in a random order. */
    public static List<Question> getShuffledQuestions() {
        List<Question> list = new ArrayList<>();
        list.add(new Question("What is the capital of Australia?", "Canberra", "Sydney", "Melbourne", "Perth"));
        list.add(new Question("Which planet is known as the Red Planet?", "Mars", "Venus", "Jupiter", "Mercury"));
        list.add(new Question("What is the chemical symbol for gold?", "Au", "Ag", "Gd", "Go"));
        list.add(new Question("Who wrote \"Romeo and Juliet\"?", "William Shakespeare", "Charles Dickens", "Jane Austen", "Mark Twain"));
        list.add(new Question("Which is the largest ocean on Earth?", "Pacific Ocean", "Atlantic Ocean", "Indian Ocean", "Arctic Ocean"));
        list.add(new Question("How many continents are there?", "7", "5", "6", "8"));
        list.add(new Question("What is the hardest natural substance?", "Diamond", "Quartz", "Iron", "Granite"));
        list.add(new Question("In which year did India gain independence?", "1947", "1945", "1950", "1930"));
        list.add(new Question("Which gas do plants absorb for photosynthesis?", "Carbon dioxide", "Oxygen", "Nitrogen", "Hydrogen"));
        list.add(new Question("What is the largest mammal in the world?", "Blue whale", "African elephant", "Giraffe", "Great white shark"));
        Collections.shuffle(list);
        return list;
    }
}
