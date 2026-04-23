import cv2
import pyautogui
import numpy as np
import math
import time
from hand_tracker import HandTracker
from gesture_recognizer import GestureRecognizer
from command_executor import CommandExecutor

# Make pyautogui as fast as possible
pyautogui.PAUSE = 0          # Remove the default 0.1s delay after every call
pyautogui.FAILSAFE = False   # Don't crash when cursor hits screen corners

def main():
    wCam, hCam = 640, 480
    cap = cv2.VideoCapture(0)
    cap.set(3, wCam)
    cap.set(4, hCam)
    
    tracker = HandTracker(min_detection_confidence=0.8, min_tracking_confidence=0.8)
    recognizer = GestureRecognizer()
    executor = CommandExecutor()
    
    # Virtual Mouse Variables
    wScr, hScr = pyautogui.size()
    frameR = 60              # Smaller frame border = more usable area
    smooth_factor = 3        # Lower = faster response (was 5)
    plocX, plocY = 0, 0
    clocX, clocY = 0, 0
    last_click_time = 0
    deadzone = 2             # Ignore tiny movements smaller than this (pixels)
    
    print("Starting Gesture Control Application...")
    print("Controls:")
    print("  ONE FINGER (Index) = Move Mouse Cursor")
    print("  PINCH (Thumb + Index) = Left Click")
    print("  OPEN PALM (All fingers) = Scroll Up")
    print("  FIST (No fingers) = Scroll Down")
    print("  THREE FINGERS = Open Link")
    print("Press 'q' to quit.")

    while True:
        success, img = cap.read()
        if not success:
            print("Failed to read from webcam.")
            break
            
        # Flip the image horizontally for a later selfie-view display
        img = cv2.flip(img, 1)
        
        # Find hands and draw landmarks
        img = tracker.find_hands(img)
        
        # Get positions of landmarks
        lms_list = tracker.get_position(img)
        
        gesture = "UNKNOWN"
        if len(lms_list) != 0:
            # Check which fingers are up
            fingers = tracker.get_fingers_up(lms_list)
            
            # Recognize gesture
            gesture = recognizer.recognize(fingers)
            
            if gesture == "ONE_FINGER":
                # Index finger tip
                x1, y1 = lms_list[8][1], lms_list[8][2]
                # Thumb tip
                x2, y2 = lms_list[4][1], lms_list[4][2]
                
                # Draw boundary box for moving area
                cv2.rectangle(img, (frameR, frameR), (wCam - frameR, hCam - frameR), (255, 0, 255), 2)
                
                # Draw crosshair on index finger tip for precise tracking
                cv2.circle(img, (x1, y1), 10, (0, 255, 255), 2)
                cv2.line(img, (x1 - 15, y1), (x1 + 15, y1), (0, 255, 255), 2)
                cv2.line(img, (x1, y1 - 15), (x1, y1 + 15), (0, 255, 255), 2)
                
                # Convert camera coordinates to screen coordinates
                x3 = np.interp(x1, (frameR, wCam - frameR), (0, wScr))
                y3 = np.interp(y1, (frameR, hCam - frameR), (0, hScr))
                
                # Smooth values to prevent jitter
                clocX = plocX + (x3 - plocX) / smooth_factor
                clocY = plocY + (y3 - plocY) / smooth_factor
                
                # Only move if the change is bigger than the deadzone (removes tiny shakes)
                if abs(clocX - plocX) > deadzone or abs(clocY - plocY) > deadzone:
                    pyautogui.moveTo(int(clocX), int(clocY))
                
                plocX, plocY = clocX, clocY
                
                # Click logic (Pinch: thumb touches index finger)
                length = math.hypot(x2 - x1, y2 - y1)
                
                # Show distance on screen for debugging
                cv2.putText(img, f"Dist: {int(length)}", (10, 100), cv2.FONT_HERSHEY_SIMPLEX,
                            0.7, (0, 255, 0), 2, cv2.LINE_AA)
                
                if length < 35:  # Pinch threshold
                    cv2.circle(img, (x1, y1), 15, (0, 255, 0), cv2.FILLED)
                    cv2.putText(img, "CLICK!", (x1 + 20, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX,
                                0.7, (0, 255, 0), 2, cv2.LINE_AA)
                    if time.time() - last_click_time > 0.5:  # 0.5 second click cooldown
                        pyautogui.click()
                        last_click_time = time.time()
            else:
                # Execute command based on gesture (scroll, open link, etc.)
                executor.execute(gesture)
            
        # Display gesture on screen
        cv2.putText(img, f"Gesture: {gesture}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                    1, (255, 0, 0), 2, cv2.LINE_AA)
                    
        cv2.imshow("Hand Gesture Control Output", img)
        
        # Exit application gracefully on pressing 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
