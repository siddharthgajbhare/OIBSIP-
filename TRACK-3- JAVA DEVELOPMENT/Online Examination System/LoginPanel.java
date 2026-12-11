package exam;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JPasswordField;
import javax.swing.JTextField;
import java.awt.Color;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;

public class LoginPanel extends JPanel {

    private final ExamApp app;
    private final UserStore users;
    private final JTextField usernameField = new JTextField(16);
    private final JPasswordField passwordField = new JPasswordField(16);
    private final JLabel messageLabel = new JLabel(" ");
    private final JButton loginButton = new JButton("Login");

    public LoginPanel(ExamApp app, UserStore users) {
        this.app = app;
        this.users = users;

        setLayout(new GridBagLayout());
        setBorder(BorderFactory.createEmptyBorder(20, 20, 20, 20));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(8, 8, 8, 8);
        g.anchor = GridBagConstraints.WEST;

        JLabel title = new JLabel("Online Examination System");
        title.setFont(title.getFont().deriveFont(24f));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 2;
        add(title, g);

        g.gridwidth = 1;
        g.gridy = 1; g.gridx = 0; add(new JLabel("Username"), g);
        g.gridx = 1; add(usernameField, g);
        g.gridy = 2; g.gridx = 0; add(new JLabel("Password"), g);
        g.gridx = 1; add(passwordField, g);

        g.gridy = 3; g.gridx = 1; g.anchor = GridBagConstraints.EAST;
        add(loginButton, g);

        messageLabel.setForeground(Color.RED);
        g.gridy = 4; g.gridx = 0; g.gridwidth = 2; g.anchor = GridBagConstraints.WEST;
        add(messageLabel, g);

        JLabel hint = new JLabel("Sample login: student / pass123");
        hint.setForeground(Color.GRAY);
        g.gridy = 5;
        add(hint, g);

        loginButton.addActionListener(e -> login());
        passwordField.addActionListener(e -> login());
    }

    private void login() {
        String username = usernameField.getText().trim();
        String password = new String(passwordField.getPassword());

        if (username.isEmpty() || password.isEmpty()) {
            messageLabel.setText("Enter both username and password.");
            return;
        }
        User user = users.authenticate(username, password);
        if (user == null) {
            messageLabel.setText("Invalid username or password.");
            passwordField.setText("");
            return;
        }
        app.showProfile(user);
    }

    public void reset() {
        usernameField.setText("");
        passwordField.setText("");
        messageLabel.setText(" ");
        usernameField.requestFocusInWindow();
    }
}
