"""
梦幻西游多开工具 - 自动启动5个客户端并点击下一步
需要先安装: pip install pywinauto pywin32
打包命令: pyinstaller --onefile --windowed mhxy_launcher.spec
"""

import subprocess
import time
import json
import os
import sys
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog
    from pywinauto import Application, timings
    from pywinauto.controls.hwndwrapper import HwndWrapper
    import winreg
except ImportError as e:
    print(f"缺少依赖库，请先安装: pip install pywinauto pywin32")
    input("按回车退出...")
    sys.exit(1)


CONFIG_FILE = Path(__file__).parent / "config.json"
APP_NAME = "梦幻西游"
EXE_NAME = "my.exe"


def load_config():
    """加载保存的路径"""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {}


def save_config(game_path):
    """保存游戏路径"""
    config = {"game_path": game_path}
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def find_game_path():
    """尝试自动查找游戏路径"""
    # 方案1: 检查默认安装目录
    default_paths = [
        r"C:\Program Files\梦幻西游",
        r"C:\Program Files (x86)\梦幻西游",
        r"C:\Program Files\My",
        r"C:\Program Files (x86)\My",
        os.path.expanduser(r"C:\Program Files\My"),
    ]
    
    for path in default_paths:
        exe_path = Path(path) / EXE_NAME
        if exe_path.exists():
            return str(exe_path)
        
        # 检查目录下有没有 my.exe
        for parent in Path(path).parents:
            exe_path = parent / EXE_NAME
            if exe_path.exists():
                return str(exe_path)

    # 方案2: 搜索 C 盘根目录下的 My 文件夹
    try:
        for root, dirs, files in os.walk("C:\\"):
            if EXE_NAME in files:
                return os.path.join(root, EXE_NAME)
    except:
        pass

    return None


def select_game_path():
    """让用户手动选择游戏路径"""
    root = tk.Tk()
    root.withdraw()
    
    file_path = filedialog.askopenfilename(
        title="选择 梦幻西游 启动程序",
        filetypes=[("可执行文件", "*.exe"), ("所有文件", "*.*")],
        initialdir="C:\\Program Files"
    )
    
    root.destroy()
    return file_path if file_path else None


def wait_for_window(app, timeout=30):
    """等待窗口出现"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            windows = app.windows()
            if windows:
                return windows[0]
        except:
            pass
        time.sleep(0.5)
    return None


def click_button_by_text(window, text_contains, timeout=10):
    """根据按钮文本查找并点击"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            # 遍历所有控件
            for child in window.children():
                try:
                    ctrl_text = child.window_text()
                    if ctrl_text and text_contains in ctrl_text:
                        # 点击这个控件
                        rect = child.rectangle()
                        # 使用相对坐标点击中心
                        x = (rect.left + rect.right) // 2
                        y = (rect.top + rect.bottom) // 2
                        from pywinauto import mouse
                        mouse.click(coords=(x, y))
                        return True
                except:
                    continue
        except:
            pass
        time.sleep(0.3)
    return False


def launch_and_setup(game_path, index, root_progress):
    """启动一个客户端并完成初始化"""
    print(f"  正在启动第 {index} 个客户端...")
    root_progress.update()
    
    try:
        # 启动游戏
        app = Application(backend="win32").start(game_path, timeout=5)
        print(f"    进程已启动")
        
        # 等待窗口出现 (超时30秒)
        window = wait_for_window(app, timeout=30)
        if not window:
            print(f"    警告: 第 {index} 个客户端窗口未找到")
            return False
        
        print(f"    窗口已找到，正在等待加载...")
        time.sleep(2)  # 等待加载
        
        # 尝试点击"下一步"按钮
        clicked = click_button_by_text(window, "下一步", timeout=10)
        if clicked:
            print(f"    已点击'下一步'")
        else:
            print(f"    未找到'下一步'按钮，跳过点击")
        
        return True
        
    except Exception as e:
        print(f"    启动失败: {e}")
        return False


def start_multi_launch(game_path, num_clients=5):
    """启动多个客户端"""
    import tkinter as tk
    
    progress_window = tk.Tk()
    progress_window.title("启动中...")
    progress_window.geometry("400x200")
    progress_window.resizable(False, False)
    
    # 居中
    progress_window.update_idletasks()
    x = (progress_window.winfo_screenwidth() // 2) - (400 // 2)
    y = (progress_window.winfo_screenheight() // 2) - (200 // 2)
    progress_window.geometry(f"400x200+{x}+{y}")
    
    tk.Label(progress_window, text="正在启动客户端...", font=("Arial", 14)).pack(pady=20)
    
    text_area = tk.Text(progress_window, height=6, width=40)
    text_area.pack(pady=10)
    text_area.insert(tk.END, f"游戏路径: {game_path}\n")
    text_area.insert(tk.END, f"即将启动 {num_clients} 个客户端...\n")
    text_area.see(tk.END)
    
    progress_window.update()
    
    success_count = 0
    
    for i in range(1, num_clients + 1):
        text_area.insert(tk.END, f"\n启动第 {i} 个...\n")
        text_area.see(tk.END)
        progress_window.update()
        
        if launch_and_setup(game_path, i, progress_window):
            success_count += 1
            text_area.insert(tk.END, f"  ✓ 完成\n")
        else:
            text_area.insert(tk.END, f"  ✗ 失败\n")
        
        text_area.see(tk.END)
        progress_window.update()
        
        # 每个客户端间隔1秒
        if i < num_clients:
            time.sleep(1)
    
    text_area.insert(tk.END, f"\n完成! 成功: {success_count}/{num_clients}\n")
    text_area.see(tk.END)
    progress_window.update()
    
    tk.Label(progress_window, text="请在每个窗口扫码登录", font=("Arial", 12, "bold"), fg="green").pack(pady=10)
    
    def on_close():
        progress_window.destroy()
        sys.exit(0)
    
    progress_window.protocol("WM_DELETE_WINDOW", on_close)
    progress_window.mainloop()


def main():
    print("=" * 50)
    print("  梦幻西游多开工具")
    print("=" * 50)
    
    # 加载配置
    config = load_config()
    game_path = config.get("game_path")
    
    # 检查路径是否有效
    if game_path and os.path.exists(game_path):
        print(f"已保存路径: {game_path}")
    else:
        print("未找到保存的路径或路径无效")
        game_path = None
    
    # 尝试自动查找
    if not game_path:
        print("正在自动查找游戏...")
        found = find_game_path()
        if found:
            game_path = found
            print(f"找到游戏: {game_path}")
        else:
            print("自动查找失败，请手动选择")
    
    # 手动选择（如果需要）
    if not game_path or not os.path.exists(game_path):
        print("请选择 my.exe 文件...")
        selected = select_game_path()
        if not selected:
            input("未选择文件，按回车退出...")
            sys.exit(0)
        game_path = selected
    
    # 保存路径
    save_config(game_path)
    print(f"\n游戏路径: {game_path}")
    
    # 询问客户端数量
    root = tk.Tk()
    root.withdraw()
    
    num_str = simpledialog.askstring("设置", "请输入要启动的客户端数量:", initialvalue="5")
    if not num_str:
        num_clients = 5
    else:
        try:
            num_clients = int(num_str)
            if num_clients < 1:
                num_clients = 1
            elif num_clients > 20:
                num_clients = 20
        except:
            num_clients = 5
    
    root.destroy()
    
    print(f"\n准备启动 {num_clients} 个客户端...")
    print("-" * 50)
    
    # 启动多开
    start_multi_launch(game_path, num_clients)


if __name__ == "__main__":
    main()