package exam;

import javax.swing.BorderFactory;
import javax.swing.ButtonGroup;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JRadioButton;
import javax.swing.JTextArea;
import javax.swing.SwingUtilities;
import javax.swing.Timer;
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Font;
import java.awt.GridLayout;
import java.util.Arrays;
import java.util.List;

public class ExamPanel extends JPanel {

    /** Exam length. Change to e.g. 30 to test the auto-submit quickly. */
    private static final int EXAM_SECONDS = 30 * 60;

    private final ExamApp app;
    private final List<Question> questions = QuestionBank.getQuestions();
    private final int[] answers = new int[questions.size()];   // -1 = unanswered
    private int index;
    private long startNanos;
    private Timer timer;

    private final JLabel counterLabel = new JLabel();
    private final JLabel timerLabel = new JLabel();
    private final JTextArea questionArea = new JTextArea(3, 40);
    private final JRadioButton[] optionButtons = new JRadioButton[4];
    private final ButtonGroup group = new ButtonGroup();
    private final JButton previousButton = new JButton("Previous");
    private final JButton nextButton = new JButton("Next");
    private final JButton submitButton = new JButton("Submit Exam");

    public ExamPanel(ExamApp app) {
        this.app = app;
        setLayout(new BorderLayout(10, 10));
        setBorder(BorderFactory.createEmptyBorder(16, 24, 16, 24));

        // ----- top bar: question counter + countdown -----
        counterLabel.setFont(counterLabel.getFont().deriveFont(Font.BOLD, 16f));
        timerLabel.setFont(new Font(Font.MONOSPACED, Font.BOLD, 20));
        JPanel top = new JPanel(new BorderLayout());
        top.add(counterLabel, BorderLayout.WEST);
        top.add(timerLabel, BorderLayout.EAST);
        add(top, BorderLayout.NORTH);

        // ----- centre: question + 4 options -----
        questionArea.setEditable(false);
        questionArea.setLineWrap(true);
        questionArea.setWrapStyleWord(true);
        questionArea.setOpaque(false);
        questionArea.setFont(questionArea.getFont().deriveFont(Font.BOLD, 18f));

        JPanel optionsPanel = new JPanel(new GridLayout(4, 1, 0, 8));
        for (int i = 0; i < 4; i++) {
            final int choice = i;
            optionButtons[i] = new JRadioButton();
            optionButtons[i].setFont(optionButtons[i].getFont().deriveFont(16f));
            optionButtons[i].addActionListener(e -> answers[index] = choice);   // remember the answer
            group.add(optionButtons[i]);
            optionsPanel.add(optionButtons[i]);
        }

        JPanel center = new JPanel(new BorderLayout(0, 16));
        center.add(questionArea, BorderLayout.NORTH);
        center.add(optionsPanel, BorderLayout.CENTER);
        add(center, BorderLayout.CENTER);

        // ----- bottom: navigation + submit -----
        JPanel bottom = new JPanel(new BorderLayout());
        JPanel nav = new JPanel();
        nav.add(previousButton);
        nav.add(nextButton);
        bottom.add(nav, BorderLayout.WEST);
        bottom.add(submitButton, BorderLayout.EAST);
        add(bottom, BorderLayout.SOUTH);

        previousButton.addActionListener(e -> { index--; showQuestion(); });
        nextButton.addActionListener(e -> { index++; showQuestion(); });
        submitButton.addActionListener(e -> confirmSubmit());
    }

    public void start() {
        stop();
        Arrays.fill(answers, -1);
        index = 0;
        startNanos = System.nanoTime();
        showQuestion();
        updateTimerLabel(EXAM_SECONDS);

        // The remaining time is always computed from the clock, so it cannot drift
        timer = new Timer(250, e -> tick());
        timer.start();
    }

    public void stop() {
        if (timer != null) timer.stop();
    }

    private long elapsedSeconds() {
        return (System.nanoTime() - startNanos) / 1_000_000_000L;
    }

    private void tick() {
        long remaining = EXAM_SECONDS - elapsedSeconds();
        if (remaining <= 0) {
            updateTimerLabel(0);
            finish(true);          // time is up: auto-submit
        } else {
            updateTimerLabel(remaining);
        }
    }

    private void updateTimerLabel(long seconds) {
        timerLabel.setText(String.format("Time left: %02d:%02d", seconds / 60, seconds % 60));
        timerLabel.setForeground(seconds <= 60 ? Color.RED : Color.BLACK);
    }

    private void showQuestion() {
        Question q = questions.get(index);
        counterLabel.setText("Question " + (index + 1) + " of " + questions.size());
        questionArea.setText(q.getText());

        String[] options = q.getOptions();
        group.clearSelection();
        for (int i = 0; i < 4; i++) {
            optionButtons[i].setText(options[i]);
        }
        if (answers[index] != -1) {
            optionButtons[answers[index]].setSelected(true);
        }

        previousButton.setEnabled(index > 0);
        nextButton.setEnabled(index < questions.size() - 1);
    }

    private void confirmSubmit() {
        int unanswered = 0;
        for (int a : answers) if (a == -1) unanswered++;

        String message = unanswered > 0
                ? "You have " + unanswered + " unanswered question(s).\nSubmit the exam anyway?"
                : "Submit the exam now?";
        int choice = JOptionPane.showConfirmDialog(this, message, "Submit exam",
                JOptionPane.YES_NO_OPTION, JOptionPane.QUESTION_MESSAGE);
        if (choice == JOptionPane.YES_OPTION) finish(false);
    }

    private void finish(boolean timeUp) {
        stop();
        long taken = Math.min(elapsedSeconds(), EXAM_SECONDS);
        app.showResult(new ExamResult(questions, answers.clone(), taken));
        if (timeUp) {
            SwingUtilities.invokeLater(() -> JOptionPane.showMessageDialog(app,
                    "Time is up! Your exam was submitted automatically.",
                    "Time up", JOptionPane.INFORMATION_MESSAGE));
        }
    }
}
