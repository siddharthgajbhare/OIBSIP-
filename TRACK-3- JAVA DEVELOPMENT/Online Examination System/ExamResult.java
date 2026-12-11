package exam;

import java.util.List;

/** Everything the result screen needs. */
public class ExamResult {
    private final List<Question> questions;
    private final int[] answers;        // chosen option index, or -1 if unanswered
    private final long secondsTaken;

    public ExamResult(List<Question> questions, int[] answers, long secondsTaken) {
        this.questions = questions;
        this.answers = answers;
        this.secondsTaken = secondsTaken;
    }

    public List<Question> getQuestions() { return questions; }

    public int[] getAnswers() { return answers; }

    public long getSecondsTaken() { return secondsTaken; }

    public int getTotal() { return questions.size(); }

    public int getCorrect() {
        int count = 0;
        for (int i = 0; i < answers.length; i++) {
            if (answers[i] == questions.get(i).getCorrectIndex()) count++;
        }
        return count;
    }

    public int getUnanswered() {
        int count = 0;
        for (int a : answers) if (a == -1) count++;
        return count;
    }

    public int getIncorrect() { return getTotal() - getCorrect() - getUnanswered(); }
}
