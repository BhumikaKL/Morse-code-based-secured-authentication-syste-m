import cv2
import face_recognition
import customtkinter as ctk
import json
import os
import time
from test import morse_decode

# ---------- Config ----------
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")
CREDENTIALS_FILE = "credentials.json"
# ---------- Data connections ----------
def load_credentials():
    if not os.path.exists(CREDENTIALS_FILE):
        return {}
    with open(CREDENTIALS_FILE, "r") as f:
        return json.load(f)

def save_credentials(data):
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump(data, f, indent=4)



# ---------- Actions ----------
def register_user():
    username = username_entry.get()
    password = password_entry.get()

    if not username or not password:
        status_label.configure(text="Please enter both fields.", text_color="red")
        return

    users = load_credentials()
    if username in users:
        status_label.configure(text="Username already exists!", text_color="orange")
    else:
        face_path = capture_face(username)
        morse_phrase = capture_morse_blink()
        users[username] = {
            "password": password,
            "face_path": face_path,
            "morse_phrase": morse_phrase
        }
        save_credentials(users)
        status_label.configure(text="Registration & face capture successful.", text_color="green")

def login_user():
    username = username_entry.get()
    password = password_entry.get()
    users = load_credentials()

    user = users.get(username)

    if not user:
        status_label.configure(text="Username not found!", text_color="red")
        print(f"Login failed: '{username}' not in credentials.")
        return

    status_label.configure(text="Enter your Morse phrase via blinking...", text_color="orange")
    app.withdraw()
    login_morse = capture_morse_blink()
    app.deiconify()

    if user.get("password") == password and user.get("morse_phrase", "").strip().upper() == login_morse.strip().upper():
        status_label.configure(text="Verifying face...", text_color="orange")
        match = verify_face(user.get("face_path"))

        if match:
            show_toast("Full authentication success 🎉", True)
            open_dashboard(username)
        else:
            show_toast("Face mismatch!", False)
    else:
        status_label.configure(text="Incorrect password or Morse phrase", text_color="red")
        print("Login failed: Password or Morse mismatch.")

        

# ---------- Face Capture ----------
def capture_face(username):
    cam = cv2.VideoCapture(0)
    cv2.namedWindow("Face Capture")
    
    while True:
        ret, frame = cam.read()
        if not ret:
            print("Failed to grab frame")
            break
        cv2.imshow("Face Capture", frame)
        
        k = cv2.waitKey(1)
        if k % 256 == 32:  # SPACE to capture
            path = os.path.join("assets", f"{username}.jpg")
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            cv2.imwrite(path, rgb_frame)
            print(f"Face captured and saved to {path}")
            break

    cam.release()
    cv2.destroyAllWindows()
    return path

# ---------- Face Verification ----------
def verify_face(face_path):
    # Load image using OpenCV (SAFE METHOD)
    known_image = cv2.imread(face_path)

    # Check if image loaded properly
    if known_image is None:
        print("Error: Could not load image.")
        return False

    # Convert BGR → RGB
    known_image = cv2.cvtColor(known_image, cv2.COLOR_BGR2RGB)

    # Ensure correct format
    known_image = known_image.astype('uint8')

    # ADD THIS LINE (THIS WAS MISSING)
    known_encodings = face_recognition.face_encodings(known_image)

    # Check if encoding exists
    if len(known_encodings) == 0:
        print("No face found in stored image.")
        return False

    known_encoding = known_encodings[0]

    cam = cv2.VideoCapture(0)
    cv2.namedWindow("Face Verification")
    match = False

    while True:
        ret, frame = cam.read()
        if not ret:
            break

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        live_encodings = face_recognition.face_encodings(rgb_frame)

        if live_encodings:
            for encoding in live_encodings:
                result = face_recognition.compare_faces([known_encoding], encoding)
                if result[0]:
                    match = True
                    break

        cv2.imshow("Face Verification - Press Q to exit", frame)

        if cv2.waitKey(1) & 0xFF == ord('q') or match:
            break

    cam.release()
    cv2.destroyAllWindows()
    return match

    
# ---------- Morse Code Capture ----------
def capture_morse_blink():
    print("Start blinking your Morse phrase. Press 'q' to finish.")

    eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
    DOT_DURATION = 0.5
    DASH_DURATION = 1.0
    LETTER_PAUSE = 1.5
    WORD_PAUSE = 2.0

    cap = cv2.VideoCapture(0)
    blink_start = None
    morse_sequence = ''
    last_blink_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        eyes = eye_cascade.detectMultiScale(gray, 1.3, 5)
        eyes_open = len(eyes) >= 2

        if not eyes_open:
            if blink_start is None:
                blink_start = time.time()
        else:
            if blink_start is not None:
                blink_duration = time.time() - blink_start
                if blink_duration < DOT_DURATION:
                    pass
                elif blink_duration < DASH_DURATION:
                    print(".")
                    morse_sequence += '.'
                else:
                    morse_sequence += '-'
                    print("-")
                blink_start = None
                last_blink_time = time.time()

        # Add pauses
        if blink_start is None and (time.time() - last_blink_time) > LETTER_PAUSE and morse_sequence:
            morse_sequence += ' '
            last_blink_time = time.time()
        if blink_start is None and (time.time() - last_blink_time) > WORD_PAUSE and morse_sequence:
            morse_sequence += '   '
            last_blink_time = time.time()

        cv2.imshow("Eye Morse Tracker, press Q to submit", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return morse_decode(morse_sequence)

# ---------- Dashboard ----------
def show_toast(message, success=True):
    toast = ctk.CTkToplevel()
    toast.geometry("300x80+100+100")
    toast.overrideredirect(True)
    toast.configure(bg="#7f0b0b")

    label = ctk.CTkLabel(toast, text=message, text_color="white" if success else "red", font=("Arial", 14))
    label.pack(pady=20)

    # Auto-close after 2 seconds
    toast.after(2000, toast.destroy)
    
def open_dashboard(username):
    dashboard = ctk.CTkToplevel()
    dashboard.title("Dashboard")
    dashboard.geometry("400x300")
    dashboard.configure(bg="#832323")

    welcome_label = ctk.CTkLabel(dashboard, text=f"Welcome, {username}!", font=("Arial", 18), text_color="white")
    welcome_label.pack(pady=20)

    # Add more widgets here (buttons, stats, etc.)
    logout_button = ctk.CTkButton(dashboard, text="Logout", command=dashboard.destroy)
    logout_button.pack(pady=10)

# ---------- GUI ----------
app = ctk.CTk()
app.title("Login/Register")
app.geometry("720x480")

ctk.CTkLabel(app, text="Username").pack(pady=5)
username_entry = ctk.CTkEntry(app)
username_entry.pack()

ctk.CTkLabel(app, text="Password").pack(pady=5)
password_entry = ctk.CTkEntry(app, show="*")
password_entry.pack()

purple_color = "#8e44ad"
hover_purple = "#6c3483"

ctk.CTkButton(app, text="Register", command=register_user, fg_color=purple_color, hover_color=hover_purple).pack(pady=10)
ctk.CTkButton(app, text="Login", command=login_user, fg_color=purple_color, hover_color=hover_purple).pack()

status_label = ctk.CTkLabel(app, text="")
status_label.pack(pady=5)

app.mainloop()