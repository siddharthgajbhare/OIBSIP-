package atm;


import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;

/** A bank account. Fields are private; the balance changes only through the methods below. */
public class Account {

    private final String userId;
    private final String pin;
    private final String holderName;
    private BigDecimal balance;
    private final List<Transaction> history = new ArrayList<>();

    public Account(String userId, String pin, String holderName, BigDecimal openingBalance) {
        this.userId = userId;
        this.pin = pin;
        this.holderName = holderName;
        this.balance = openingBalance;
    }

    public String getUserId() { return userId; }

    public String getHolderName() { return holderName; }

    public BigDecimal getBalance() { return balance; }

    public boolean checkPin(String enteredPin) { return pin.equals(enteredPin); }

    public List<Transaction> getHistory() { return history; }

    public boolean hasSufficientFunds(BigDecimal amount) {
        return balance.compareTo(amount) >= 0;
    }

    public void deposit(BigDecimal amount) {
        balance = balance.add(amount);
        history.add(new Transaction(Transaction.Type.DEPOSIT, amount, balance, "Cash deposit"));
    }

    /** @return false (and changes nothing) if the balance is too low */
    public boolean withdraw(BigDecimal amount) {
        if (!hasSufficientFunds(amount)) return false;
        balance = balance.subtract(amount);
        history.add(new Transaction(Transaction.Type.WITHDRAW, amount, balance, "Cash withdrawal"));
        return true;
    }

    /** Called by Bank only, after it has checked the funds. */
    void sendTransfer(BigDecimal amount, String toUserId) {
        balance = balance.subtract(amount);
        history.add(new Transaction(Transaction.Type.TRANSFER_OUT, amount, balance, "Transfer to " + toUserId));
    }

    void receiveTransfer(BigDecimal amount, String fromUserId) {
        balance = balance.add(amount);
        history.add(new Transaction(Transaction.Type.TRANSFER_IN, amount, balance, "Transfer from " + fromUserId));
    }
}
