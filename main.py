#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MP4批量转录工具 - Linear风格极简界面
遵循 Linear Design System: 暗色底 / 紫调强调 / 极简留白 / 精确排版
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import glob

# 国内镜像，避免 HuggingFace 连接超时
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

# 尝试导入faster-whisper
try:
    from faster_whisper import WhisperModel
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False


# ─────────────────────────────────────────────────────────
# Linear Design Tokens
# ─────────────────────────────────────────────────────────
C_BG         = "#0D0D0F"   # 底层背景，深黑
C_SURFACE    = "#16161A"   # 卡片/面板背景
C_SURFACE2   = "#1C1C22"   # 输入框背景，略亮
C_BORDER     = "#2A2A32"   # 细边框，极低对比
C_BORDER2    = "#3A3A44"   # hover 边框
C_TEXT       = "#E8E8ED"   # 主文字，近白
C_TEXT2      = "#8B8B96"   # 次级文字，灰
C_ACCENT     = "#5E6AD2"   # Linear 标志紫
C_ACCENT_H   = "#7B7EC8"   # hover 紫
C_ACCENT_DIM = "#3D4278"   # 按下态
C_SUCCESS    = "#4ADE80"   # 绿色
C_DANGER     = "#EF4444"   # 错误红
C_WARN       = "#F59E0B"   # 警告黄


# ─────────────────────────────────────────────────────────
# Linear-styled App
# ─────────────────────────────────────────────────────────
class TranscriberApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MP4 批量转录")
        self.root.configure(bg=C_BG)
        self.root.geometry("780x540")
        self.root.resizable(False, False)

        # 变量
        self.folder_path = tk.StringVar()
        self.is_running  = False
        self.model       = None
        self.stop_flag   = threading.Event()
        self.mp4_count   = 0

        self._build_style()
        self._build_ui()

    # ────────────────────────────────────────────────────
    # Style
    # ────────────────────────────────────────────────────
    def _build_style(self):
        s = ttk.Style()
        s.theme_use("clam")

        # 整体背景
        s.configure("TFrame", background=C_BG)
        s.configure("Surface.TFrame", background=C_SURFACE)

        # 标签
        s.configure("TLabel",
                    background=C_BG,
                    foreground=C_TEXT2,
                    font=("Segoe UI", 12))
        s.configure("Title.TLabel",
                    background=C_BG,
                    foreground=C_TEXT,
                    font=("Segoe UI", 18, "bold"))
        s.configure("H1.TLabel",
                    background=C_SURFACE,
                    foreground=C_TEXT,
                    font=("Segoe UI", 13, "bold"))
        s.configure("Meta.TLabel",
                    background=C_SURFACE,
                    foreground=C_TEXT2,
                    font=("Segoe UI", 11))
        s.configure("Log.TLabel",
                    background=C_BG,
                    foreground=C_TEXT2,
                    font=("Consolas", 10))

        # 输入框
        s.configure("TEntry",
                    fieldbackground=C_SURFACE2,
                    foreground=C_TEXT,
                    borderwidth=0,
                    relief="flat",
                    insertcolor=C_TEXT,
                    font=("Segoe UI", 12))


        # 按钮 - 主按钮（紫底）
        s.configure("Accent.TButton",
                    background=C_ACCENT,
                    foreground=C_TEXT,
                    borderwidth=0,
                    relief="flat",
                    font=("Segoe UI", 12, "bold"),
                    padding=(20, 8))
        s.map("Accent.TButton",
              background=[("active",    C_ACCENT_H),
                          ("pressed",   C_ACCENT_DIM),
                          ("disabled",  C_BORDER)])

        # 按钮 - 次按钮（幽灵边框）
        s.configure("Ghost.TButton",
                    background="transparent",
                    foreground=C_TEXT2,
                    borderwidth=1,
                    relief="flat",
                    font=("Segoe UI", 12),
                    padding=(16, 8))
        s.map("Ghost.TButton",
              background=[("active",    C_SURFACE2),
                          ("pressed",   C_BORDER)],
              foreground=[("active",    C_TEXT)])

        # 进度条
        s.configure("Linear.Horizontal.TProgressbar",
                    background=C_BORDER,
                    troughcolor=C_SURFACE,
                    borderwidth=0,
                    thickness=4)

    # ────────────────────────────────────────────────────
    # UI 布局
    # ────────────────────────────────────────────────────
    def _build_ui(self):
        #
        # 标题行
        #
        title_frame = tk.Frame(self.root, bg=C_BG)
        title_frame.pack(fill="x", padx=32, pady=(24, 0))

        tk.Label(title_frame, text="MP4 批量转录",
                bg=C_BG, fg=C_TEXT,
                font=("Segoe UI", 18, "bold")).pack(side="left")

        # 状态指示点
        self.status_dot = tk.Canvas(title_frame, width=8, height=8,
                                    bg=C_BG, highlightthickness=0)
        self.status_dot.create_oval(0, 0, 8, 8, fill=C_TEXT2, outline="")
        self.status_dot.pack(side="right", pady=6)

        self.status_label = tk.Label(title_frame, text="待机",
                                     font=("Segoe UI", 10),
                                     fg=C_TEXT2, bg=C_BG)
        self.status_label.pack(side="right", padx=6, pady=6)

        #
        # 分隔线
        #
        tk.Frame(self.root, height=1, bg=C_BORDER).pack(fill="x", padx=32)

        #
        # 文件夹选择面板
        #
        folder_panel = tk.Frame(self.root, bg=C_SURFACE)
        folder_panel.pack(fill="x", padx=32, pady=(20, 0))

        tk.Label(folder_panel, text="文件夹",
                bg=C_SURFACE, fg=C_TEXT,
                font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(14, 6))

        input_row = tk.Frame(folder_panel, bg=C_SURFACE)
        input_row.pack(fill="x", pady=(0, 14))

        self.path_entry = ttk.Entry(input_row, style="TEntry",
                                    textvariable=self.folder_path)
        self.path_entry.configure(font=("Segoe UI", 12))
        self.path_entry.pack(side="left", fill="x", expand=True, ipady=8)

        browse_btn = ttk.Button(input_row, text="浏览",
                               style="Accent.TButton",
                               command=self.browse_folder)
        browse_btn.pack(side="left", padx=(8, 0))

        #
        # 文件列表面板
        #
        file_panel = tk.Frame(self.root, bg=C_SURFACE)
        file_panel.pack(fill="both", expand=True, padx=32, pady=(12, 0))

        self.file_header = tk.Label(file_panel, text="未选择文件夹",
                                    font=("Segoe UI", 11),
                                    fg=C_TEXT2, bg=C_SURFACE)
        self.file_header.pack(anchor="w", pady=(12, 4))

        # 文件列表（Listbox + Scrollbar）
        list_frame = tk.Frame(file_panel, bg=C_SURFACE)
        list_frame.pack(fill="both", expand=True, pady=(0, 12))

        scroll_y = ttk.Scrollbar(list_frame)
        scroll_y.pack(side="right", fill="y")

        self.file_list = tk.Listbox(list_frame,
                                    bg=C_SURFACE2,
                                    fg=C_TEXT,
                                    selectbackground=C_ACCENT,
                                    selectforeground=C_TEXT,
                                    highlightthickness=0,
                                    relief="flat",
                                    borderwidth=0,
                                    font=("Consolas", 10),
                                    yscrollcommand=scroll_y.set,
                                    activestyle="none")
        self.file_list.pack(side="left", fill="both", expand=True)
        scroll_y.config(command=self.file_list.yview)

        #
        # 底部操作栏
        #
        bottom = tk.Frame(self.root, bg=C_BG)
        bottom.pack(fill="x", padx=32, pady=20)

        # 进度文字（白色，靠左）
        self.progress_label = tk.Label(bottom, text="",
                                      font=("Segoe UI", 10),
                                      fg=C_TEXT, bg=C_BG)
        self.progress_label.pack(side="left")

        # 进度条（深灰底 + 紫色填充，左对齐）
        ttk.Style().configure("Linear.Horizontal.TProgressbar",
                              background=C_ACCENT,
                              troughcolor=C_SURFACE,
                              borderwidth=0,
                              thickness=6)
        self.progress_bar = ttk.Progressbar(bottom,
            style="Linear.Horizontal.TProgressbar",
            mode="determinate", length=200)
        self.progress_bar.pack(side="left", padx=(12, 0), pady=0)

        # 主按钮
        self.action_btn = tk.Button(bottom, text="开始转录",
                                    bg=C_ACCENT, fg=C_TEXT,
                                    activebackground=C_ACCENT_H,
                                    activeforeground=C_TEXT,
                                    relief="flat", border=0,
                                    cursor="hand2",
                                    font=("Segoe UI", 12, "bold"),
                                    padx=24, pady=8,
                                    command=self.toggle_transcription)
        self.action_btn.pack(side="right")

    # ────────────────────────────────────────────────────
    # 状态更新
    # ────────────────────────────────────────────────────
    def _set_status(self, text, color):
        self.status_label.config(text=text, fg=color)
        self.status_dot.delete("all")
        self.status_dot.create_oval(0, 0, 8, 8, fill=color, outline="")

    def _log(self, message):
        """向文件列表追加一行"""
        self.file_list.insert("end", f"  {message}")
        self.file_list.see("end")

    def _log_clear(self):
        self.file_list.delete(0, "end")

    # ────────────────────────────────────────────────────
    # 交互
    # ────────────────────────────────────────────────────
    def browse_folder(self):
        folder = filedialog.askdirectory(title="选择 MP4 文件夹")
        if not folder:
            return
        self.folder_path.set(folder)

        mp4_files = sorted(set(
            glob.glob(os.path.join(folder, "*.mp4")) +
            glob.glob(os.path.join(folder, "*.MP4"))
        ))
        self.mp4_count = len(mp4_files)
        self._log_clear()

        if self.mp4_count == 0:
            self.file_header.config(text="文件夹为空，未找到 MP4 文件")
            self._set_status("空目录", C_TEXT2)
        else:
            self.file_header.config(text=f"共 {self.mp4_count} 个文件")
            self._set_status(f"{self.mp4_count} 个", C_SUCCESS)
            self._log(f"已选择: {folder}")
            self._log(f"找到 {self.mp4_count} 个 MP4:")
            for f in mp4_files:
                self._log(f"  {os.path.basename(f)}")

    def load_model(self):
        self._log("加载模型 base...")
        try:
            self.model = WhisperModel("base", device="cpu", compute_type="int8")
            self._log("模型加载成功")
            return True
        except Exception as e:
            self._log(f"模型加载失败: {e}")
            messagebox.showerror("错误", f"模型加载失败:\n{e}")
            return False

    def transcribe_file(self, mp4_path, output_folder):
        name = os.path.splitext(os.path.basename(mp4_path))[0]
        out_md = os.path.join(output_folder, f"{name}.md")
        try:
            self._log(f"转录中: {name}")
            segments, info = self.model.transcribe(mp4_path, language="zh", beam_size=5)
            paragraphs = [s.text.strip() for s in segments if s.text.strip()]
            with open(out_md, "w", encoding="utf-8") as f:
                f.write(f"# {name}\n\n")
                f.write(f"**源文件**: {os.path.basename(mp4_path)}\n\n")
                f.write(f"**语言**: {info.language} "
                        f"(概率: {info.language_probability:.2f})\n\n")
                f.write("---\n\n")
                f.write("\n\n".join(paragraphs))
            self._log(f"完成: {name}.md")
            return True
        except Exception as e:
            self._log(f"失败: {os.path.basename(mp4_path)} - {e}")
            return False

    # ────────────────────────────────────────────────────
    # 主切换逻辑
    # ────────────────────────────────────────────────────
    def toggle_transcription(self):
        if self.is_running:
            self.stop_flag.set()
            self._log("正在停止...")
            self.action_btn.config(text="停止中...", state="disabled")
            return

        if not WHISPER_AVAILABLE:
            messagebox.showerror("错误", "faster-whisper 未安装!")
            return

        folder = self.folder_path.get()
        if not folder or not os.path.isdir(folder):
            messagebox.showwarning("警告", "请先选择有效文件夹")
            return

        mp4_files = sorted(set(
            glob.glob(os.path.join(folder, "*.mp4")) +
            glob.glob(os.path.join(folder, "*.MP4"))
        ))
        if not mp4_files:
            messagebox.showwarning("警告", "未找到 MP4 文件")
            return

        if not self.load_model():
            return

        self.is_running = True
        self.stop_flag.clear()
        self.action_btn.config(text="停止转录", bg=C_DANGER,
                               activebackground="#DC2626")
        self._set_status("运行中", C_ACCENT)
        self._log(f"开始转录 {len(mp4_files)} 个文件...")

        t = threading.Thread(target=self._transcribe_thread,
                             args=(mp4_files, folder), daemon=True)
        t.start()

    def _transcribe_thread(self, mp4_files, output_folder):
        total = len(mp4_files)
        ok, fail = 0, 0
        self.progress_bar["maximum"] = total
        self.progress_bar["value"] = 0

        for i, f in enumerate(mp4_files):
            if self.stop_flag.is_set():
                self._log("已停止")
                break
            self.progress_label.config(
                text=f"处理中 {i+1}/{total}")
            if self.transcribe_file(f, output_folder):
                ok += 1
            else:
                fail += 1
            self.progress_bar["value"] = i + 1

        self.is_running = False
        self.action_btn.config(text="开始转录", bg=C_ACCENT,
                               activebackground=C_ACCENT_H,
                               state="normal")
        self.progress_label.config(text=f"完成 {ok} 成功 · {fail} 失败")
        self._set_status("完成", C_SUCCESS if fail == 0 else C_WARN)
        self._log(f"转录结束: {ok} 成功, {fail} 失败")
        messagebox.showinfo("完成", f"转录完成\n成功: {ok}\n失败: {fail}")


# ─────────────────────────────────────────────────────────
# main
# ─────────────────────────────────────────────────────────
def main():
    if not WHISPER_AVAILABLE:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("错误", "faster-whisper 未安装!\n运行: pip install faster-whisper")
        return
    root = tk.Tk()
    TranscriberApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
