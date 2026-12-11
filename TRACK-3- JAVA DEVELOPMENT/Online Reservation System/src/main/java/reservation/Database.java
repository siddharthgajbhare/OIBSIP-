package reservation;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.concurrent.ThreadLocalRandom;

/** All JDBC code lives here. Every query uses PreparedStatement to prevent SQL injection. */
public class Database {

    private static final String URL = "jdbc:sqlite:reservation.db";

    public static Connection connect() throws SQLException {
        return DriverManager.getConnection(URL);
    }

    /** Creates the tables and sample data on first run. */
    public static void init() throws SQLException {
        try (Connection c = connect(); Statement st = c.createStatement()) {
            st.execute("CREATE TABLE IF NOT EXISTS users ("
                    + "username TEXT PRIMARY KEY, password_hash TEXT NOT NULL)");
            st.execute("CREATE TABLE IF NOT EXISTS trains ("
                    + "train_no INTEGER PRIMARY KEY, train_name TEXT NOT NULL)");
            st.execute("CREATE TABLE IF NOT EXISTS reservations ("
                    + "pnr TEXT PRIMARY KEY, passenger_name TEXT NOT NULL, "
                    + "train_no INTEGER NOT NULL, train_name TEXT NOT NULL, "
                    + "class_type TEXT NOT NULL, journey_date TEXT NOT NULL, "
                    + "source TEXT NOT NULL, destination TEXT NOT NULL, booked_by TEXT NOT NULL)");
        }

        // Sample login: admin / admin123
        try (Connection c = connect();
             PreparedStatement ps = c.prepareStatement(
                     "INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)")) {
            ps.setString(1, "admin");
            ps.setString(2, hashPassword("admin123"));
            ps.executeUpdate();
        }

        // Sample trains
        Object[][] trains = {
                {12951, "Mumbai Rajdhani Express"}, {12301, "Howrah Rajdhani Express"},
                {12009, "Shatabdi Express"}, {12627, "Karnataka Express"},
                {12723, "Telangana Express"}, {12137, "Punjab Mail"}
        };
        try (Connection c = connect();
             PreparedStatement ps = c.prepareStatement(
                     "INSERT OR IGNORE INTO trains (train_no, train_name) VALUES (?, ?)")) {
            for (Object[] t : trains) {
                ps.setInt(1, (Integer) t[0]);
                ps.setString(2, (String) t[1]);
                ps.executeUpdate();
            }
        }
    }

    /* ---------- users ---------- */

    public static boolean login(String username, String password) throws SQLException {
        try (Connection c = connect();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT password_hash FROM users WHERE username = ?")) {
            ps.setString(1, username);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() && verifyPassword(password, rs.getString(1));
            }
        }
    }

    /* ---------- trains ---------- */

    /** @return the train name, or null if the number does not exist */
    public static String findTrainName(int trainNo) throws SQLException {
        try (Connection c = connect();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT train_name FROM trains WHERE train_no = ?")) {
            ps.setInt(1, trainNo);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? rs.getString(1) : null;
            }
        }
    }

    /* ---------- reservations ---------- */

    /** Saves a booking and returns its newly generated PNR. */
    public static String saveReservation(String passenger, int trainNo, String trainName,
                                         String classType, String date, String source,
                                         String destination, String bookedBy) throws SQLException {
        String sql = "INSERT INTO reservations (pnr, passenger_name, train_no, train_name, "
                + "class_type, journey_date, source, destination, booked_by) "
                + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)";
        try (Connection c = connect()) {
            for (int attempt = 0; attempt < 10; attempt++) {
                String pnr = generatePnr();
                try (PreparedStatement ps = c.prepareStatement(sql)) {
                    ps.setString(1, pnr);
                    ps.setString(2, passenger);
                    ps.setInt(3, trainNo);
                    ps.setString(4, trainName);
                    ps.setString(5, classType);
                    ps.setString(6, date);
                    ps.setString(7, source);
                    ps.setString(8, destination);
                    ps.setString(9, bookedBy);
                    ps.executeUpdate();
                    return pnr;
                } catch (SQLException e) {
                    String msg = String.valueOf(e.getMessage()).toLowerCase();
                    if (!msg.contains("constraint")) throw e;   // only retry on a duplicate PNR
                }
            }
        }
        throw new SQLException("Could not generate a unique PNR. Please try again.");
    }

    /** @return the booking, or null if the PNR does not exist */
    public static Reservation findReservation(String pnr) throws SQLException {
        try (Connection c = connect();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT pnr, passenger_name, train_no, train_name, class_type, "
                             + "journey_date, source, destination FROM reservations WHERE pnr = ?")) {
            ps.setString(1, pnr);
            try (ResultSet rs = ps.executeQuery()) {
                if (!rs.next()) return null;
                return new Reservation(rs.getString(1), rs.getString(2), rs.getInt(3),
                        rs.getString(4), rs.getString(5), rs.getString(6),
                        rs.getString(7), rs.getString(8));
            }
        }
    }

    public static boolean deleteReservation(String pnr) throws SQLException {
        try (Connection c = connect();
             PreparedStatement ps = c.prepareStatement("DELETE FROM reservations WHERE pnr = ?")) {
            ps.setString(1, pnr);
            return ps.executeUpdate() > 0;
        }
    }

    /* ---------- helpers ---------- */

    private static String generatePnr() {
        long n = ThreadLocalRandom.current().nextLong(1_000_000_000L, 10_000_000_000L);
        return String.valueOf(n);   // 10 digits
    }

    private static String hashPassword(String password) {
        byte[] saltBytes = new byte[16];
        new SecureRandom().nextBytes(saltBytes);
        String salt = toHex(saltBytes);
        return salt + ":" + sha256(salt + password);
    }

    private static boolean verifyPassword(String password, String stored) {
        String[] parts = stored.split(":");
        return parts.length == 2 && sha256(parts[0] + password).equals(parts[1]);
    }

    private static String sha256(String text) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            return toHex(md.digest(text.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    private static String toHex(byte[] bytes) {
        StringBuilder sb = new StringBuilder();
        for (byte b : bytes) sb.append(String.format("%02x", b));
        return sb.toString();
    }
}
