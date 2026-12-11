package exam;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JPasswordField;
import javax.swing.JTextField;
import java.awt.Color;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;

/** Shown after login: update profile (optional), then start the exam. */
public class ProfilePanel extends JPanel {

    private final ExamApp app;
    private final UserStore users;
    private User user;

    private final JLabel welcomeLabel = new JLabel();
    private final JTextField nameField = new JTextField(18);
    private final JPasswordField newPasswordField = new JPasswordField(18);
    private final JPasswordField confirmField = new JPasswordField(18);
    private final JLabel messageLabel = new JLabel(" ");

    public ProfilePanel(ExamApp app, UserStore users) {
        this.app = app;
        this.users = users;

        setLayout(new GridBagLayout());
        setBorder(BorderFactory.createEmptyBorder(20, 20, 20, 20));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(7, 7, 7, 7);
        g.anchor = GridBagConstraints.WEST;

        welcomeLabel.setFont(welcomeLabel.getFont().deriveFont(22f));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 2;
        add(welcomeLabel, g);

        JLabel info = new JLabel("<html>You can update your profile below, or start the exam straight away.<br>"
                + "The exam has 10 multiple-choice questions and a 30 minute timer.</html>");
        g.gridy = 1;
        add(info, g);

        g.gridwidth = 1;
        g.gridy = 2; g.gridx = 0; add(new JLabel("Display name"), g);
        g.gridx = 1; add(nameField, g);
        g.gridy = 3; g.gridx = 0; add(new JLabel("New password (optional)"), g);
        g.gridx = 1; add(newPasswordField, g);
        g.gridy = 4; g.gridx = 0; add(new JLabel("Confirm new password"), g);
        g.gridx = 1; add(confirmField, g);

        JButton saveButton = new JButton("Save changes");
        JButton startButton = new JButton("Start Exam");
        JPanel buttons = new JPanel();
        buttons.add(saveButton);
        buttons.add(startButton);
        g.gridy = 5; g.gridx = 1; g.anchor = GridBagConstraints.EAST;
        add(buttons, g);

        g.gridy = 6; g.gridx = 0; g.gridwidth = 2; g.anchor = GridBagConstraints.WEST;
        add(messageLabel, g);

        saveButton.addActionListener(e -> save());
        startButton.addActionListener(e -> app.startExam());
    }

    public void load(User user) {
        this.user = user;
        welcomeLabel.setText("Welcome, " + user.getDisplayName());
        nameField.setText(user.getDisplayName());
        newPasswordField.setText("");
        confirmField.setText("");
        messageLabel.setText(" ");
    }

    private void save() {
        String name = nameField.getText().trim();
        String password = new String(newPasswordField.getPassword());
        String confirm = new String(confirmField.getPassword());

        if (name.isEmpty()) {
            showError("Display name cannot be empty.");
            return;
        }
        if (!password.isEmpty()) {
            if (password.length() < 6) {
                showError("The new password must be at least 6 characters.");
                return;
            }
            if (!password.equals(confirm)) {
                showError("The two passwords do not match.");
                return;
            }
        }

        users.updateProfile(user, name, password);
        welcomeLabel.setText("Welcome, " + user.getDisplayName());
        newPasswordField.setText("");
        confirmField.setText("");
        messageLabel.setForeground(new Color(0, 120, 0));
        messageLabel.setText("Profile updated.");
        JOptionPane.showMessageDialog(this, "Your profile has been updated.");
    }

    private void showError(String text) {
        messageLabel.setForeground(Color.RED);
        messageLabel.setText(text);
    }
}
