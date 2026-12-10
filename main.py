"""
Programme principal du projet
Auteurs : Valentin PERROUX, Evan DYNAK
TEST
"""
import cv2

def main():
    cap = cv2.VideoCapture(0)
    while cap.isOpened():
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            cv2.imshow('frame', _apply_filter('', frame))
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            print("Pas de webcam ni de caméra détectée, utilisation d'une vidéo préchargée.")
            break
    cap.release()
    cv2.destroyAllWindows()

def _apply_filter(filter: str, frame):
    return frame

main()
