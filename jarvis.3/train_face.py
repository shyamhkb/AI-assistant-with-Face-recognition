import cv2
import numpy as np
import os

recognizer = cv2.face.LBPHFaceRecognizer_create()
faces = []
labels = []

data_path = "dataset/user"

for file in os.listdir(data_path):
    img = cv2.imread(os.path.join(data_path, file), cv2.IMREAD_GRAYSCALE)
    faces.append(img)
    labels.append(1)

recognizer.train(faces, np.array(labels))
recognizer.save("trainer.yml")

print("Training complete")
