package exam;

import java.util.ArrayList;
import java.util.List;

public class QuestionBank {

    public static List<Question> getQuestions() {
        List<Question> list = new ArrayList<>();
        list.add(q("Which keyword is used to inherit a class in Java?",
                0, "extends", "implements", "inherits", "super"));
        list.add(q("What is the default value of an int instance variable?",
                1, "null", "0", "1", "undefined"));
        list.add(q("Which collection does NOT allow duplicate elements?",
                2, "List", "ArrayList", "Set", "LinkedList"));
        list.add(q("Which of these is NOT a primitive data type in Java?",
                3, "int", "boolean", "char", "String"));
        list.add(q("How many bits does an int occupy in Java?",
                2, "16", "64", "32", "8"));
        list.add(q("Which keyword prevents a method from being overridden?",
                1, "static", "final", "abstract", "const"));
        list.add(q("What does JVM stand for?",
                0, "Java Virtual Machine", "Java Variable Method", "Joint Virtual Memory", "Java Verified Module"));
        list.add(q("Which exception is thrown when an integer is divided by zero?",
                3, "NullPointerException", "IOException", "ArrayIndexOutOfBoundsException", "ArithmeticException"));
        list.add(q("Which access modifier is the most restrictive?",
                2, "public", "protected", "private", "default (package-private)"));
        list.add(q("Which method is the entry point of a Java program?",
                1, "start()", "main()", "run()", "init()"));
        return list;
    }

    private static Question q(String text, int correct, String a, String b, String c, String d) {
        return new Question(text, new String[]{a, b, c, d}, correct);
    }
}
