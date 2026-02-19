import cv2
import numpy as np
import time

MORSE_CODE_DICT = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E',
    '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I', '.---': 'J',
    '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O',
    '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T',
    '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y',
    '--..': 'Z', '-----': '0', '.----': '1', '..---': '2',
    '...--': '3', '....-': '4', '.....': '5', '-....': '6',
    '--...': '7', '---..': '8', '----.': '9'
}

def morse_decode(morse_sequence):
    words = morse_sequence.strip().split('   ')
    decoded = []
    for word in words:
        letters = word.split()
        decoded_word = ''.join([MORSE_CODE_DICT.get(l, '?') for l in letters])
        decoded.append(decoded_word)
    return ' '.join(decoded)

# eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# EYE_AR_THRESH = 0.21  # Not used, but kept for reference
# DOT_DURATION = 0.2
# DASH_DURATION = 0.5
# LETTER_PAUSE = 1.0
# WORD_PAUSE = 2.0

# cap = cv2.VideoCapture(0)
# blink_start = None
# morse_sequence = ''
# last_blink_time = time.time()

# print("Blink: short = dot, long = dash. Pause to separate letters/words. Press 'q' to quit.")

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break
#     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#     eyes = eye_cascade.detectMultiScale(gray, 1.3, 5)

#     eyes_open = len(eyes) >= 2  # crude check: both eyes detected

#     if not eyes_open:
#         if blink_start is None:
#             blink_start = time.time()
#     else:
#         if blink_start is not None:
#             blink_duration = time.time() - blink_start
#             if blink_duration < DOT_DURATION:
#                 pass  # ignore accidental blink
#             elif blink_duration < DASH_DURATION:
#                 morse_sequence += '.'
#                 print('.', end='', flush=True)
#             else:
#                 morse_sequence += '-'
#                 print('-', end='', flush=True)
#             last_blink_time = time.time()
#             blink_start = None

#     # Check for pauses to separate letters/words
#     if blink_start is None and (time.time() - last_blink_time) > LETTER_PAUSE and morse_sequence:
#         print(' ', end='', flush=True)
#         morse_sequence += ' '
#         last_blink_time = time.time()

#     if blink_start is None and (time.time() - last_blink_time) > WORD_PAUSE and morse_sequence:
#         print('   ', end='', flush=True)
#         morse_sequence += '   '
#         last_blink_time = time.time()

#     cv2.imshow("Eye Morse Tracker", frame)
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# cap.release()
# cv2.destroyAllWindows()

# decoded_message = morse_decode(morse_sequence)
# print("\nDecoded message:", decoded_message)
