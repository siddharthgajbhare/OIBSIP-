package reservation;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JPasswordField;
import javax.swing.JTextField;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.sql.SQLException;

public class LoginFrame extends JFrame {

    private final JTextField usernameField = new JTextField(16);
    private final JPasswordField passwordField = new JPasswordField(16);

    public LoginFrame() {
        super("Online Reservation System - Login");
        setDefaultCloseOperation(EXIT_ON_CLOSE);

        JPanel form = new JPanel(new GridBagLayout());
        form.setBorder(BorderFactory.createEmptyBorder(24, 28, 24, 28));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 6, 6, 6);
        g.anchor = GridBagConstraints.WEST;

        JLabel title = new JLabel("Please log in");
        title.setFont(title.getFont().deriveFont(18f));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 2;
        form.add(title, g);

        g.gridwidth = 1;
        g.gridy = 1; g.gridx = 0; form.add(new JLabel("Username"), g);
        g.gridx = 1; form.add(usernameField, g);
        g.gridy = 2; g.gridx = 0; form.add(new JLabel("Password"), g);
        g.gridx = 1; form.add(passwordField, g);

        JButton loginButton = new JButton("Login");
        g.gridy = 3; g.gridx = 1; g.anchor = GridBagConstraints.EAST;
        form.add(loginButton, g);

        JLabel hint = new JLabel("Sample login: admin / admin123");
        hint.setForeground(java.awt.Color.GRAY);
        g.gridy = 4; g.gridx = 0; g.gridwidth = 2; g.anchor = GridBagConstraints.WEST;
        form.add(hint, g);

        loginButton.addActionListener(e -> attemptLogin());
        getRootPane().setDefaultButton(loginButton);   // Enter key logs in

        setContentPane(form);
        pack();
        setLocationRelativeTo(null);
    }

    private void attemptLogin() {
        String username = usernameField.getText().trim();
        String password = new String(passwordField.getPassword());

        if (username.isEmpty() || password.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Enter both username and password.",
                    "Missing details", JOptionPane.WARNING_MESSAGE);
            return;
        }

        try {
            if (Database.login(username, password)) {
                new MainFrame(username).setVisible(true);
                dispose();
            } else {
                JOptionPane.showMessageDialog(this, "Access denied: invalid username or password.",
                        "Login failed", JOptionPane.ERROR_MESSAGE);
                passwordField.setText("");
            }
        } catch (SQLException ex) {
            JOptionPane.showMessageDialog(this, "Database error: " + ex.getMessage(),
                    "Error", JOptionPane.ERROR_MESSAGE);
        }
    }
}
