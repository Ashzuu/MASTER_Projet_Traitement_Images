"""
Programme principal du projet
Auteurs : Valentin PERROUX, Evan DYNAK
"""
import cv2

def main(path: str = ""):
    _launch(path)

def _launch(path: str):
    webCamMode = path == ""

    # Cas où on veut utiliser la webcam
    if webCamMode:
        cap = cv2.VideoCapture(0)
    # Cas où on veut utiliser une vidéo
    else:
        cap = cv2.VideoCapture(path)
    while cap.isOpened():
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            show_image('', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            break
    cap.release()
    cv2.destroyAllWindows()

def show_image(filter: str, frame):
    cv2.imshow('frame', _apply_filter(filter, frame))

def _apply_filter(filter: str, frame):
    return frame

main('')
