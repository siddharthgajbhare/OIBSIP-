package reservation;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;
import java.awt.BorderLayout;
import java.awt.Font;
import java.awt.FlowLayout;
import java.sql.SQLException;

public class CancellationPanel extends JPanel {

    private final JTextField pnrField = new JTextField(14);
    private final JTextArea detailsArea = new JTextArea(9, 30);
    private final JButton cancelButton = new JButton("Cancel This Booking");
    private Reservation current;   // the booking currently on screen

    public CancellationPanel() {
        setLayout(new BorderLayout(10, 10));
        setBorder(BorderFactory.createEmptyBorder(16, 20, 16, 20));

        JPanel top = new JPanel(new FlowLayout(FlowLayout.LEFT));
        top.add(new JLabel("PNR number"));
        top.add(pnrField);
        JButton fetchButton = new JButton("Fetch");
        top.add(fetchButton);
        add(top, BorderLayout.NORTH);

        detailsArea.setEditable(false);
        detailsArea.setFont(new Font(Font.MONOSPACED, Font.PLAIN, 13));
        detailsArea.setText("Enter a PNR and press Fetch to see the booking.");
        add(new JScrollPane(detailsArea), BorderLayout.CENTER);

        cancelButton.setEnabled(false);
        JPanel bottom = new JPanel(new FlowLayout(FlowLayout.RIGHT));
        bottom.add(cancelButton);
        add(bottom, BorderLayout.SOUTH);

        fetchButton.addActionListener(e -> fetch());
        pnrField.addActionListener(e -> fetch());
        cancelButton.addActionListener(e -> confirmCancel());
    }

    private void fetch() {
        String pnr = pnrField.getText().trim();
        current = null;
        cancelButton.setEnabled(false);

        if (pnr.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Please enter a PNR number.",
                    "Missing PNR", JOptionPane.WARNING_MESSAGE);
            return;
        }
        if (!pnr.matches("\\d{10}")) {
            JOptionPane.showMessageDialog(this, "A PNR is a 10-digit number.",
                    "Invalid PNR", JOptionPane.WARNING_MESSAGE);
            return;
        }
        try {
            Reservation r = Database.findReservation(pnr);
            if (r == null) {
                detailsArea.setText("No booking found for PNR " + pnr + ".");
            } else {
                current = r;
                detailsArea.setText(r.toDetails());
                cancelButton.setEnabled(true);
            }
        } catch (SQLException e) {
            JOptionPane.showMessageDialog(this, "Database error: " + e.getMessage(),
                    "Error", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void confirmCancel() {
        if (current == null) return;
        int choice = JOptionPane.showConfirmDialog(this,
                "Are you sure you want to cancel booking " + current.pnr + "?",
                "Confirm cancellation", JOptionPane.YES_NO_OPTION, JOptionPane.WARNING_MESSAGE);
        if (choice != JOptionPane.YES_OPTION) return;

        try {
            if (Database.deleteReservation(current.pnr)) {
                JOptionPane.showMessageDialog(this, "Booking " + current.pnr + " has been cancelled.",
                        "Cancelled", JOptionPane.INFORMATION_MESSAGE);
                detailsArea.setText("Booking cancelled.");
                pnrField.setText("");
                current = null;
                cancelButton.setEnabled(false);
            } else {
                JOptionPane.showMessageDialog(this, "That booking no longer exists.",
                        "Not found", JOptionPane.WARNING_MESSAGE);
            }
        } catch (SQLException e) {
            JOptionPane.showMessageDialog(this, "Database error: " + e.getMessage(),
                    "Error", JOptionPane.ERROR_MESSAGE);
        }
    }
}
