package exam;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.util.HashMap;
import java.util.Map;

/** In-memory user accounts with salted SHA-256 passwords. */
public class UserStore {

    private final Map<String, User> users = new HashMap<>();

    public UserStore() {
        // Sample logins
        add("student", "Student One", "pass123");
        add("demo", "Demo User", "demo123");
    }

    private void add(String username, String displayName, String password) {
        users.put(username, new User(username, displayName, hash(password)));
    }

    /** @return the user if the credentials are right, otherwise null */
    public User authenticate(String username, String password) {
        User user = users.get(username);
        return (user != null && verify(password, user.getPasswordHash())) ? user : null;
    }

    public void updateProfile(User user, String newDisplayName, String newPassword) {
        user.setDisplayName(newDisplayName);
        if (newPassword != null && !newPassword.isEmpty()) {
            user.setPasswordHash(hash(newPassword));
        }
    }

    private static String hash(String password) {
        byte[] saltBytes = new byte[16];
        new SecureRandom().nextBytes(saltBytes);
        String salt = toHex(saltBytes);
        return salt + ":" + sha256(salt + password);
    }

    private static boolean verify(String password, String stored) {
        String[] parts = stored.split(":");
        return parts.length == 2 && sha256(parts[0] + password).equals(parts[1]);
    }

    private static String sha256(String text) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            return toHex(md.digest(text.getBytes(StandardCharsets.UTF_8)));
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
