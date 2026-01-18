import tkinter as tk
from tkinter import ttk, messagebox
import pyautogui
from PIL import Image, ImageTk, ImageGrab
import threading
import subprocess
import os
import sys
import time

# --- 核心路径逻辑 ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
APP_TITLE = "Antigravity 自动化管家"
CONFIG_FILE = os.path.join(BASE_DIR, "config.txt")
MESSAGES_FILE = os.path.join(BASE_DIR, "messages.txt")
MODEL_SELECTOR_IMG = os.path.join(BASE_DIR, "model_selector.png")
GEMINI_HIGH_IMG = os.path.join(BASE_DIR, "gemini_high.png")
SEND_BUTTON_IMG = os.path.join(BASE_DIR, "send_button.png")
AUTO_START_CHAT_SCRIPT = os.path.join(BASE_DIR, "AutoStartChat.py")

class SnippingTool:
    def __init__(self, master, callback, filename):
        self.master = master
        self.callback = callback
        self.filename = filename
        self.snip_win = tk.Toplevel(master)
        self.snip_win.attributes('-fullscreen', True)
        self.snip_win.attributes('-alpha', 0.3)
        self.snip_win.configure(cursor="cross")
        self.snip_win.attributes('-topmost', True)
        self.canvas = tk.Canvas(self.snip_win, cursor="cross", bg="grey")
        self.canvas.pack(fill="both", expand=True)
        self.start_x = None; self.start_y = None; self.rect = None
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        self.snip_win.bind("<Escape>", lambda e: self.snip_win.destroy())

    def on_button_press(self, event):
        self.start_x = event.x; self.start_y = event.y
        self.rect = self.canvas.create_rectangle(self.start_x, self.start_y, 1, 1, outline='red', width=2)

    def on_move_press(self, event):
        cur_x, cur_y = (event.x, event.y)
        self.canvas.coords(self.rect, self.start_x, self.start_y, cur_x, cur_y)

    def on_button_release(self, event):
        end_x, end_y = (event.x, event.y)
        self.snip_win.destroy()
        x1, y1, x2, y2 = min(self.start_x, end_x), min(self.start_y, end_y), max(self.start_x, end_x), max(self.start_y, end_y)
        if x2 - x1 < 5 or y2 - y1 < 5: return
        try:
            time.sleep(0.3)
            img = ImageGrab.grab(bbox=(x1, y1, x2, y2))
            img.save(self.filename)
            self.callback(f"已保存: {os.path.basename(self.filename)}")
        except Exception as e:
            messagebox.showerror("截图失败", str(e))

class AutoStartManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("600x700")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.setup_tabbed_ui()
        self.load_all_data()
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        self._last_tab_index = 0

    def setup_tabbed_ui(self):
        ttk.Label(self, text=APP_TITLE, font=("Microsoft YaHei", 18, "bold")).pack(pady=10)
        path_label = ttk.Label(self, text=f"📂 工作目录: {BASE_DIR}", foreground="gray", font=("", 9))
        path_label.pack(pady=(0, 5))
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.tab_images = ttk.Frame(self.notebook); self.notebook.add(self.tab_images, text=" 1. 图像采集 ")
        self.tab_msgs = ttk.Frame(self.notebook); self.notebook.add(self.tab_msgs, text=" 2. 消息库 ")
        self.tab_task = ttk.Frame(self.notebook); self.notebook.add(self.tab_task, text=" 3. 定时设置 ")
        self.tab_test = ttk.Frame(self.notebook); self.notebook.add(self.tab_test, text=" 4. 运行测试 ")

        self.build_images_tab(self.tab_images)
        self.build_msgs_tab(self.tab_msgs)
        self.build_task_tab(self.tab_task)
        self.build_test_tab(self.tab_test)
        
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(self, textvariable=self.status_var, relief="sunken", anchor="w", padding=(10, 5)).pack(fill="x", side="bottom")

    def build_images_tab(self, parent):
        f = ttk.Frame(parent, padding="20"); f.pack(fill="both", expand=True)
        ttk.Label(f, text="请依次捕获 UI 元素:", foreground="gray").pack(pady=(0, 10))
        for text, img, attr in [(" 📸 捕获模型选择框 ", MODEL_SELECTOR_IMG, "lbl_selector"), 
                               (" 📸 捕获目标模型文字 ", GEMINI_HIGH_IMG, "lbl_model"), 
                               (" 📸 捕获发送按钮 ", SEND_BUTTON_IMG, "lbl_send")]:
            row = ttk.Frame(f); row.pack(fill="x", pady=8)
            ttk.Button(row, text=text, command=lambda m=img: self.start_snip(m)).pack(side="left")
            label = ttk.Label(row, text=" 未就绪 ", foreground="red"); label.pack(side="left", padx=15)
            setattr(self, attr, label)
        self.update_image_status()

    def build_msgs_tab(self, parent):
        f = ttk.Frame(parent, padding="20"); f.pack(fill="both", expand=True)
        ttk.Label(f, text="在此输入问候语（每行一条）:", wraplength=500).pack(pady=(0, 5), anchor="w")
        self.msg_text = tk.Text(f, height=12, font=("Microsoft YaHei", 10))
        self.msg_text.pack(fill="both", expand=True, pady=5)
        ttk.Button(f, text=" ✅ 立即手动保存 ", command=self.save_messages).pack(pady=10)

    def build_task_tab(self, parent):
        f = ttk.Frame(parent, padding="30"); f.pack(fill="both", expand=True)
        ttk.Label(f, text="设定计划任务时间 (HH:MM):", font=("", 11)).pack(anchor="w")
        self.time_var = tk.StringVar(value="08:00")
        ttk.Entry(f, textvariable=self.time_var, font=("Consolas", 18), justify="center", width=10).pack(pady=10)
        
        # 安全相关选项
        opt_frame = ttk.LabelFrame(f, text=" 安全与自动化选项 ", padding="10")
        opt_frame.pack(fill="x", pady=10)
        
        self.shutdown_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(opt_frame, text=" 🌙 完成后 10 分钟自动关机", variable=self.shutdown_var).pack(pady=5, anchor="w")
        
        self.lock_input_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(opt_frame, text=" 🔒 运行期间锁定键鼠 (防猫骚扰/误触)", variable=self.lock_input_var).pack(pady=5, anchor="w")
        ttk.Label(opt_frame, text="注：如需中途解除锁定，请按 Ctrl+Alt+Del", foreground="gray", font=("", 8)).pack(anchor="w", padx=20)
        
        btn_frame = ttk.Frame(f); btn_frame.pack(fill="x", pady=10)
        ttk.Button(btn_frame, text=" 💾 注册计划任务 ", command=self.register_task).pack(side="left", expand=True, fill="x", padx=5)
        ttk.Button(btn_frame, text=" 🗑️ 删除现有任务 ", command=self.unregister_task).pack(side="left", expand=True, fill="x", padx=5)

    def build_test_tab(self, parent):
        f = ttk.Frame(parent, padding="40"); f.pack(fill="both", expand=True)
        ttk.Label(f, text="测试运行指南", font=("", 12, "bold")).pack(pady=(0, 10))
        ttk.Label(f, text="1. 测试期间不会触发关机。\n2. 建议先不勾选'锁定键鼠'进行测试，确保流程无误后再开启。", justify="left").pack(pady=10)
        tk.Button(f, text=" 🚀 立即运行全流程测试 ", command=self.run_test, bg="#0078d4", fg="white", font=("Microsoft YaHei", 12, "bold"), relief="flat", pady=15).pack(fill="x", pady=20)

    def update_image_status(self):
        if os.path.exists(MODEL_SELECTOR_IMG): self.lbl_selector.config(text=" 已就绪 ✅ ", foreground="#28a745")
        if os.path.exists(GEMINI_HIGH_IMG): self.lbl_model.config(text=" 已就绪 ✅ ", foreground="#28a745")
        if os.path.exists(SEND_BUTTON_IMG): self.lbl_send.config(text=" 已就绪 ✅ ", foreground="#28a745")

    def start_snip(self, filename):
        self.iconify(); time.sleep(0.5)
        SnippingTool(self, self.on_snip_done, filename)

    def on_snip_done(self, msg): self.deiconify(); self.status_var.set(msg); self.update_image_status()

    def on_tab_changed(self, event):
        current_tab = self.notebook.index("current")
        if self._last_tab_index == 1 and current_tab != 1:
            self.save_messages(silent=True)
        self._last_tab_index = current_tab

    def load_all_data(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    lines = f.readlines()
                    if len(lines) >= 1: self.time_var.set(lines[0].strip())
                    if len(lines) >= 2: self.shutdown_var.set(lines[1].strip() == "1")
                    if len(lines) >= 3: self.lock_input_var.set(lines[2].strip() == "1")
            except: pass
        if os.path.exists(MESSAGES_FILE):
            try:
                with open(MESSAGES_FILE, "r", encoding="utf-8") as f:
                    content = f.read()
                    self.msg_text.delete("1.0", "end")
                    self.msg_text.insert("1.0", content)
            except: pass

    def save_messages(self, silent=False):
        content = self.msg_text.get("1.0", "end-1c").strip()
        try:
            with open(MESSAGES_FILE, "w", encoding="utf-8") as f: f.write(content)
            if not silent:
                self.status_var.set("消息库已保存")
                messagebox.showinfo("成功", f"消息库已更新！")
            else:
                self.status_var.set("消息库已自动保存")
        except: pass

    def save_config(self):
        try:
            with open(CONFIG_FILE, "w") as f:
                f.write(f"{self.time_var.get()}\n")
                f.write(f"{'1' if self.shutdown_var.get() else '0'}\n")
                f.write(f"{'1' if self.lock_input_var.get() else '0'}\n")
        except: pass

    def register_task(self):
        t = self.time_var.get()
        if ":" not in t: messagebox.showerror("错误", "格式应为 HH:MM"); return
        try:
            self.save_config()
            self.save_messages(silent=True)
            bat_path = os.path.join(BASE_DIR, "RunAutoStart.bat")
            setup_ps = f"""
            $OutputEncoding = [System.Text.Encoding]::UTF8
            $batchFile = "{bat_path}"
            $triggerTime = "{t}"
            $action = New-ScheduledTaskAction -Execute $batchFile
            $trigger = New-ScheduledTaskTrigger -Daily -At $triggerTime
            # 增加 StartWhenAvailable (错过补跑) 和 RunLevel Highest (最高权限)
            $settings = New-ScheduledTaskSettingsSet -WakeToRun -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 2)
            
            try {{
                Register-ScheduledTask -TaskName "Antigravity_MorningGreeting" -Action $action -Trigger $trigger -Settings $settings -Force -ErrorAction Stop -RunLevel Highest
                Write-Host "SUCCESS_READY"
            }} catch {{
                Write-Error $_.Exception.Message
            }}
            """
            with open("temp_setup.ps1", "w", encoding="utf-8") as f: f.write(setup_ps)
            result = subprocess.run(
                ["powershell", "-ExecutionPolicy", "Bypass", "-File", "temp_setup.ps1"],
                capture_output=True, text=True, encoding="utf-8", errors="replace"
            )
            if "SUCCESS_READY" in result.stdout:
                messagebox.showinfo("成功", f"任务注册成功！\n时间: {t}")
            else:
                error_info = result.stderr if result.stderr.strip() else result.stdout
                messagebox.showerror("注册失败", error_info)
        except Exception as e: messagebox.showerror("错误", str(e))
        finally: 
            if os.path.exists("temp_setup.ps1"): os.remove("temp_setup.ps1")

    def unregister_task(self):
        try:
            subprocess.run(["powershell", "Unregister-ScheduledTask -TaskName 'Antigravity_MorningGreeting' -Confirm:$false"], capture_output=True)
            messagebox.showinfo("成功", "任务已取消")
        except: messagebox.showwarning("提示", "未找到任务")

    def run_test(self):
        if not os.path.exists(MODEL_SELECTOR_IMG) or not os.path.exists(GEMINI_HIGH_IMG):
            messagebox.showwarning("缺失图片", "请先完成截图"); return
        self.save_config()
        self.save_messages(silent=True)
        self.status_var.set("测试启动中...")
        threading.Thread(target=lambda: subprocess.Popen(["python", AUTO_START_CHAT_SCRIPT, "--test"], creationflags=subprocess.CREATE_NEW_CONSOLE), daemon=True).start()

    def on_closing(self):
        self.save_config()
        self.save_messages(silent=True)
        self.destroy()

if __name__ == "__main__":
    try:
        import ctypes; ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except: pass
    AutoStartManager().mainloop()
