import cv2
import mediapipe as mp

class GestureController:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(max_num_hands=1)

        self.prev_x = 0
        self.prev_y = 0

    def get_action(self):
        ret, frame = self.cap.read()
        if not ret:
            return "NONE"

        frame = cv2.flip(frame, 1)
        
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb)

        action = "NONE"

        if result.multi_hand_landmarks:
            hand = result.multi_hand_landmarks[0]

            cx = int(hand.landmark[0].x * w)
            cy = int(hand.landmark[0].y * h)

            # smoothing
            cx = int(0.8 * self.prev_x + 0.2 * cx)
            cy = int(0.8 * self.prev_y + 0.2 * cy)

            self.prev_x, self.prev_y = cx, cy

            if cx < w * 0.3:
                action = "LEFT"
            elif cx > w * 0.7:
                action = "RIGHT"
            elif cy < h * 0.4:
                action = "JUMP"
            elif cy > h * 0.7:
                action = "SLIDE"

            cv2.putText(frame, action, (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        cv2.imshow("Gesture Control", frame)
        cv2.waitKey(1)

        return action