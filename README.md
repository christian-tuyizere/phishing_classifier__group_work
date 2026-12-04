# Phishing Email Classifier

**Course:** Mobile AI Application Development - Practical Exam
**Date:** December 04, 2026
**Team 1:** ISEZERANO Theophile, UGOBO Eteng, ISHIMWE MWAMBUTSA Daniella, TUYIZERE Christian

---

## 1. Overview

Phishing emails are fraudulent messages designed to trick people into revealing passwords, bank details or other sensitive data. This project is a simple mobile-style application that helps a user check a suspicious email.

The user pastes the text of an email into the app. The app sends the text to a pre-trained machine learning model, which classifies it as **Phishing** or **Legitimate**. The result and a confidence percentage are shown on screen, and every prediction is saved to a database so the user can review the history.

The model was trained beforehand and saved as a file. This project does **not** train a model; it only loads and uses it.

---

## 2. How the project meets the exam tasks

| Exam task | Where it is done |
|---|---|
| Load the pre-trained model | `app.py` loads `phishing_email_classifier.joblib` with `joblib.load` when the server starts |
| Create a user interface | `main.py` builds a Kivy interface: text box, Scan button, History button, result area |
| Send the input to the AI model | `main.py` sends the email text to the `/predict` endpoint, and `app.py` passes it to `model.predict` |
| Generate and display the prediction | `app.py` returns the label and confidence as JSON, and `main.py` shows them in color (red for Phishing, green for Legitimate) |
| Save the prediction to a database | `app.py` inserts every prediction into the SQLite file `predictions.db` |
| Display prediction history | The History button calls `/history`, and `main.py` shows the most recent scans |

---

## 3. Architecture

The project has two parts that run as two separate programs.

```
+---------------------+      HTTP (JSON)      +-----------------------------+
|  main.py (Kivy UI)  |  ------------------>  |  app.py (Flask API)         |
|  - text box         |   POST /predict       |  - loads the .joblib model  |
|  - Scan button      |   GET  /history       |  - runs the prediction      |
|  - History button   |  <------------------  |  - reads/writes SQLite      |
+---------------------+      JSON response    +-------------+---------------+
                                                            |
                                              +-------------v---------------+
                                              |  predictions.db (SQLite)    |
                                              +-----------------------------+
```

**Why two parts?** The user interface only handles what the user sees. All the machine learning and database work lives in the backend. Because they are separate, the UI cannot call the model directly. It has to send an HTTP request, which is why `main.py` contains `API_BASE_URL`, the address of the Flask server. Keeping that address in one variable means it only has to be changed in one place.

---

## 4. Project files

| File | Purpose |
|---|---|
| `app.py` | Backend. A Flask server that loads the model, exposes `/predict` and `/history`, and manages the SQLite database |
| `main.py` | Frontend. A Kivy application with the user interface |
| `phishing_email_classifier.joblib` | The pre-trained classification model (provided, not trained here) |
| `predictions.db` | SQLite database, created automatically by `app.py` on first run |
| `test_model.py` | Script used to test the model |

---

## 5. How it works, step by step

1. **Server starts.** `app.py` loads the model into memory and creates the `history` table in `predictions.db` if it does not exist yet.
2. **User opens the app.** `main.py` shows a text box and two buttons. The window is set to a phone-like size (400 x 700).
3. **User pastes an email and presses Scan Text.** The app checks the box is not empty, then sends the text to the server with a POST request to `/predict`.
4. **The server predicts.** The text is passed to the model, which returns a class (phishing or legitimate) and probabilities for each class. The highest probability, as a percentage, is used as the confidence.
5. **The server saves the result.** The email text, the label and the confidence are inserted into the database.
6. **The server replies.** It returns JSON with the prediction and confidence.
7. **The app shows the result.** For example: `Result: PHISHING (92.4% Confidence)`, colored red for Phishing and green for Legitimate.
8. **User presses View Scan History.** The app requests `/history` and shows the latest 5 scans, each with its label, the first 30 characters of the email and the confidence.

---

## 6. Backend API reference

Base address: `http://127.0.0.1:5001`

### `POST /predict`

Classifies an email and saves the result.

Request body (JSON):

```json
{ "text": "Your account has been suspended. Click here to verify your password." }
```

Successful response (`200`):

```json
{ "status": "success", "prediction": "Phishing", "confidence": "92.4%" }
```

Error response (`400`) if the `text` field is missing:

```json
{ "error": "Missing email text content" }
```

### `GET /history`

Returns every saved prediction, newest first.

Response (`200`):

```json
[
  { "id": 2, "text": "Hi John, attached are the notes...", "prediction": "Legitimate", "confidence": "88.1%" },
  { "id": 1, "text": "Your account has been suspended...", "prediction": "Phishing",   "confidence": "92.4%" }
]
```

---

## 7. Database

SQLite file `predictions.db`, one table:

| Column | Type | Description |
|---|---|---|
| `id` | INTEGER, primary key, auto-increment | Unique number of the prediction |
| `email_text` | TEXT | The email text the user pasted |
| `prediction` | TEXT | `Phishing` or `Legitimate` |
| `confidence` | REAL | Confidence percentage, for example `92.4` |

The file is created automatically the first time `app.py` runs, so it does not need to be submitted.

---

## 8. Installation and running

**Requirements:** Python 3 and the packages below. Use the same scikit-learn version that was used to save the model, otherwise loading the `.joblib` file may give warnings or errors.

```
pip install flask joblib scikit-learn kivy requests
```

**Run (two terminals, in the project folder):**

Terminal 1, start the backend first:

```
python app.py
```

Terminal 2, start the interface:

```
python main.py
```

The backend must be running before the app can scan or show history. If it is not, the app displays "Connection Failed: Is your Flask Server running?".

---

## 9. Testing

Try at least one clearly legitimate and one clearly phishing email.

Legitimate example:

```
Hi John, attached are the meeting notes from yesterday. Let me know if you have any questions. Thanks, Sarah
```

Phishing example:

```
Your account has been suspended. Click here immediately to verify your password and bank details.
```

Expected: the first is labelled Legitimate and the second Phishing. Then press **View Scan History** and check both appear.

**Note on very short input.** The model was trained on full emails. Very short text such as "hii" gives the model almost nothing to work with, so its answer is close to a guess and the confidence will be low. Use realistic, full-length emails for testing.

---

## 10. Design notes

- **Mobile-friendly interface.** The UI uses Kivy, a framework designed for mobile apps, with a simple single-column layout that fits a phone screen. The window is set to phone proportions. Kivy apps can be packaged for Android with Buildozer.
- **Label mapping.** The backend converts the model's output into the words "Phishing" or "Legitimate". It accepts either the number `1` or the word "phishing" as the phishing class.
- **Error handling.** The app shows a message when the text box is empty, when the server returns an error, and when the server cannot be reached.

---

## 11. Limitations

- The history view shows only the latest 5 scans, with a short preview of each email.
- The model's accuracy depends entirely on the pre-trained file; it can be wrong, especially on very short or unusual text.
- The app address is `127.0.0.1`, so the app and the server currently run on the same computer.

---

## 12. Team

| Member |
|---|
| ISEZERANO Theophile |
| UGOBO Eteng |
| ISHIMWE MWAMBUTSA Daniella |
| TUYIZERE Christian |
