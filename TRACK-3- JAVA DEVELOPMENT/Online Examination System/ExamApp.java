package exam;

import javax.swing.JFrame;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import java.awt.CardLayout;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;

/** The main window. Switches between screens with a CardLayout. */
public class ExamApp extends JFrame {

    private final CardLayout cards = new CardLayout();
    private final JPanel root = new JPanel(cards);

    private final UserStore users = new UserStore();
    private final LoginPanel loginPanel;
    private final ProfilePanel profilePanel;
    private final ExamPanel examPanel;
    private final ResultPanel resultPanel;

    private User currentUser;
    private boolean examInProgress = false;

    public ExamApp() {
        super("Online Examination System");
        setSize(860, 580);
        setLocationRelativeTo(null);
        setDefaultCloseOperation(DO_NOTHING_ON_CLOSE);

        loginPanel = new LoginPanel(this, users);
        profilePanel = new ProfilePanel(this, users);
        examPanel = new ExamPanel(this);
        resultPanel = new ResultPanel(this);

        root.add(loginPanel, "login");
        root.add(profilePanel, "profile");
        root.add(examPanel, "exam");
        root.add(resultPanel, "result");
        setContentPane(root);

        // Session management: closing the window during an exam asks first
        addWindowListener(new WindowAdapter() {
            @Override
            public void windowClosing(WindowEvent e) {
                handleClose();
            }
        });

        showLogin();
    }

    private void handleClose() {
        if (examInProgress) {
            int choice = JOptionPane.showConfirmDialog(this,
                    "Are you sure you want to quit?\nYour exam will not be submitted.",
                    "Quit exam", JOptionPane.YES_NO_OPTION, JOptionPane.WARNING_MESSAGE);
            if (choice != JOptionPane.YES_OPTION) return;
            examPanel.stop();
        }
        dispose();
        System.exit(0);
    }

    public void showLogin() {
        currentUser = null;
        examInProgress = false;
        loginPanel.reset();
        cards.show(root, "login");
    }

    public void showProfile(User user) {
        currentUser = user;
        profilePanel.load(user);
        cards.show(root, "profile");
    }

    public void startExam() {
        examInProgress = true;
        examPanel.start();
        cards.show(root, "exam");
    }

    public void showResult(ExamResult result) {
        examInProgress = false;
        resultPanel.show(result, currentUser);
        cards.show(root, "result");
    }
}
