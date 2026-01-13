import cv2
import pickle
import numpy as np
import time
from datetime import datetime
from win32com.client import Dispatch
from sklearn.neighbors import KNeighborsClassifier
import mysql.connector

# -------------------- SPEAK FUNCTION --------------------
def speak(text):
    try:
        Dispatch("SAPI.SpVoice").Speak(text)
    except:
        pass


# -------------------- MYSQL CONNECTION --------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="password",        # <-- YOUR MYSQL PASSWORD
    database="face_attendance"
)
cursor = db.cursor()


# -------------------- CAMERA & FACE DETECTOR --------------------
video = cv2.VideoCapture(0)
facedetect = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)


# -------------------- LOAD TRAINED DATA --------------------
with open('data/names.pkl', 'rb') as f:
    LABELS = pickle.load(f)

with open('data/faces_data.pkl', 'rb') as f:
    FACES = pickle.load(f)

print("Faces:", FACES.shape)
print("Labels:", len(LABELS))

# Safety check
if FACES.shape[0] != len(LABELS):
    raise ValueError("Faces and Labels count mismatch")


# -------------------- TRAIN KNN --------------------
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, LABELS)

DISTANCE_THRESHOLD = 15.0


# -------------------- MAIN LOOP --------------------
while True:
    ret, frame = video.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (50, 50))
        face = face.flatten().reshape(1, -1)
        face = face / 255.0

        distances, _ = knn.kneighbors(face)
        mean_distance = np.mean(distances)

        if mean_distance < DISTANCE_THRESHOLD:
            output = knn.predict(face)[0]
        else:
            output = "Unknown"

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
        cv2.putText(frame, output, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (255, 255, 255), 2)

        key = cv2.waitKey(1)

        # -------------------- ATTENDANCE LOG --------------------
        if key == ord('o') and output != "Unknown":
            speak("Attendance Taken")

            today_date = datetime.now().date()
            current_time = datetime.now().time()

            # Check duplicate attendance
            check_query = """
                SELECT * FROM attendance
                WHERE name = %s AND date = %s
            """
            cursor.execute(check_query, (output, today_date))
            record = cursor.fetchone()

            if record:
                speak("Attendance already recorded")
                print("Duplicate attendance blocked")
            else:
                insert_query = """
                    INSERT INTO attendance (name, date, time)
                    VALUES (%s, %s, %s)
                """
                cursor.execute(insert_query, (output, today_date, current_time))
                db.commit()

                print("Attendance saved to MySQL")
                speak("Attendance saved successfully")

            time.sleep(3)

    cv2.imshow("Face Recognition", frame)
    if cv2.waitKey(1) == ord('q'):
        break


# -------------------- CLEANUP --------------------
video.release()
cv2.destroyAllWindows()
cursor.close()
db.close()
