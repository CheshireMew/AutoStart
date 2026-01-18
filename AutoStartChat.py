import pyautogui
import time
import subprocess
import os
import sys
import pyperclip
import random
import ctypes

# --- 核心路径逻辑 ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ANTIGRAVITY_PATH = r"D:\Software\Code\Antigravity\Antigravity.exe"
MESSAGES_FILE = os.path.join(BASE_DIR, "messages.txt")
CONFIG_FILE = os.path.join(BASE_DIR, "config.txt")
DEFAULT_GREETING = "Good morning"
SEND_BUTTON_IMG = os.path.join(BASE_DIR, "send_button.png")
MODEL_SELECTOR_IMG = os.path.join(BASE_DIR, "model_selector.png")
GEMINI_HIGH_IMG = os.path.join(BASE_DIR, "gemini_high.png")

WAIT_STEP = 20
MAX_STEPS = 4

def get_config():
    """读取配置：时间、是否关机、是否锁定输入"""
    config = {"time": "08:00", "shutdown": False, "lock": False}
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                lines = f.readlines()
                if len(lines) >= 1: config["time"] = lines[0].strip()
                if len(lines) >= 2: config["shutdown"] = (lines[1].strip() == "1")
                if len(lines) >= 3: config["lock"] = (lines[2].strip() == "1")
        except: pass
    return config

def set_block_input(lock):
    """
    锁定或解锁键盘鼠标。
    注意：此功能需要管理员权限运行脚本。
    用户可以通过 Ctrl+Alt+Del 强制解除锁定。
    """
    try:
        if lock:
            print("LOCKING INPUT: Keyboard and Mouse are now protected (Prevents kitty interruptions).")
            print("NOTE: Press Ctrl+Alt+Del to force unlock if needed.")
        else:
            print("UNLOCKING INPUT: Keyboard and Mouse are restored.")
        ctypes.windll.user32.BlockInput(lock)
    except Exception as e:
        print(f"Warning: Could not change input lock state: {e}")

def get_random_greeting():
    if os.path.exists(MESSAGES_FILE):
        try:
            with open(MESSAGES_FILE, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f.readlines() if line.strip()]
                if lines:
                    selected = random.choice(lines)
                    print(f"Randomly selected message: '{selected}'")
                    return selected
        except: pass
    return DEFAULT_GREETING

def start_app():
    print(f"Checking if Antigravity is already running...")
    if locate_and_click(MODEL_SELECTOR_IMG, confidence=0.9, timeout=2):
        print("Antigravity already open and ready.")
        return True

    print(f"Launching Antigravity...")
    try:
        subprocess.Popen([ANTIGRAVITY_PATH])
    except Exception as e:
        print(f"ERROR: Cannot launch app: {e}")
        return False
    
    for step in range(1, MAX_STEPS + 1):
        print(f"Wait Step {step}/{MAX_STEPS}: Waiting {WAIT_STEP}s for UI...")
        time.sleep(WAIT_STEP)
        if locate_and_click(MODEL_SELECTOR_IMG, confidence=0.9, timeout=5):
            print("UI detected!")
            return True
    return False

def locate_and_click(image_path, confidence=0.8, timeout=45):
    if not os.path.exists(image_path): return False
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence)
            if location:
                pyautogui.click(location)
                print(f"Clicked {os.path.basename(image_path)}")
                return True
        except: pass
        time.sleep(2)
    return False

def run_automation_logic():
    config = get_config()
    is_test = "--test" in sys.argv
    
    # 如果开启了锁定，则在自动化开始前锁定输入
    should_lock = config["lock"] and not is_test
    if should_lock:
        set_block_input(True)

    try:
        greeting = get_random_greeting()
        time.sleep(2)
        if not locate_and_click(GEMINI_HIGH_IMG, confidence=0.9, timeout=30):
            print("ERROR: Could not find model item.")
            return False

        time.sleep(2)
        pyautogui.hotkey('ctrl', 'l'); time.sleep(0.5)
        pyautogui.hotkey('ctrl', 'l'); time.sleep(1)
        
        pyperclip.copy(greeting)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(1)

        print("Searching for Send Button...")
        if locate_and_click(SEND_BUTTON_IMG, confidence=0.95, timeout=10):
            print("Clicked Send Button.")
        else:
            print("Send button not found, using Enter key fallback.")
            pyautogui.press('enter')

        print("ALL DONE.")
    finally:
        # 无论成功还是失败，都确保解锁输入
        if should_lock:
            set_block_input(False)
    
    # 检查是否需要关机
    if config["shutdown"] and not is_test:
        print("SHUTDOWN ENABLED: PC will shutdown in 10 minutes.")
        subprocess.run(["shutdown", "/s", "/t", "600"])
    
    return True

if __name__ == "__main__":
    os.chdir(BASE_DIR)
    if start_app():
        if run_automation_logic():
            sys.exit(0)
    sys.exit(1)
