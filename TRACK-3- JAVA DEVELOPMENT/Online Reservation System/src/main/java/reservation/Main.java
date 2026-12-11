package reservation;

import javax.swing.JOptionPane;
import javax.swing.SwingUtilities;

public class Main {
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            try {
                Database.init();
            } catch (Exception e) {
                JOptionPane.showMessageDialog(null,
                        "Could not open the database:\n" + e.getMessage(),
                        "Database error", JOptionPane.ERROR_MESSAGE);
                return;
            }
            new LoginFrame().setVisible(true);
        });
    }
}
