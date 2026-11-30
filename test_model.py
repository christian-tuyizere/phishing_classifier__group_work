import joblib
model = joblib.load('phishing_email_classifier.joblib')
print(model.predict(["Congratulations! You've won a free iPhone. Click here to claim your prize."]))