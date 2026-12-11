package atm;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/** One entry in an account's history. Immutable. */
public class Transaction {

    public enum Type { WITHDRAW, DEPOSIT, TRANSFER_OUT, TRANSFER_IN }

    private static final DateTimeFormatter FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    private final Type type;
    private final BigDecimal amount;
    private final BigDecimal balanceAfter;
    private final String description;
    private final LocalDateTime time;

    public Transaction(Type type, BigDecimal amount, BigDecimal balanceAfter, String description) {
        this.type = type;
        this.amount = amount;
        this.balanceAfter = balanceAfter;
        this.description = description;
        this.time = LocalDateTime.now();
    }

    public Type getType() { return type; }

    public BigDecimal getAmount() { return amount; }

    public BigDecimal getBalanceAfter() { return balanceAfter; }

    public String getDescription() { return description; }

    public LocalDateTime getTime() { return time; }

    @Override
    public String toString() {
        String sign = (type == Type.DEPOSIT || type == Type.TRANSFER_IN) ? "+" : "-";
        return String.format("%s | %-12s | %s%10s | Balance: %10s | %s",
                time.format(FORMAT), type, sign, amount.toPlainString(),
                balanceAfter.toPlainString(), description);
    }
}
