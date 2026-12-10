"""
Programme principal du projet
Auteurs : Valentin, Evan
"""
import cv2

def main():
    cap = cv2.VideoCapture(0)

    isWaitToClose = False
    while cap.isOpened() or isWaitToClose:
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            cv2.imshow('frame', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            print("Pas de webcam ni de caméra détectée, utilisation d'une vidéo préchargée.")
            break
    cap.release()
    cv2.destroyAllWindows()

main()
