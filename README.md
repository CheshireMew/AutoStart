# Antigravity AutoStart Manager

[English](#english) | [简体中文](#chinese)

<a name="chinese"></a>

## 🚀 项目简介 (Chinese)

**Antigravity AutoStart Manager** 是一个强大的自动化脚本，专为 Antigravity 桌面端设计。它能让你的电脑在每天早晨自动从睡眠中唤醒，启动应用并随机发送一条清晨问候语。

### ✨ 核心功能

- **图形化管理界面**：通过简单的选项卡完成截图采集、定时设置和消息库管理。
- **图像识别自动化**：使用 `PyAutoGUI` 模拟人类视觉，精准定位模型选择框及发送按钮。
- **智能唤醒与驱动**：利用 Windows 任务计划程序实现 S3 状态自动唤醒。
- **全方位安全保护**：
  - **锁定输入**：运行期间锁定键盘鼠标，防止猫咪或误触打断流程。
  - **延时关机**：任务完成后可自动开启 10 分钟倒计时关机。
- **随机语料库**：支持多行消息库，每天随机选取一句发送。

---

<a name="english"></a>

## 🚀 Introduction (English)

**Antigravity AutoStart Manager** is a robust automation suite designed for the Antigravity desktop application. It automates the entire morning routine: waking your PC from sleep, launching the app, and sending a randomly selected greeting message.

### ✨ Key Features

- **Tabbed GUI Manager**: Easy setup for image capture, scheduling, and message library.
- **Image-Based Automation**: Uses `PyAutoGUI` for reliable interaction regardless of UI complexity.
- **Hardware Wake-up**: Native integration with Windows Task Scheduler (Wake-on-RTC).
- **Safety & Protection**:
  - **Input Blocking**: Locks keyboard and mouse during automation to prevent accidental interference.
  - **Auto-Shutdown**: Optional 10-minute delayed shutdown after tasks are completed.
- **Randomized Greetings**: Supports a custom list of messages for varied morning interactions.

---

## 🛠️ 安装与准备 (Installation)

### 1. 环境依赖 (Prerequisites)

- Python 3.8+
- Windows 10/11
- Antigravity Desktop App

### 2. 快速起步 (Quick Start)

1. 克隆本项目并安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
2. 双击运行 `RunManager.bat`。
3. 在 **[图像采集]** 标签页中，点击按钮并框选 Antigravity 界面上的三个关键元素（模型框、目标模型、发送按钮）。
4. 在 **[定时设置]** 标签页中设定时间并点击 **“注册计划任务”**。

## 📖 使用指南 (Usage)

- **RunManager.bat**: 启动管理 GUI 工具。
- **RunAutoStart.bat**: 计划任务会自动调用此脚本进行自动化操作。
- **解锁锁定**: 如在运行期间被锁定且需紧急退出，请按 `Ctrl+Alt+Del`。

## ⚠️ 注意事项 (Notes)

- **管理权限**：注册计划任务和启用锁定输入功能通常需要**以管理员身份运行**。
- **电源设置**：请确保 Windows 电源选项中已开启“允许唤醒计时器”。

## ⚖️ 开源协议 (License)

本项目采用 [MIT License](LICENSE) 开源协议。
