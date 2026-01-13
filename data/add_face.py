import cv2
import pickle
import numpy as np
import os

os.makedirs('data', exist_ok=True)

video = cv2.VideoCapture(0)

# address = "http://10.239.9.37:8080/video"
# video = cv2.VideoCapture(address)

facedetect = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

name = input("Enter the name: ")
face_dataset = []
i = 0

if not video.isOpened():
    print("Camera error")
    exit()

while True:
    ret, frame = video.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (50, 50))

        if len(face_dataset) < 100 and i % 10 == 0:
            face_dataset.append(face)

        i += 1

        cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
        cv2.putText(frame, str(len(face_dataset)), (50,50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

    cv2.imshow("Add Face", frame)
    if cv2.waitKey(1) == ord('q') or len(face_dataset) == 100:
        break

video.release()
cv2.destroyAllWindows()

# Convert + normalize
face_dataset = np.array(face_dataset).reshape(len(face_dataset), -1)
face_dataset = face_dataset / 255.0

# Save labels
names_path = "data/names.pkl"
faces_path = "data/faces_data.pkl"

if os.path.exists(names_path):
    with open(names_path, 'rb') as f:
        names = pickle.load(f)
else:
    names = []

names.extend([name] * len(face_dataset))

with open(names_path, 'wb') as f:
    pickle.dump(names, f)

# Save faces
if os.path.exists(faces_path):
    with open(faces_path, 'rb') as f:
        faces = pickle.load(f)
    faces = np.vstack((faces, face_dataset))
else:
    faces = face_dataset

with open(faces_path, 'wb') as f:
    pickle.dump(faces, f)

print("✅ Face data saved")
