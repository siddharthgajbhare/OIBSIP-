
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.Scanner;

/** Console number guessing game with difficulty levels, attempt limit and score tracking. */
public class GuessingGame {

    private static final Random RANDOM = new Random();

    // Difficulty levels: name, highest number, allowed attempts
    private static final String[] LEVEL_NAMES = {"Easy", "Medium", "Hard"};
    private static final int[] LEVEL_MAX = {50, 100, 200};
    private static final int[] LEVEL_ATTEMPTS = {10, 7, 5};

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        List<String> history = new ArrayList<>();
        int round = 0;
        int wins = 0;

        System.out.println("=== Number Guessing Game ===");

        boolean playAgain = true;
        while (playAgain) {
            round++;
            int level = chooseDifficulty(sc);
            int max = LEVEL_MAX[level];
            int maxAttempts = LEVEL_ATTEMPTS[level];
            int secret = RANDOM.nextInt(max) + 1;       // 1..max

            System.out.println("\nRound " + round + " (" + LEVEL_NAMES[level] + "): I am thinking of a number from 1 to "
                    + max + ". You have " + maxAttempts + " attempts.");

            int attempts = 0;
            boolean won = false;

            while (attempts < maxAttempts) {
                int guess = readGuess(sc, attempts + 1, maxAttempts, max);
                attempts++;                              // only valid guesses use an attempt

                if (guess == secret) {
                    System.out.println("Correct!");
                    won = true;
                    break;
                } else if (guess > secret) {
                    System.out.println("Too High!");
                } else {
                    System.out.println("Too Low!");
                }
            }

            if (won) {
                wins++;
                history.add("Round " + round + " - guessed in " + attempts
                        + (attempts == 1 ? " attempt" : " attempts") + " (" + LEVEL_NAMES[level] + ")");
            } else {
                System.out.println("You Lost! The number was " + secret + ".");
                history.add("Round " + round + " - not guessed, the number was " + secret
                        + " (" + LEVEL_NAMES[level] + ")");
            }

            printScoreboard(history, wins, round);
            playAgain = askYesNo(sc, "\nPlay again? (y/n): ");
        }

        System.out.println("\nThanks for playing! Final record: " + wins + " won out of " + round + ".");
    }

    private static int chooseDifficulty(Scanner sc) {
        while (true) {
            System.out.println("\nChoose difficulty:");
            System.out.println("  1. Easy   (1-50,  10 attempts)");
            System.out.println("  2. Medium (1-100, 7 attempts)");
            System.out.println("  3. Hard   (1-200, 5 attempts)");
            System.out.print("Your choice: ");
            String line = nextLine(sc);
            if (line.equals("1") || line.equals("2") || line.equals("3")) {
                return Integer.parseInt(line) - 1;
            }
            System.out.println("Please enter 1, 2 or 3.");
        }
    }

    /** Keeps asking until the player types a whole number in range; bad input costs no attempt. */
    private static int readGuess(Scanner sc, int attemptNo, int maxAttempts, int max) {
        while (true) {
            System.out.print("Attempt " + attemptNo + " of " + maxAttempts + " - enter your guess: ");
            String line = nextLine(sc);
            try {
                int guess = Integer.parseInt(line);
                if (guess < 1 || guess > max) {
                    System.out.println("Enter a number between 1 and " + max + ".");
                } else {
                    return guess;
                }
            } catch (NumberFormatException e) {
                System.out.println("That is not a whole number. Try again.");
            }
        }
    }

    private static boolean askYesNo(Scanner sc, String prompt) {
        while (true) {
            System.out.print(prompt);
            String line = nextLine(sc).toLowerCase();
            if (line.equals("y") || line.equals("yes")) return true;
            if (line.equals("n") || line.equals("no")) return false;
            System.out.println("Please type y or n.");
        }
    }

    private static void printScoreboard(List<String> history, int wins, int rounds) {
        System.out.println("\n--- Scoreboard ---");
        for (String entry : history) {
            System.out.println(entry);
        }
        System.out.println("Won " + wins + " of " + rounds + " rounds");
    }

    /** Reads a trimmed line; exits cleanly if the input stream ends. */
    private static String nextLine(Scanner sc) {
        if (!sc.hasNextLine()) {
            System.out.println("\nNo more input. Goodbye!");
            System.exit(0);
        }
        return sc.nextLine().trim();
    }
}
