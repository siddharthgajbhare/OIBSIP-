package atm;

import java.math.BigDecimal;
import java.util.HashMap;
import java.util.Map;

/** Holds all accounts and handles anything that involves more than one account. */
public class Bank {

    public enum TransferResult { SUCCESS, RECIPIENT_NOT_FOUND, SAME_ACCOUNT, INSUFFICIENT_FUNDS }

    private final Map<String, Account> accounts = new HashMap<>();

    public Bank() {
        // Sample accounts: id / pin
        addAccount(new Account("1001", "1234", "Alice", new BigDecimal("5000.00")));
        addAccount(new Account("1002", "4321", "Bob", new BigDecimal("2500.00")));
        addAccount(new Account("1003", "1111", "Carol", new BigDecimal("10000.00")));
    }

    private void addAccount(Account account) {
        accounts.put(account.getUserId(), account);
    }

    public Account findAccount(String userId) {
        return accounts.get(userId);
    }

    /** @return the account if the id and PIN match, otherwise null */
    public Account authenticate(String userId, String pin) {
        Account account = accounts.get(userId);
        return (account != null && account.checkPin(pin)) ? account : null;
    }

    public TransferResult transfer(Account from, String toUserId, BigDecimal amount) {
        Account to = accounts.get(toUserId);
        if (to == null) return TransferResult.RECIPIENT_NOT_FOUND;
        if (to == from) return TransferResult.SAME_ACCOUNT;
        if (!from.hasSufficientFunds(amount)) return TransferResult.INSUFFICIENT_FUNDS;

        from.sendTransfer(amount, toUserId);
        to.receiveTransfer(amount, from.getUserId());
        return TransferResult.SUCCESS;
    }
}
