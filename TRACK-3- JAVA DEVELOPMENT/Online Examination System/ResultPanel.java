package exam;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.table.DefaultTableModel;
import java.awt.BorderLayout;
import java.awt.Font;
import java.awt.GridLayout;
import java.util.List;

public class ResultPanel extends JPanel {

    private final ExamApp app;
    private final JLabel scoreLabel = new JLabel();
    private final JLabel detailLabel = new JLabel();
    private final DefaultTableModel tableModel = new DefaultTableModel(
            new String[]{"#", "Question", "Your answer", "Correct answer", "Result"}, 0) {
        @Override
        public boolean isCellEditable(int row, int column) {
            return false;
        }
    };

    public ResultPanel(ExamApp app) {
        this.app = app;
        setLayout(new BorderLayout(10, 10));
        setBorder(BorderFactory.createEmptyBorder(16, 24, 16, 24));

        scoreLabel.setFont(scoreLabel.getFont().deriveFont(Font.BOLD, 26f));
        detailLabel.setFont(detailLabel.getFont().deriveFont(15f));
        JPanel header = new JPanel(new GridLayout(2, 1));
        header.add(scoreLabel);
        header.add(detailLabel);
        add(header, BorderLayout.NORTH);

        JTable table = new JTable(tableModel);
        table.setRowHeight(24);
        table.getColumnModel().getColumn(0).setMaxWidth(40);
        table.getColumnModel().getColumn(1).setPreferredWidth(320);
        add(new JScrollPane(table), BorderLayout.CENTER);

        JButton logoutButton = new JButton("Logout");
        logoutButton.addActionListener(e -> app.showLogin());
        JPanel bottom = new JPanel(new BorderLayout());
        bottom.add(logoutButton, BorderLayout.EAST);
        add(bottom, BorderLayout.SOUTH);
    }

    public void show(ExamResult result, User user) {
        scoreLabel.setText(user.getDisplayName() + ", you scored "
                + result.getCorrect() + " out of " + result.getTotal());

        long t = result.getSecondsTaken();
        detailLabel.setText(String.format(
                "Time taken: %02d:%02d    Correct: %d    Incorrect: %d    Unanswered: %d",
                t / 60, t % 60, result.getCorrect(), result.getIncorrect(), result.getUnanswered()));

        tableModel.setRowCount(0);
        List<Question> questions = result.getQuestions();
        int[] answers = result.getAnswers();
        for (int i = 0; i < questions.size(); i++) {
            Question q = questions.get(i);
            String yourAnswer = answers[i] == -1 ? "(not answered)" : q.getOptions()[answers[i]];
            String correct = q.getOptions()[q.getCorrectIndex()];
            String verdict = answers[i] == -1 ? "Unanswered"
                    : (answers[i] == q.getCorrectIndex() ? "Correct" : "Incorrect");
            tableModel.addRow(new Object[]{i + 1, q.getText(), yourAnswer, correct, verdict});
        }
    }
}
