class GestureRecognizer:
    def __init__(self):
        pass

    def recognize(self, fingers):
        if not fingers or len(fingers) != 5:
            return "UNKNOWN"
            
        # Ignore thumb for more robust cross-hand detection
        four_fingers = fingers[1:] 
        
        if four_fingers == [1, 1, 1, 1]:
            return "OPEN_PALM"
        elif four_fingers == [0, 0, 0, 0]:
            return "FIST"
        elif four_fingers == [1, 0, 0, 0]:
            return "ONE_FINGER"
        elif four_fingers == [1, 1, 1, 0]:
            return "THREE_FINGERS"
            
        return "UNKNOWN"
