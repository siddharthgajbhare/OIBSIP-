package reservation;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JTextField;
import javax.swing.event.DocumentEvent;
import javax.swing.event.DocumentListener;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.sql.SQLException;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;

public class BookingPanel extends JPanel {

    private final String username;

    private final JTextField passengerField = new JTextField(20);
    private final JTextField trainNoField = new JTextField(20);
    private final JTextField trainNameField = new JTextField(20);   // filled automatically
    private final JComboBox<String> classBox = new JComboBox<>(new String[]{
            "Sleeper (SL)", "AC 3 Tier (3A)", "AC 2 Tier (2A)", "AC First Class (1A)", "Second Sitting (2S)"});
    private final JTextField dateField = new JTextField(20);
    private final JTextField sourceField = new JTextField(20);
    private final JTextField destField = new JTextField(20);

    public BookingPanel(String username) {
        this.username = username;
        setLayout(new GridBagLayout());
        setBorder(BorderFactory.createEmptyBorder(16, 20, 16, 20));

        trainNameField.setEditable(false);
        trainNameField.setText("Enter a train number");

        addRow(0, "Passenger name", passengerField);
        addRow(1, "Train number", trainNoField);
        addRow(2, "Train name", trainNameField);
        addRow(3, "Class", classBox);
        addRow(4, "Date of journey (yyyy-MM-dd)", dateField);
        addRow(5, "Source station", sourceField);
        addRow(6, "Destination station", destField);

        JButton bookButton = new JButton("Book Ticket");
        GridBagConstraints g = new GridBagConstraints();
        g.gridx = 1; g.gridy = 7; g.insets = new Insets(16, 6, 6, 6);
        g.anchor = GridBagConstraints.EAST;
        add(bookButton, g);
        bookButton.addActionListener(e -> book());

        // Auto-populate the train name as the number is typed
        trainNoField.getDocument().addDocumentListener(new DocumentListener() {
            public void insertUpdate(DocumentEvent e) { lookupTrain(); }
            public void removeUpdate(DocumentEvent e) { lookupTrain(); }
            public void changedUpdate(DocumentEvent e) { lookupTrain(); }
        });
    }

    private void addRow(int row, String label, JComponent field) {
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 6, 6, 6);
        g.gridy = row;
        g.anchor = GridBagConstraints.WEST;
        g.gridx = 0;
        add(new JLabel(label), g);
        g.gridx = 1;
        g.fill = GridBagConstraints.HORIZONTAL;
        g.weightx = 1;
        add(field, g);
    }

    private void lookupTrain() {
        String text = trainNoField.getText().trim();
        if (text.isEmpty()) {
            trainNameField.setText("Enter a train number");
            return;
        }
        try {
            String name = Database.findTrainName(Integer.parseInt(text));
            trainNameField.setText(name != null ? name : "Train not found");
        } catch (NumberFormatException e) {
            trainNameField.setText("Train number must be numeric");
        } catch (SQLException e) {
            trainNameField.setText("Database error");
        }
    }

    private void book() {
        String passenger = passengerField.getText().trim();
        String trainText = trainNoField.getText().trim();
        String date = dateField.getText().trim();
        String source = sourceField.getText().trim();
        String dest = destField.getText().trim();

        // ----- validation -----
        if (passenger.isEmpty() || trainText.isEmpty() || date.isEmpty()
                || source.isEmpty() || dest.isEmpty()) {
            error("Please fill in all the fields.");
            return;
        }
        int trainNo;
        try {
            trainNo = Integer.parseInt(trainText);
        } catch (NumberFormatException e) {
            error("Train number must be numeric.");
            return;
        }
        LocalDate journey;
        try {
            journey = LocalDate.parse(date);   // strict yyyy-MM-dd
        } catch (DateTimeParseException e) {
            error("Enter a valid date in yyyy-MM-dd format, for example 2026-12-25.");
            return;
        }
        if (journey.isBefore(LocalDate.now())) {
            error("The date of journey cannot be in the past.");
            return;
        }
        if (source.equalsIgnoreCase(dest)) {
            error("Source and destination must be different.");
            return;
        }

        // ----- save -----
        try {
            String trainName = Database.findTrainName(trainNo);
            if (trainName == null) {
                error("Train number " + trainNo + " does not exist.");
                return;
            }
            String classType = (String) classBox.getSelectedItem();
            String pnr = Database.saveReservation(passenger, trainNo, trainName, classType,
                    journey.toString(), source, dest, username);

            Reservation r = new Reservation(pnr, passenger, trainNo, trainName, classType,
                    journey.toString(), source, dest);
            JOptionPane.showMessageDialog(this,
                    "Booking confirmed!\n\n" + r.toDetails() + "\n\nKeep your PNR to cancel later.",
                    "Booking confirmation", JOptionPane.INFORMATION_MESSAGE);
            clearForm();
        } catch (SQLException e) {
            error("Database error: " + e.getMessage());
        }
    }

    private void clearForm() {
        passengerField.setText("");
        trainNoField.setText("");
        dateField.setText("");
        sourceField.setText("");
        destField.setText("");
        classBox.setSelectedIndex(0);
    }

    private void error(String message) {
        JOptionPane.showMessageDialog(this, message, "Cannot book", JOptionPane.ERROR_MESSAGE);
    }
}
