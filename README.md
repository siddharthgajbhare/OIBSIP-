# OIBSIP: Oasis Infobyte Internship Projects

Projects I built during my **Oasis Infobyte Summer Internship Program (OIBSIP)**. The repository is split by technology: web development (HTML, CSS, JavaScript), Android apps (Java and XML), and desktop and console programs (Java).

**Author:** Siddharth Gajbhare

---

## Table of Contents

- [Project Structure](#project-structure)
- [Web Development](#web-development)
- [Android Development](#android-development)
- [Java Development](#java-development)
- [How to Run](#how-to-run)
- [Contact](#contact)

---

## Project Structure

```
OIBSIP-/
├── Web-Development/
│   ├── Task1-Calculator/
│   ├── Task2-Tribute-Page/
│   ├── Task3-Todo-App/
│   └── Task4-Login-Authentication/
├── Android-Development/
│   ├── Task1-Unit-Converter/
│   ├── Task2-Todo-With-Login/
│   ├── Task3-Calculator/
│   ├── Task4-Quiz-App/
│   └── Task5-Stopwatch/
└── Java-Development/
    ├── Task1-Online-Reservation-System/
    ├── Task2-Number-Guessing-Game/
    ├── Task3-ATM-Interface/
    └── Task4-Online-Examination-System/
```

---

## Web Development

**Tech stack:** HTML5, CSS3, JavaScript (vanilla)

| Task | Description | Key features |
|------|-------------|--------------|
| Calculator | Browser-based calculator | CSS Grid layout, operator chaining, backspace, division-by-zero handling, no `eval()` |
| Tribute Page | Responsive page honouring Marie Curie | Biography, timeline, styled quote block, two fonts, multiple section colours |
| To-Do App | Task manager | Add, edit, delete, complete tasks; pending and completed lists with counts; timestamps; `localStorage` persistence |
| Login Authentication | Client-side register and login system | Password rules, duplicate check, salted SHA-256 hashing, protected dashboard, logout |

---

## Android Development

**Tech stack:** Android Studio, Java, XML (SQLite for the To-Do app)

| Task | Description | Key features |
|------|-------------|--------------|
| Unit Converter | Converts between units | Length, weight and temperature; Spinners; Toast validation |
| To-Do with Login | Personal task manager | Sign-up and login, hashed passwords, SQLite storage per user, add, complete and delete tasks, logout |
| Calculator | Four-function calculator | GridLayout buttons, operator precedence, backspace, "Error" on division by zero |
| Quiz App | Multiple-choice quiz | 10 shuffled questions, green and red answer feedback, score and results screen, restart |
| Stopwatch | Timer with laps | Start, stop, reset, lap list, lifecycle-safe timing with `Handler` and `Runnable` |

---

## Java Development

**Tech stack:** Java, Swing, JDBC, SQLite

| Task | Description | Key features |
|------|-------------|--------------|
| Online Reservation System | Swing app for booking and cancelling tickets | Login, booking form with auto-filled train name, auto-generated PNR, cancellation by PNR, SQLite with `PreparedStatement` |
| Number Guessing Game | Console game | Easy, Medium and Hard levels, attempt limit, hints, multi-round scoreboard |
| ATM Interface | Console banking simulation (OOP) | PIN login with 3 attempts, withdraw, deposit, transfer, transaction history |
| Online Examination System | Swing MCQ exam | Login, profile update, countdown timer with auto-submit, result breakdown, quit confirmation |

---

## How to Run

**Web projects:** open the task's `index.html` in any modern browser (or `register.html` for the login system).

**Android projects:**
1. Open the task folder in Android
