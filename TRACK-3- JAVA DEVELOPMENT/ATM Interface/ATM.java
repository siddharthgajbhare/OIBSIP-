package atm;


import java.math.BigDecimal;
import java.util.List;
import java.util.Scanner;

/** The console user interface: login, menu and each transaction screen. */
public class ATM {

    private static final int MAX_LOGIN_ATTEMPTS = 3;

    private final Bank bank;
    private final Scanner scanner;
    private Account account;   // the logged-in account

    public ATM(Bank bank, Scanner scanner) {
        this.bank = bank;
        this.scanner = scanner;
    }

    public void start() {
        System.out.println("=========== WELCOME TO THE ATM ===========");
        if (!login()) {
            System.out.println("Too many incorrect attempts. Access denied.");
            return;
        }
        System.out.println("\nHello, " + account.getHolderName() + "!");
        runMenu();
    }

    private boolean login() {
        for (int attempt = 1; attempt <= MAX_LOGIN_ATTEMPTS; attempt++) {
            String id = prompt("User ID: ");
            String pin = prompt("PIN: ");
            account = bank.authenticate(id, pin);
            if (account != null) return true;

            int left = MAX_LOGIN_ATTEMPTS - attempt;
            if (left > 0) {
                System.out.println("Incorrect User ID or PIN. " + left + " attempt(s) left.\n");
            }
        }
        return false;
    }

    private void runMenu() {
        boolean running = true;
        while (running) {
            System.out.println("\n--------- MAIN MENU ---------");
            System.out.println("1. Transaction History");
            System.out.println("2. Withdraw");
            System.out.println("3. Deposit");
            System.out.println("4. Transfer");
            System.out.println("5. Quit");

            String choice = prompt("Choose an option (1-5): ");
            switch (choice) {
                case "1":
                    showHistory();
                    break;
                case "2":
                    withdraw();
                    break;
                case "3":
                    deposit();
                    break;
                case "4":
                    transfer();
                    break;
                case "5":
                    System.out.println("\nThank you for using the ATM. Goodbye!");
                    running = false;
                    break;
                default:
                    System.out.println("Invalid option. Please enter a number from 1 to 5.");
            }
        }
    }

    private void showHistory() {
        List<Transaction> history = account.getHistory();
        System.out.println("\n----- Transaction History -----");
        if (history.isEmpty()) {
            System.out.println("No transactions yet.");
        } else {
            for (int i = 0; i < history.size(); i++) {
                System.out.println((i + 1) + ". " + history.get(i));
            }
        }
        System.out.println("Current balance: " + account.getBalance().toPlainString());
    }

    private void withdraw() {
        BigDecimal amount = readAmount("Amount to withdraw: ");
        if (account.withdraw(amount)) {
            System.out.println("Please collect your cash. New balance: " + account.getBalance().toPlainString());
        } else {
            System.out.println("Insufficient Funds. Your balance is " + account.getBalance().toPlainString());
        }
    }

    private void deposit() {
        BigDecimal amount = readAmount("Amount to deposit: ");
        account.deposit(amount);
        System.out.println("Deposit successful. New balance: " + account.getBalance().toPlainString());
    }

    private void transfer() {
        String recipientId = prompt("Recipient account ID: ");
        BigDecimal amount = readAmount("Amount to transfer: ");

        Bank.TransferResult result = bank.transfer(account, recipientId, amount);
        switch (result) {
            case SUCCESS:
                System.out.println("Transferred " + amount.toPlainString() + " to account " + recipientId
                        + ". New balance: " + account.getBalance().toPlainString());
                break;
            case RECIPIENT_NOT_FOUND:
                System.out.println("Account " + recipientId + " does not exist.");
                break;
            case SAME_ACCOUNT:
                System.out.println("You cannot transfer money to your own account.");
                break;
            case INSUFFICIENT_FUNDS:
                System.out.println("Insufficient Funds. Your balance is " + account.getBalance().toPlainString());
                break;
        }
    }

    /** Keeps asking until the user enters a positive amount with at most 2 decimal places. */
    private BigDecimal readAmount(String message) {
        while (true) {
            String text = prompt(message);
            try {
                BigDecimal amount = new BigDecimal(text);
                if (amount.signum() <= 0) {
                    System.out.println("Amount must be greater than zero.");
                } else if (amount.scale() > 2) {
                    System.out.println("Use at most 2 decimal places.");
                } else {
                    return amount.setScale(2);
                }
            } catch (NumberFormatException e) {
                System.out.println("Please enter a valid number.");
            }
        }
    }

    private String prompt(String message) {
        System.out.print(message);
        if (!scanner.hasNextLine()) {
            System.out.println("\nNo more input. Goodbye!");
            System.exit(0);
        }
        return scanner.nextLine().trim();
    }
}
