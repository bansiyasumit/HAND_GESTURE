import pyautogui
import time
import webbrowser
import os

class CommandExecutor:
    def __init__(self):
        self.last_command_time = 0
        self.cooldown = 1.0 # 1 second cooldown to avoid spamming commands
        
    def execute(self, gesture):
        current_time = time.time()
        
        # Only execute if cooldown has passed
        if current_time - self.last_command_time < self.cooldown:
            return False
            
        # Reset cooldown back to default 1.0 for most commands
        self.cooldown = 1.0
            
        executed = False
        
        if gesture == "OPEN_PALM":
            # Scroll up / Page Up
            print("Action: Scroll Up")
            pyautogui.press("pageup")
            executed = True
        elif gesture == "FIST":
            # Scroll down / Page Down
            print("Action: Scroll Down")
            pyautogui.press("pagedown")
            executed = True
        elif gesture == "THREE_FINGERS":
            # Open a Link or a File
            print("Action: Open Link")
            # Example 1: Open a website
            webbrowser.open("https://www.google.com")
            
            # Example 2: Open a file (Uncomment the lines below to use instead)
            # file_path = r"C:\path\to\your\document.pdf" 
            # if os.path.exists(file_path):
            #     os.startfile(file_path)
            
            # Use a longer cooldown so it doesn't open 10 tabs at once!
            self.cooldown = 5.0 
            executed = True
            
        if executed:
            self.last_command_time = current_time
            
        return executed
