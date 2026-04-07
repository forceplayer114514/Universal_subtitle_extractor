import cv2
import os
import sys
import ctypes
import ctypes.wintypes
import subprocess
import threading
import queue
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
from PIL import Image, ImageTk
import yt_dlp
from rapidocr_onnxruntime import RapidOCR
import difflib

import time
import traceback
import re
import json

# ============================================================
# 0. Internationalization (i18n)
# ============================================================

TRANSLATIONS = {
    "en": {
        "window_title": "Subtitle Extractor v1",
        "main_title": "🚀 High-Speed Media Data Extraction Engine",
        "tab_general": "⚙️ 1. General Config",
        "tab_ocr": "👁️ 2. Vision OCR Module",
        "tab_whisper": "🎧 3. Whisper Transcription",
        "tab_api": "🌐 4. Platform API Subtitles",
        "input_source": "Input Source (URL / Local):",
        "btn_local_video": "Local Video",
        "btn_local_audio": "Local Audio",
        "save_dir_label": "Save Directory:",
        "btn_browse": "Browse...",
        "gpu_frame": "GPU Selection (OCR DirectML Hardware Mapping)",
        "gpu_auto": "✅ Auto Recommended",
        "btn_save_config": "💾 Save Current Config",
        "chk_manual_roi": "Enable Mouse Crop (Pause on first subtitle for precise selection)",
        "lbl_cores": "Multi-Core:",
        "lbl_scan_pct": "Default Bottom Scan %:",
        "btn_start_ocr": "🚀 Start Subtitle Extraction",
        "btn_stop": "⏹️ Force Stop",
        "whisper_frame": "Whisper DirectCompute Native Engine Config",
        "whisper_info": "Const-me/Whisper: Native C++ DirectCompute GPU Accelerated Engine (No CUDA/ONNX)",
        "lbl_model_path": "GGML Model Path:",
        "lbl_language": "Language:",
        "lbl_translate": "Translate:",
        "lbl_gpu_adapter": "GPU Adapter (blank=auto):",
        "whisper_hint1": "⚡ Runtime engine calls _internal/main.exe by default, ensure it exists",
        "whisper_hint2": "⚡ Place GGML model files (e.g. ggml-medium.bin) in whisper/models/ directory",
        "btn_start_whisper": "🎧 Start Audio Transcription",
        "api_info": "ℹ️ Platform note: This feature only supports Bilibili and YouTube, and the video must have built-in subtitles.\nThe system will auto-detect your link and trigger the corresponding API protocol.",
        "smart_fetch_title": "Smart Fetch Logic:",
        "smart_fetch_body": "1. Priority: Scan & extract [Uploader Subtitles] (highest accuracy)\n2. Fallback: Scan & download [Auto AI-generated Subtitles]\n3. If no subtitle data responds, stop and suggest using Vision/Audio extraction.",
        "btn_start_api": "🌐 Sniff & Fetch Subtitles",
        "lbl_log": "💡 Real-time Terminal Log (Global Log):",
        "roi_hint": "Please select the subtitle region, or click 'Next' to skip",
        "roi_no_sel": "No selection yet",
        "roi_confirm": "✅ Confirm Selection",
        "roi_skip": "⏭️ Next",
        "warn_title": "Warning",
        "warn_empty_url": "URL cannot be empty!",
        "err_title": "Error",
        "ft_video": "Video Files",
        "ft_audio": "Audio Files",
    },
    "zh": {
        "window_title": "字幕提取器v1",
        "main_title": "🚀 极速媒体数据提取引擎",
        "tab_general": "⚙️ 1. 通用配置",
        "tab_ocr": "👁️ 2. 视觉 OCR 模块",
        "tab_whisper": "🎧 3. Whisper 语音转录",
        "tab_api": "🌐 4. 平台 API 字幕抓取",
        "input_source": "输入来源 (链接/本地):",
        "btn_local_video": "本地视频",
        "btn_local_audio": "本地音频",
        "save_dir_label": "保存目录路径:",
        "btn_browse": "浏览...",
        "gpu_frame": "显卡选择 (OCR DirectML 硬件映射)",
        "gpu_auto": "✅ 自动推荐",
        "btn_save_config": "💾 保存当前配置",
        "chk_manual_roi": "启用鼠标截取 (检测到首条字幕时暂停以供精准框选)",
        "lbl_cores": "多核并发:",
        "lbl_scan_pct": "默认底部扫描 %:",
        "btn_start_ocr": "🚀 启动字幕物理提取",
        "btn_stop": "⏹️ 强制停止",
        "whisper_frame": "Whisper DirectCompute 原生引擎配置",
        "whisper_info": "Const-me/Whisper: 原生 C++ DirectCompute GPU 加速引擎 (无需 CUDA/ONNX)",
        "lbl_model_path": "GGML 模型路径:",
        "lbl_language": "语言:",
        "lbl_translate": "翻译:",
        "lbl_gpu_adapter": "GPU 适配器 (留空=自动):",
        "whisper_hint1": "⚡ 运行时引擎默认调用 _internal/main.exe，请确保文件存在",
        "whisper_hint2": "⚡ 需将 GGML 模型文件 (如 ggml-medium.bin) 放入 whisper/models/ 目录",
        "btn_start_whisper": "🎧 启动音频全量转录",
        "api_info": "ℹ️ 平台专属特性说明：该功能仅支持 B站 和 YouTube，且对应视频必须内置有字幕。\n系统将自动检测你提供的链接，并触发 B站 或 YouTube 对应的 API 工作协议。",
        "smart_fetch_title": "智能抓取逻辑：",
        "smart_fetch_body": "1. 优先扫描并提取【投稿人上传字幕】(最高准度)\n2. 若无人工字幕，将回退扫描并下载【网站自动 AI 转写字幕】\n3. 若无任何字幕数据接口响应，主动停止并建议使用上面的视觉/语音脱壳。",
        "btn_start_api": "🌐 嗅探并直接拽取字幕",
        "lbl_log": "💡 实时终端日志 (Global Log):",
        "roi_hint": "请框选字幕区域，或点击「下一张」跳过误检的画面",
        "roi_no_sel": "尚未框选",
        "roi_confirm": "✅ 确认选区",
        "roi_skip": "⏭️ 下一张",
        "warn_title": "警告",
        "warn_empty_url": "物理地址 URL不可为空！",
        "err_title": "错误",
        "ft_video": "视频文件",
        "ft_audio": "音频文件",
    },
}

WHISPER_LANG_DISPLAY = {
    "en": ["auto", "zh (Chinese)", "en (English)", "ja (Japanese)", "ko (Korean)", "fr", "de", "es", "ru"],
    "zh": ["auto", "zh (简体中文)", "en (英语)", "ja (日语)", "ko (韩语)", "fr", "de", "es", "ru"],
}

WHISPER_TRANSLATE_CODES = ["none", "zh", "en"]
WHISPER_TRANSLATE_DISPLAY = {
    "en": ["No Translation", "Chinese", "English"],
    "zh": ["不翻译", "中文", "英文"],
}

# Reverse map any display value → internal code
_TRANSLATE_REV = {}
for _lang, _vals in WHISPER_TRANSLATE_DISPLAY.items():
    for _i, _v in enumerate(_vals):
        _TRANSLATE_REV[_v] = WHISPER_TRANSLATE_CODES[_i]

# ============================================================
# 1. GPU Detection (DXGI)
# ============================================================

class GUID(ctypes.Structure):
    _fields_ = [("Data1", ctypes.c_ulong), ("Data2", ctypes.c_ushort),
                ("Data3", ctypes.c_ushort), ("Data4", ctypes.c_ubyte * 8)]

class DXGI_ADAPTER_DESC(ctypes.Structure):
    _fields_ = [("Description", ctypes.c_wchar * 128), ("VendorId", ctypes.c_uint),
                ("DeviceId", ctypes.c_uint), ("SubSysId", ctypes.c_uint),
                ("Revision", ctypes.c_uint), ("DedicatedVideoMemory", ctypes.c_size_t),
                ("DedicatedSystemMemory", ctypes.c_size_t), ("SharedSystemMemory", ctypes.c_size_t),
                ("AdapterLuid_LowPart", ctypes.c_ulong), ("AdapterLuid_HighPart", ctypes.c_long)]

def enumerate_dxgi_adapters():
    adapters = []
    try:
        dxgi = ctypes.windll.dxgi
        iid = GUID(0x770aae78, 0xf26f, 0x4dba,
                    (ctypes.c_ubyte * 8)(0xa8, 0x29, 0x25, 0x3c, 0x83, 0xd1, 0xb3, 0x87))
        factory = ctypes.c_void_p()
        hr = dxgi.CreateDXGIFactory1(ctypes.byref(iid), ctypes.byref(factory))
        if hr == 0 and factory.value:
            vt = ctypes.cast(ctypes.cast(factory, ctypes.POINTER(ctypes.c_void_p))[0],
                             ctypes.POINTER(ctypes.c_void_p))
            EnumAdapters = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_uint,
                                               ctypes.POINTER(ctypes.c_void_p))(vt[7])
            idx = 0
            while True:
                adapter = ctypes.c_void_p()
                if EnumAdapters(factory, idx, ctypes.byref(adapter)) != 0: break
                avt = ctypes.cast(ctypes.cast(adapter, ctypes.POINTER(ctypes.c_void_p))[0],
                                  ctypes.POINTER(ctypes.c_void_p))
                GetDesc = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                              ctypes.POINTER(DXGI_ADAPTER_DESC))(avt[8])
                desc = DXGI_ADAPTER_DESC()
                if GetDesc(adapter, ctypes.byref(desc)) == 0:
                    adapters.append((idx, desc.Description.strip('\x00'),
                                     desc.DedicatedVideoMemory // (1024 * 1024)))
                ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(avt[2])(adapter)
                idx += 1
            ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vt[2])(factory)
    except: pass
    if not adapters:
        try:
            out = subprocess.check_output(
                ["powershell", "-Command", "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"],
                text=True, creationflags=0x08000000)
            for i, line in enumerate(out.strip().split('\n')):
                if line.strip(): adapters.append((i, line.strip(), 0))
        except: pass
    return adapters

def auto_select_gpu(adapters):
    # Detect based on modern GPU keywords
    keywords = ["RTX ", "RX 7", "RX 6", "RX 5", "GTX ", "GEFORCE", "RADEON RX", "ARC A", "INTEL(R) IRIS", "RX 9"]
    for idx, name, vram in adapters:
        uname = name.upper()
        if any(kw in uname for kw in keywords):
            return idx, name
    if adapters:
        return adapters[0][0], adapters[0][1]
    return 0, "Default (DirectML 0)"


# ============================================================
# 2. ROI Selector Dialog
# ============================================================

class ROISelector(tk.Toplevel):
    def __init__(self, parent, frame_bgr, app=None):
        super().__init__(parent)
        self.title("Manual ROI")
        self.configure(bg="#1e1e2e")
        self.transient(parent)
        self.final_roi = None
        self.skipped = False
        self._tr = app.tr if app else (lambda k: k)

        orig_h, orig_w = frame_bgr.shape[:2]
        self.orig_h, self.orig_w = orig_h, orig_w
        self.display_scale = min(900 / orig_w, 550 / orig_h, 1.0)
        disp_w, disp_h = int(orig_w * self.display_scale), int(orig_h * self.display_scale)

        resized = cv2.resize(frame_bgr, (disp_w, disp_h), interpolation=cv2.INTER_AREA)
        self._photo = ImageTk.PhotoImage(Image.fromarray(cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)))

        tk.Label(self, text=self._tr("roi_hint"),
                 bg="#1e1e2e", fg="#f9e2af", font=("Segoe UI", 11)).pack(pady=(15, 8))

        self.canvas = tk.Canvas(self, width=disp_w, height=disp_h, bg="black", highlightthickness=1)
        self.canvas.pack(padx=20)
        self.canvas.create_image(0, 0, image=self._photo, anchor="nw")

        self.canvas.bind("<ButtonPress-1>", self._mouse_down)
        self.canvas.bind("<B1-Motion>", self._mouse_move)

        self._coord_lbl = tk.Label(self, text=self._tr("roi_no_sel"), bg="#1e1e2e", fg="#a6adc8", font=("Consolas", 9))
        self._coord_lbl.pack(pady=5)

        btn_f = tk.Frame(self, bg="#1e1e2e")
        btn_f.pack(pady=(8, 18))
        tk.Button(btn_f, text=self._tr("roi_confirm"), command=self._on_confirm, bg="#a6e3a1", fg="#1e1e2e", font=("Segoe UI", 12, "bold"), padx=20).pack(side="left", padx=10)
        tk.Button(btn_f, text=self._tr("roi_skip"), command=self._on_skip, bg="#f9e2af", fg="#1e1e2e", font=("Segoe UI", 12, "bold"), padx=20).pack(side="left", padx=10)

        self.update_idletasks()
        win_w = self.winfo_reqwidth()
        win_h = self.winfo_reqheight()
        scr_w = self.winfo_screenwidth()
        scr_h = self.winfo_screenheight()
        self.geometry(f"+{(scr_w - win_w) // 2}+{(scr_h - win_h) // 2}")
        self.protocol("WM_DELETE_WINDOW", self._on_skip)
        self.grab_set()
        self.focus_force()

    def _mouse_down(self, e):
        self._sx, self._sy = e.x, e.y
        if hasattr(self, '_rect_id') and self._rect_id: self.canvas.delete(self._rect_id)
        self._rect_id = self.canvas.create_rectangle(e.x, e.y, e.x, e.y, outline="#f38ba8", width=3, dash=(6, 4))
    def _mouse_move(self, e):
        if hasattr(self, '_rect_id') and self._rect_id:
            self.canvas.coords(self._rect_id, self._sx, self._sy, e.x, e.y)
    def _on_confirm(self):
        if hasattr(self, '_rect_id') and self._rect_id:
            c = self.canvas.coords(self._rect_id)
            self.final_roi = [min(c[1], c[3])/(self.orig_h*self.display_scale), max(c[1], c[3])/(self.orig_h*self.display_scale),
                              min(c[0], c[2])/(self.orig_w*self.display_scale), max(c[0], c[2])/(self.orig_w*self.display_scale)]
        self.skipped = False; self.grab_release(); self.destroy()
    def _on_skip(self):
        self.final_roi = None; self.skipped = True; self.grab_release(); self.destroy()


# ============================================================
# 3. OCR Producers & Consumers
# ============================================================

def frame_producer(video_path, shared_roi, frame_q, stop_event, fps, total_frames, num_p, p_id, log_func):
    try:
        cap = cv2.VideoCapture(video_path)
        step = max(1, int(fps))
        start_f = p_id * (total_frames // num_p)
        end_f = (p_id + 1) * (total_frames // num_p) if p_id < num_p - 1 else total_frames
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
        curr = start_f
        while curr < end_f and not stop_event.is_set():
            ret, frame = cap.read()
            if not ret: break
            if (curr - start_f) % step == 0:
                h, w = frame.shape[:2]
                y1r, y2r, x1r, x2r = shared_roi
                sy1, sy2 = max(0, int(y1r * h)), min(h, int(y2r * h))
                sx1, sx2 = max(0, int(x1r * w)), min(w, int(x2r * w))
                if sy2 <= sy1: sy1, sy2 = 0, h
                if sx2 <= sx1: sx1, sx2 = 0, w
                try: frame_q.put((curr, frame[sy1:sy2, sx1:sx2].copy(), frame.copy(), p_id), timeout=3.0)
                except queue.Full: pass
            curr += 1
        cap.release()
    except Exception as e: log_func(f"Decode thread {p_id} error: {e}")

def ocr_consumer(frame_q, results, lock, stop_event, log_func, gpu_id, app, total_frames=0):
    os.environ['DML_DEVICE_ID'] = str(gpu_id)
    try: ocr = RapidOCR()
    except Exception as e: log_func(f"OCR init failed: {e}"); return

    last_texts = {}
    need_roi = app.manual_var.get()
    
    processed_count = 0
    start_time = time.time()

    while not stop_event.is_set():
        try: item = frame_q.get(timeout=1.5)
        except queue.Empty: continue
        f_idx, crop_img, full_img, p_id = item
        processed_count += 1

        try:
            res, _ = ocr(crop_img)
            if res:
                text = "".join([r[1] for r in res]).strip()
                if need_roi:
                    log_func(f"[帧 {f_idx}] 发现文本，请求框选...")
                    app.roi_skipped = False
                    app.roi_ready.clear()
                    app.root.after(0, lambda img=full_img: app.open_roi_selector(img))
                    while not app.roi_ready.is_set() and not stop_event.is_set(): time.sleep(0.3)
                    if stop_event.is_set(): frame_q.task_done(); break
                    if app.roi_skipped:
                        log_func("⏭️ 跳过，继续扫描...")
                        frame_q.task_done(); continue
                    need_roi = False
                    log_func("✅ 选区已锁定，全速提取中...")
                    frame_q.task_done(); continue

                last_text = last_texts.get(p_id, "")
                if text and difflib.SequenceMatcher(None, text, last_text).quick_ratio() < 0.7:
                    with lock: results.append((f_idx, text))
                    elapsed = int(time.time() - start_time)
                    m, s = divmod(elapsed, 60)
                    if total_frames > 0:
                        pct = min(100.0, (processed_count / total_frames) * 100)
                        bar_len = 20
                        filled = int(bar_len * pct / 100)
                        bar = "█" * filled + "░" * (bar_len - filled)
                        log_func(f"📸 视觉引擎处理进度: {bar} {pct:.1f}% | 运行时间: {m:02d}:{s:02d} | 发现字幕: {text[:20]}", replace=True)
                    else:
                        log_func(f"📸 视觉引擎处理进度: 已处理 {processed_count} 段 | 运行时间: {m:02d}:{s:02d} | 发现字幕: {text[:20]}", replace=True)
                    last_texts[p_id] = text
        except Exception as e: log_func(f"OCR error: {e}")
        frame_q.task_done()


# ============================================================
# 4. Main GUI & Core App Logic
# ============================================================

class BilibiliVideoApp:
    CONFIG_FILE = "bilibili_extractor_config.json"

    def __init__(self, root):
        self.root = root
        self.root.geometry("860x850")
        self.root.configure(bg="#1e1e2e")
        
        # i18n
        self.ui_lang_var = tk.StringVar(value="zh")
        self._tw = []  # list of (widget, property, translation_key)
        
        # State variables
        self.running = False
        self.stop_event = threading.Event()
        self.roi_ready = threading.Event()
        self.roi_skipped = False
        self.shared_roi = [0.75, 1.0, 0.0, 1.0]
        
        self.adapters = enumerate_dxgi_adapters()
        self.sel_idx, self.sel_name = auto_select_gpu(self.adapters)
        
        self._build_ui()
        self._load_config()
        self.root.title(self.tr("window_title"))

    def tr(self, key):
        return TRANSLATIONS.get(self.ui_lang_var.get(), TRANSLATIONS["zh"]).get(key, key)

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TNotebook", background="#1e1e2e", borderwidth=0)
        style.configure("TNotebook.Tab", background="#313244", foreground="#cdd6f4", padding=[15, 5], font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#89b4fa")], foreground=[("selected", "#1e1e2e")])
        style.configure("TLabelframe", background="#1e1e2e", foreground="#a6e3a1")
        style.configure("TLabelframe.Label", background="#1e1e2e", foreground="#a6e3a1", font=("Segoe UI", 10, "bold"))

        # Menubar with Language switcher
        menubar = tk.Menu(self.root)
        lang_menu = tk.Menu(menubar, tearoff=0)
        lang_menu.add_radiobutton(label="English", variable=self.ui_lang_var, value="en", command=lambda: self._switch_language("en"))
        lang_menu.add_radiobutton(label="中文", variable=self.ui_lang_var, value="zh", command=lambda: self._switch_language("zh"))
        menubar.add_cascade(label="Language/语言", menu=lang_menu)
        self.root.config(menu=menubar)

        # Top Title
        self._lbl_title = tk.Label(self.root, text=self.tr("main_title"), bg="#1e1e2e", fg="#cdd6f4", font=("Segoe UI", 18, "bold"))
        self._lbl_title.pack(pady=10)
        self._tw.append((self._lbl_title, "text", "main_title"))
        
        # Notebook Layout
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="x", padx=15, pady=5)
        
        self.tab_general = tk.Frame(self.notebook, bg="#1e1e2e")
        self.tab_ocr = tk.Frame(self.notebook, bg="#1e1e2e")
        self.tab_whisper = tk.Frame(self.notebook, bg="#1e1e2e")
        self.tab_api = tk.Frame(self.notebook, bg="#1e1e2e")
        
        self.notebook.add(self.tab_general, text=self.tr('tab_general'))
        self.notebook.add(self.tab_ocr, text=self.tr('tab_ocr'))
        self.notebook.add(self.tab_whisper, text=self.tr('tab_whisper'))
        self.notebook.add(self.tab_api, text=self.tr('tab_api'))
        
        self._build_general_tab()
        self._build_ocr_tab()
        self._build_whisper_tab()
        self._build_api_tab()
        
        # Global Status / Log Console
        self._lbl_log = tk.Label(self.root, text=self.tr("lbl_log"), bg="#1e1e2e", fg="#a6adc8")
        self._lbl_log.pack(anchor="w", padx=15, pady=(15,0))
        self._tw.append((self._lbl_log, "text", "lbl_log"))
        self.log_box = scrolledtext.ScrolledText(self.root, bg="#11111b", fg="#a6adc8", font=("Consolas", 10), height=12, state="disabled", bd=0)
        self.log_box.pack(fill="both", expand=True, padx=15, pady=(5, 15))

    # --- TAB 1: GENERAL ---
    def _build_general_tab(self):
        f = self.tab_general
        
        # URL
        url_f = tk.Frame(f, bg="#1e1e2e")
        url_f.pack(fill="x", pady=10, padx=10)
        self._lbl_input = tk.Label(url_f, text=self.tr("input_source"), bg="#1e1e2e", fg="#cdd6f4", font=("Segoe UI", 10))
        self._lbl_input.pack(side="left")
        self._tw.append((self._lbl_input, "text", "input_source"))
        self.url_ent = tk.Entry(url_f, bg="#313244", fg="#cdd6f4", bd=5, relief="flat", font=("Consolas", 11), insertbackground="white")
        self.url_ent.pack(side="left", fill="x", expand=True, padx=(10, 5))
        
        self._btn_lv = tk.Button(url_f, text=self.tr("btn_local_video"), command=self._select_local_video, bg="#45475a", fg="white", relief="flat")
        self._btn_lv.pack(side="left", padx=(0, 5))
        self._tw.append((self._btn_lv, "text", "btn_local_video"))
        self._btn_la = tk.Button(url_f, text=self.tr("btn_local_audio"), command=self._select_local_audio, bg="#45475a", fg="white", relief="flat")
        self._btn_la.pack(side="left")
        self._tw.append((self._btn_la, "text", "btn_local_audio"))

        # Output Dir
        dir_f = tk.Frame(f, bg="#1e1e2e")
        dir_f.pack(fill="x", pady=10, padx=10)
        self._lbl_savedir = tk.Label(dir_f, text=self.tr("save_dir_label"), bg="#1e1e2e", fg="#cdd6f4", font=("Segoe UI", 10))
        self._lbl_savedir.pack(side="left")
        self._tw.append((self._lbl_savedir, "text", "save_dir_label"))
        self.save_dir_var = tk.StringVar(value=os.path.join(os.getcwd(), "媒体提取库"))
        tk.Entry(dir_f, textvariable=self.save_dir_var, bg="#313244", fg="#cdd6f4", bd=5, relief="flat", font=("Consolas", 10)).pack(side="left", fill="x", expand=True, padx=10)
        self._btn_browse = tk.Button(dir_f, text=self.tr("btn_browse"), command=lambda: self.save_dir_var.set(filedialog.askdirectory() or self.save_dir_var.get()), bg="#45475a", fg="white", relief="flat")
        self._btn_browse.pack(side="left")
        self._tw.append((self._btn_browse, "text", "btn_browse"))

        # GPU Selection
        self._lf_gpu = ttk.LabelFrame(f, text=self.tr("gpu_frame"), padding=10)
        self._lf_gpu.pack(fill="x", pady=10, padx=10)
        self.gpu_var = tk.IntVar(value=self.sel_idx)
        self._gpu_auto_labels = []
        if not self.adapters:
            for i in range(5):
                tk.Radiobutton(self._lf_gpu, text=f"DirectML Device {i} (Generic Fallback)", variable=self.gpu_var, value=i, bg="#1e1e2e", fg="#fab387", selectcolor="#313244", font=("Consolas", 10)).pack(anchor="w")
        else:
            for i, name, ram in self.adapters:
                f_row = tk.Frame(self._lf_gpu, bg="#1e1e2e")
                f_row.pack(fill="x")
                tk.Radiobutton(f_row, text=f"[{i}] {name} ({ram} MB)", variable=self.gpu_var, value=i, bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244", font=("Consolas", 10)).pack(side="left")
                if i == self.sel_idx:
                    lbl_auto = tk.Label(f_row, text=self.tr("gpu_auto"), bg="#1e1e2e", fg="#89b4fa", font=("Segoe UI", 8))
                    lbl_auto.pack(side="left", padx=10)
                    self._gpu_auto_labels.append(lbl_auto)
                    self._tw.append((lbl_auto, "text", "gpu_auto"))

        # Save Config Button
        self._btn_savecfg = tk.Button(f, text=self.tr("btn_save_config"), command=self._save_config, bg="#f9e2af",
                  fg="#1e1e2e", font=("Segoe UI", 10, "bold"), relief="flat", padx=15)
        self._btn_savecfg.pack(pady=10)
        self._tw.append((self._btn_savecfg, "text", "btn_save_config"))

    # --- TAB 2: VISION OCR ---
    def _build_ocr_tab(self):
        f = self.tab_ocr
        
        cfg_f = tk.Frame(f, bg="#1e1e2e")
        cfg_f.pack(fill="x", pady=10, padx=10)
        
        self.manual_var = tk.BooleanVar(value=True)
        self._chk_roi = tk.Checkbutton(cfg_f, text=self.tr("chk_manual_roi"), variable=self.manual_var, bg="#1e1e2e", fg="#fab387", selectcolor="#1e1e2e")
        self._chk_roi.pack(anchor="w", pady=5)
        self._tw.append((self._chk_roi, "text", "chk_manual_roi"))
        
        opt_f = tk.Frame(cfg_f, bg="#1e1e2e")
        opt_f.pack(fill="x", pady=5)
        self._lbl_cores = tk.Label(opt_f, text=self.tr("lbl_cores"), bg="#1e1e2e", fg="#cdd6f4")
        self._lbl_cores.pack(side="left")
        self._tw.append((self._lbl_cores, "text", "lbl_cores"))
        self.core_var = tk.IntVar(value=4)
        tk.Spinbox(opt_f, from_=1, to=16, textvariable=self.core_var, width=5, bg="#313244", fg="#cdd6f4").pack(side="left", padx=10)

        # Bottom scan percentage slider
        scan_f = tk.Frame(cfg_f, bg="#1e1e2e")
        scan_f.pack(fill="x", pady=5)
        self._lbl_scan = tk.Label(scan_f, text=self.tr("lbl_scan_pct"), bg="#1e1e2e", fg="#cdd6f4")
        self._lbl_scan.pack(side="left")
        self._tw.append((self._lbl_scan, "text", "lbl_scan_pct"))
        self.h_var = tk.DoubleVar(value=0.25)
        tk.Scale(scan_f, from_=0.05, to=0.8, resolution=0.01, variable=self.h_var,
                 orient="horizontal", bg="#1e1e2e", fg="#cdd6f4", highlightthickness=0, troughcolor="#313244",
                 width=12).pack(side="left", fill="x", expand=True)

        btn_f = tk.Frame(f, bg="#1e1e2e")
        btn_f.pack(pady=20)
        self.btn_ocr_start = tk.Button(btn_f, text=self.tr("btn_start_ocr"), command=self._start_ocr, bg="#89b4fa", fg="#1e1e2e", font=("Segoe UI", 12, "bold"), padx=15, relief="flat")
        self.btn_ocr_start.pack(side="left", padx=10)
        self._tw.append((self.btn_ocr_start, "text", "btn_start_ocr"))
        self.btn_ocr_stop = tk.Button(btn_f, text=self.tr("btn_stop"), command=self._stop_all, bg="#f38ba8", fg="#1e1e2e", font=("Segoe UI", 12, "bold"), relief="flat", state="disabled")
        self.btn_ocr_stop.pack(side="left")
        self._tw.append((self.btn_ocr_stop, "text", "btn_stop"))

    # --- TAB 3: WHISPER (Const-me/Whisper DirectCompute Engine) ---
    def _build_whisper_tab(self):
        f = self.tab_whisper
        lang = self.ui_lang_var.get()
        
        self._lf_whisper = ttk.LabelFrame(f, text=self.tr("whisper_frame"), padding=15)
        self._lf_whisper.pack(fill="x", padx=10, pady=15)
        
        self._lbl_winfo = tk.Label(self._lf_whisper, text=self.tr("whisper_info"), bg="#1e1e2e", fg="#f9e2af", justify="left")
        self._lbl_winfo.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 10))
        self._tw.append((self._lbl_winfo, "text", "whisper_info"))
        
        self._lbl_model = tk.Label(self._lf_whisper, text=self.tr("lbl_model_path"), bg="#1e1e2e", fg="#cdd6f4")
        self._lbl_model.grid(row=1, column=0, sticky="w", pady=5)
        self._tw.append((self._lbl_model, "text", "lbl_model_path"))
        m_dir = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "whisper", "models")
        turbo_p = os.path.join(m_dir, "ggml-large-v3-turbo.bin")
        default_model = turbo_p if os.path.exists(turbo_p) else os.path.join(m_dir, "ggml-medium.bin")
        self.whisper_model_var = tk.StringVar(value=default_model)
        tk.Entry(self._lf_whisper, textvariable=self.whisper_model_var, bg="#313244", fg="#cdd6f4", bd=5, relief="flat", font=("Consolas", 10)).grid(row=1, column=1, sticky="ew", padx=10)
        self._btn_wbrowse = tk.Button(self._lf_whisper, text=self.tr("btn_browse"), command=lambda: self.whisper_model_var.set(filedialog.askopenfilename(filetypes=[("GGML Model", "*.bin")]) or self.whisper_model_var.get()), bg="#45475a", fg="white", relief="flat")
        self._btn_wbrowse.grid(row=1, column=2)
        self._tw.append((self._btn_wbrowse, "text", "btn_browse"))
        self._lf_whisper.columnconfigure(1, weight=1)

        opt_f = tk.Frame(self._lf_whisper, bg="#1e1e2e")
        opt_f.grid(row=2, column=0, columnspan=3, sticky="ew", pady=10)
        self._lbl_wlang = tk.Label(opt_f, text=self.tr("lbl_language"), bg="#1e1e2e", fg="#cdd6f4")
        self._lbl_wlang.pack(side="left")
        self._tw.append((self._lbl_wlang, "text", "lbl_language"))
        self.whisper_lang_var = tk.StringVar(value=WHISPER_LANG_DISPLAY[lang][1])
        self._cb_wlang = ttk.Combobox(opt_f, textvariable=self.whisper_lang_var, values=WHISPER_LANG_DISPLAY[lang], state="readonly", width=15)
        self._cb_wlang.pack(side="left", padx=10)
        
        self._lbl_wtrans = tk.Label(opt_f, text=self.tr("lbl_translate"), bg="#1e1e2e", fg="#cdd6f4")
        self._lbl_wtrans.pack(side="left", padx=(5,0))
        self._tw.append((self._lbl_wtrans, "text", "lbl_translate"))
        self.whisper_translate_var = tk.StringVar(value=WHISPER_TRANSLATE_DISPLAY[lang][0])
        self._cb_wtrans = ttk.Combobox(opt_f, textvariable=self.whisper_translate_var, values=WHISPER_TRANSLATE_DISPLAY[lang], state="readonly", width=10)
        self._cb_wtrans.pack(side="left", padx=5)
        
        self._lbl_wgpu = tk.Label(opt_f, text=self.tr("lbl_gpu_adapter"), bg="#1e1e2e", fg="#cdd6f4")
        self._lbl_wgpu.pack(side="left", padx=(15, 5))
        self._tw.append((self._lbl_wgpu, "text", "lbl_gpu_adapter"))
        self.whisper_gpu_var = tk.StringVar(value="")
        tk.Entry(opt_f, textvariable=self.whisper_gpu_var, bg="#313244", fg="#cdd6f4", bd=3, relief="flat", font=("Consolas", 9), width=20).pack(side="left", padx=5)

        self._lbl_hint1 = tk.Label(self._lf_whisper, text=self.tr("whisper_hint1"), bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 8))
        self._lbl_hint1.grid(row=3, column=0, columnspan=3, sticky="w", pady=(5,0))
        self._tw.append((self._lbl_hint1, "text", "whisper_hint1"))
        self._lbl_hint2 = tk.Label(self._lf_whisper, text=self.tr("whisper_hint2"), bg="#1e1e2e", fg="#a6adc8", font=("Segoe UI", 8))
        self._lbl_hint2.grid(row=4, column=0, columnspan=3, sticky="w")
        self._tw.append((self._lbl_hint2, "text", "whisper_hint2"))

        btn_f = tk.Frame(f, bg="#1e1e2e")
        btn_f.pack(pady=20)
        self.btn_wh_start = tk.Button(btn_f, text=self.tr("btn_start_whisper"), command=self._start_whisper, bg="#a6e3a1", fg="#1e1e2e", font=("Segoe UI", 12, "bold"), padx=15, relief="flat")
        self.btn_wh_start.pack(side="left", padx=10)
        self._tw.append((self.btn_wh_start, "text", "btn_start_whisper"))
        self.btn_wh_stop = tk.Button(btn_f, text=self.tr("btn_stop"), command=self._stop_all, bg="#f38ba8", fg="#1e1e2e", font=("Segoe UI", 12, "bold"), relief="flat", state="disabled")
        self.btn_wh_stop.pack(side="left")
        self._tw.append((self.btn_wh_stop, "text", "btn_stop"))

    # --- TAB 4: API SUBS ---
    def _build_api_tab(self):
        f = self.tab_api
        self._lbl_api_info = tk.Label(f, text=self.tr("api_info"), bg="#1e1e2e", fg="#a6adc8", justify="left")
        self._lbl_api_info.pack(pady=15, padx=20)
        self._tw.append((self._lbl_api_info, "text", "api_info"))
        
        warn_f = tk.Frame(f, bg="#313244")
        warn_f.pack(fill="x", padx=15, pady=10)
        self._lbl_fetch_t = tk.Label(warn_f, text=self.tr("smart_fetch_title"), bg="#313244", fg="#cba6f7", font=("Segoe UI", 10, "bold"))
        self._lbl_fetch_t.pack(anchor="w")
        self._tw.append((self._lbl_fetch_t, "text", "smart_fetch_title"))
        self._lbl_fetch_b = tk.Label(warn_f, text=self.tr("smart_fetch_body"), bg="#313244", fg="#cdd6f4", justify="left")
        self._lbl_fetch_b.pack(anchor="w", pady=5)
        self._tw.append((self._lbl_fetch_b, "text", "smart_fetch_body"))
        
        btn_f = tk.Frame(f, bg="#1e1e2e")
        btn_f.pack(pady=40)
        self.btn_api_start = tk.Button(btn_f, text=self.tr("btn_start_api"), command=self._start_api_subs, bg="#cba6f7", fg="#1e1e2e", font=("Segoe UI", 12, "bold"), width=25, pady=8)
        self.btn_api_start.pack(side="left", padx=10)
        self._tw.append((self.btn_api_start, "text", "btn_start_api"))
        self.btn_api_stop = tk.Button(btn_f, text=self.tr("btn_stop"), command=self._stop_all, bg="#f38ba8", fg="#1e1e2e", font=("Segoe UI", 12, "bold"), width=15, pady=8, state="disabled")
        self.btn_api_stop.pack(side="left")
        self._tw.append((self.btn_api_stop, "text", "btn_stop"))

    # --- CONFIG PERSISTENCE ---
    def _get_config_path(self):
        base = os.path.dirname(os.path.abspath(sys.argv[0]))
        return os.path.join(base, self.CONFIG_FILE)

    def _save_config(self):
        # Map translate display value to internal code
        trans_code = _TRANSLATE_REV.get(self.whisper_translate_var.get(), "none")
        lang_code = self.whisper_lang_var.get().split()[0]
        cfg = {
            "gpu_id": self.gpu_var.get(),
            "save_dir": self.save_dir_var.get(),
            "whisper_ggml_model": self.whisper_model_var.get(),
            "whisper_language": lang_code,
            "whisper_translate": trans_code,
            "whisper_gpu": self.whisper_gpu_var.get(),
            "ui_language": self.ui_lang_var.get(),
            "cores": self.core_var.get(),
            "scan_height": self.h_var.get(),
            "manual_roi": self.manual_var.get(),
        }
        try:
            path = self._get_config_path()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False, indent=2)
            self._log(f"💾 Config saved: {path}")
        except Exception as e:
            self._log(f"❌ Save config failed: {e}")

    def _load_config(self):
        try:
            path = self._get_config_path()
            if not os.path.exists(path):
                return
            with open(path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            if "gpu_id" in cfg: self.gpu_var.set(cfg["gpu_id"])
            if "save_dir" in cfg: self.save_dir_var.set(cfg["save_dir"])
            if "whisper_ggml_model" in cfg: self.whisper_model_var.set(cfg["whisper_ggml_model"])
            # Restore whisper language by code
            if "whisper_language" in cfg:
                code = cfg["whisper_language"]
                lang = self.ui_lang_var.get()
                for v in WHISPER_LANG_DISPLAY[lang]:
                    if v.split()[0] == code:
                        self.whisper_lang_var.set(v); break
            # Restore whisper translate by internal code
            if "whisper_translate" in cfg:
                v = cfg["whisper_translate"]
                if v is True: v = "en"
                elif v is False: v = "none"
                # backward compat with old Chinese display values
                v = _TRANSLATE_REV.get(v, v)
                lang = self.ui_lang_var.get()
                try:
                    idx = WHISPER_TRANSLATE_CODES.index(v)
                    self.whisper_translate_var.set(WHISPER_TRANSLATE_DISPLAY[lang][idx])
                except ValueError:
                    pass
            if "whisper_gpu" in cfg: self.whisper_gpu_var.set(cfg["whisper_gpu"])
            if "ui_language" in cfg:
                self._switch_language(cfg["ui_language"])
            if "cores" in cfg: self.core_var.set(cfg["cores"])
            if "scan_height" in cfg: self.h_var.set(cfg["scan_height"])
            if "manual_roi" in cfg: self.manual_var.set(cfg["manual_roi"])
            self._log(f"📂 Config loaded")
        except Exception:
            pass

    def _select_local_video(self):
        pth = filedialog.askopenfilename(filetypes=[(self.tr("ft_video"), "*.mp4 *.mkv *.avi *.mov *.wmv *.flv")])
        if pth:
            self.url_ent.delete(0, 'end')
            self.url_ent.insert(0, pth)

    def _select_local_audio(self):
        pth = filedialog.askopenfilename(filetypes=[(self.tr("ft_audio"), "*.mp3 *.wav *.flac *.m4a *.aac *.ogg")])
        if pth:
            self.url_ent.delete(0, 'end')
            self.url_ent.insert(0, pth)

    # --- LOGGING ---
    def _log(self, msg, replace=False):
        def _update():
            self.log_box.config(state="normal")
            if replace and getattr(self, '_last_was_replace', False):
                self.log_box.delete("end-2l", "end-1l")
                self.log_box.insert("end-1l", str(msg) + "\n")
            else:
                self.log_box.insert("end", str(msg) + "\n")
            self._last_was_replace = replace
            self.log_box.see("end")
            self.log_box.config(state="disabled")
        self.root.after(0, _update)

    # --- GLOBAL METHODS ---
    def _stop_all(self):
        self.stop_event.set()
        self.roi_ready.set()
        # 终止原生 Whisper 进程 (如果正在运行)
        if hasattr(self, '_whisper_process') and self._whisper_process is not None:
            try:
                self._whisper_process.terminate()
            except: pass
        self._log("\n⚠️ [系统调度] 已收到强制停机指令，正在安全关闭核心链路...")

    def _lock_ui(self, lock=True):
        if lock:
            self.running = True
            self.stop_event.clear()
            self.roi_ready.clear()
            self.roi_skipped = False
            self.btn_ocr_start.config(state="disabled")
            self.btn_wh_start.config(state="disabled")
            if hasattr(self, 'btn_api_start'): self.btn_api_start.config(state="disabled")
            self.btn_ocr_stop.config(state="normal")
            self.btn_wh_stop.config(state="normal")
            if hasattr(self, 'btn_api_stop'): self.btn_api_stop.config(state="normal")
        else:
            self.running = False
            self.btn_ocr_start.config(state="normal")
            self.btn_wh_start.config(state="normal")
            if hasattr(self, 'btn_api_start'): self.btn_api_start.config(state="normal")
            self.btn_ocr_stop.config(state="disabled")
            self.btn_wh_stop.config(state="disabled")
            if hasattr(self, 'btn_api_stop'): self.btn_api_stop.config(state="disabled")

    # --- OCR EXECUTION ---
    def open_roi_selector(self, frame_bgr):
        try:
            dialog = ROISelector(self.root, frame_bgr, app=self)
            self.root.wait_window(dialog)
            self.roi_skipped = dialog.skipped
            if not dialog.skipped and dialog.final_roi:
                self.shared_roi[:] = dialog.final_roi
                self._log(f"📐 锁角比例: Y({self.shared_roi[0]:.2f}~{self.shared_roi[1]:.2f}) X({self.shared_roi[2]:.2f}~{self.shared_roi[3]:.2f})")
        except: self.roi_skipped = True
        finally: self.roi_ready.set()

    def _start_ocr(self):
        url = self.url_ent.get().strip()
        if not url: return messagebox.showwarning(self.tr("warn_title"), self.tr("warn_empty_url"))
        if self.running: return
        self._lock_ui(True)
        self.shared_roi[:] = [1.0 - self.h_var.get(), 1.0, 0.0, 1.0]
        threading.Thread(target=self._ocr_worker, args=(url, self.save_dir_var.get()), daemon=True).start()

    def _ocr_worker(self, url, save_dir):
        tmp = "target_video.mp4"
        is_local = os.path.isfile(url)
        audio_exts = {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg"}
        try:
            if is_local:
                if os.path.splitext(url)[1].lower() in audio_exts:
                    self._log("⏭️ 输入源为音频文件，跳过视觉 OCR 处理。")
                    self.root.after(0, lambda: self._lock_ui(False))
                    return
                self._log("===================\\n[OCR] 发起本地视频处理...\\n===================")
                video_title = os.path.splitext(os.path.basename(url))[0]
                self._run_ocr_on_file(url, save_dir, video_title, is_local=True)
            else:
                self._log("===================\\n[OCR] 发起视频获取握手协议...\\n===================")
                video_title = "未知媒体档案"
                with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                    info = ydl.extract_info(url, download=False)
                
                entries = info.get('entries', [info]) if 'entries' in info else [info]
                series_name = re.sub(r'[\\/*?:"<>|]', '_', info.get('title', video_title))
                
                if len(entries) > 1:
                    save_dir = os.path.join(save_dir, series_name)
                    os.makedirs(save_dir, exist_ok=True)
                    self._log(f"📦 检测到合集/多P视频，共 {len(entries)} 集。已创建文件夹: {series_name}")
                
                for idx, entry in enumerate(entries):
                    if self.stop_event.is_set(): break
                    if not entry: continue
                    ep_title = entry.get('title', f"Episode_{idx+1}")
                    ep_title = re.sub(r'[\\/*?:"<>|]', '_', ep_title)
                    
                    if len(entries) > 1:
                        self._log(f"\\n===================\\n[OCR] 正在处理分集 [{idx+1}/{len(entries)}]: {ep_title}...\\n===================")
                    
                    ep_url = entry.get('webpage_url', entry.get('url', url))
                    if os.path.exists(tmp): os.remove(tmp)
                    
                    with yt_dlp.YoutubeDL({'format': 'bestvideo[height<=360][ext=mp4]/bestvideo', 'outtmpl': tmp, 'quiet': True}) as ydl_dl:
                        ydl_dl.download([ep_url])
                        
                    self._run_ocr_on_file(tmp, save_dir, ep_title, is_local=False)
                    
        except Exception as e: self._log(f"❌ 链路崩塌: {e}")
        finally:
            if os.path.exists(tmp):
                try: os.remove(tmp)
                except: pass
            self.root.after(0, lambda: self._lock_ui(False))

    def _run_ocr_on_file(self, video_path, save_dir, video_title, is_local=False):
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 24
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        
        self._log(f"✅ 流媒体脱壳完成: [{video_title}]\n> 物理帧总计: {total} | 频率: {fps:.0f}Hz")
        
        q = queue.Queue(maxsize=40)
        results = []
        lk = threading.Lock()
        cores = self.core_var.get()

        prods = [threading.Thread(target=frame_producer, args=(video_path, self.shared_roi, q, self.stop_event, fps, total, cores, i, self._log), daemon=True) for i in range(cores)]
        for t in prods: t.start()

        expected_items = max(1, total // max(1, int(fps)))
        cons = threading.Thread(target=ocr_consumer, args=(q, results, lk, self.stop_event, self._log, self.gpu_var.get(), self, expected_items), daemon=True)
        cons.start()

        for t in prods: t.join()
        while not q.empty() and not self.stop_event.is_set(): time.sleep(0.3)
        self.stop_event.set()
        cons.join()
        while not q.empty():
            try: q.get_nowait(); q.task_done()
            except queue.Empty: break

        results.sort()
        final_lines = []
        last_line = ""
        for _, txt in results:
            if txt != last_line and difflib.SequenceMatcher(None, txt, last_line).quick_ratio() < 0.85:
                final_lines.append(txt); last_line = txt

        os.makedirs(save_dir, exist_ok=True)
        out_file = os.path.join(save_dir, f"{video_title}_OCR字幕.txt")
        with open(out_file, 'w', encoding='utf-8') as f:
            for txt in final_lines: f.write(txt + "\n")
        self._log(f"🎉 [OCR] 物理打击完毕！最终沉淀 {len(final_lines)} 条数据。\n>> 源文件: {out_file}")
    # --- WHISPER EXECUTION (Const-me/Whisper DirectCompute Engine) ---
    def _start_whisper(self):
        url = self.url_ent.get().strip()
        if not url: return messagebox.showwarning("警告", "物理地址 URL不可为空！")
        if self.running: return
        
        # 自动定位 _internal/main.exe
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        exe_path = os.path.join(base_dir, "_internal", "main.exe")
        
        model_path = self.whisper_model_var.get().strip()
        
        if not os.path.isfile(exe_path):
            return messagebox.showerror("错误", f"main.exe 未找到:\n{exe_path}\n\n请确认已将依赖解压到了正确目录。")
        if not os.path.isfile(model_path):
            return messagebox.showerror("错误", f"GGML 模型文件未找到:\n{model_path}")
        
        self._lock_ui(True)
        lang = self.whisper_lang_var.get().strip()
        translate = _TRANSLATE_REV.get(self.whisper_translate_var.get(), "none")
        gpu_adapter = self.whisper_gpu_var.get().strip()
        threading.Thread(target=self._whisper_worker, args=(url, self.save_dir_var.get(), exe_path, model_path, lang, translate, gpu_adapter), daemon=True).start()

    def _whisper_worker(self, url, save_dir, exe_path, model_path, language, translate, gpu_adapter):
        tmp_audio = "target_audio.wav"
        self._whisper_process = None
        is_local = os.path.isfile(url)
        try:
            self._log("===================\\n[WHISPER] 抽取音频流 (DirectCompute 原生引擎)...\\n===================")
            try:
                import imageio_ffmpeg
                ffmpeg_dir = os.path.dirname(imageio_ffmpeg.get_ffmpeg_exe())
                if ffmpeg_dir not in os.environ["PATH"]:
                    os.environ["PATH"] += os.pathsep + ffmpeg_dir
            except ImportError:
                self._log("⚠️ 动态 FFmpeg 未检出，部分特殊音频格式切割可能失败。")

            if is_local:
                video_title = os.path.splitext(os.path.basename(url))[0]
                self._log(f"✅ 源识别为本地文件: [{video_title}]")
                if os.path.splitext(url)[1].lower() == ".wav":
                    import shutil
                    shutil.copy2(url, tmp_audio)
                else:
                    self._log("⏳ 正在转换/提取本地源音频为 WAV...")
                    import subprocess as local_sp
                    local_sp.run(["ffmpeg", "-i", url, "-vn", "-y", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", tmp_audio], stdout=local_sp.DEVNULL, stderr=local_sp.DEVNULL)
                self._run_whisper_on_file(tmp_audio, exe_path, model_path, language, translate, gpu_adapter, save_dir, video_title, 1, 1, 0)
            else:
                video_title = "未知媒体档案"
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': 'target_audio_raw.%(ext)s',
                    'quiet': True,
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'wav',
                        'preferredquality': '0',
                    }],
                }
                with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                    info = ydl.extract_info(url, download=False)
                    
                entries = info.get('entries', [info]) if 'entries' in info else [info]
                series_name = re.sub(r'[\\/*?:"<>|]', '_', info.get('title', video_title))
                
                if len(entries) > 1:
                    save_dir = os.path.join(save_dir, series_name)
                    os.makedirs(save_dir, exist_ok=True)
                    self._log(f"📦 检测到合集/多P视频，共 {len(entries)} 集。已创建文件夹: {series_name}")
                
                for idx, entry in enumerate(entries):
                    if self.stop_event.is_set(): break
                    if not entry: continue
                    ep_title = entry.get('title', f"Episode_{idx+1}")
                    ep_title = re.sub(r'[\\/*?:"<>|]', '_', ep_title)
                    
                    if len(entries) > 1:
                        self._log(f"\\n===================\\n[WHISPER] 正在处理分集 [{idx+1}/{len(entries)}]: {ep_title}...\\n===================")
                        
                    ep_url = entry.get('webpage_url', entry.get('url', url))
                    
                    # Generate a unique temp file prefix for this episode to avoid WinError 32
                    ep_base = f"target_audio_raw_{idx}"
                    ep_wav = f"{ep_base}.wav"
                    
                    # Ensure cleanup of any old straggler
                    if os.path.exists(ep_wav):
                        try: os.remove(ep_wav)
                        except: pass
                    
                    # Update ydl_opts specifically for this episode
                    ep_opts = ydl_opts.copy()
                    ep_opts['outtmpl'] = f"{ep_base}.%(ext)s"
                            
                    with yt_dlp.YoutubeDL(ep_opts) as ydl_dl:
                        ydl_dl.download([ep_url])
                        
                    if os.path.exists(ep_wav):
                        if os.path.exists(tmp_audio):
                            try: os.remove(tmp_audio)
                            except: pass
                        os.rename(ep_wav, tmp_audio)
                        
                    if not os.path.isfile(tmp_audio):
                        self._log("❌ 音频文件生成失败！跳过当前分集。")
                        continue
                        
                    ep_dur = entry.get('duration', 0)
                    self._run_whisper_on_file(tmp_audio, exe_path, model_path, language, translate, gpu_adapter, save_dir, ep_title, len(entries), idx + 1, ep_dur)

        except Exception as e:
            self._log(f"❌ 听写异常中断: {e}")
        finally:
            self._whisper_process = None
            for f_clean in [tmp_audio, "target_audio_raw.wav", "target_video.mp4"]:
                if os.path.exists(f_clean):
                    try: os.remove(f_clean)
                    except: pass
            self.root.after(0, lambda: self._lock_ui(False))

    def _run_whisper_on_file(self, tmp_audio, exe_path, model_path, language, translate, gpu_adapter, save_dir, video_title, total_eps=1, curr_ep=1, duration=0):
        lang_code = language.split()[0]
        self._log(f"✅ 音频脱壳完成: [{video_title}]")
        self._log(f"⏳ 正在调用 Const-me/Whisper DirectCompute 原生引擎...")
        self._log(f"   模型: {os.path.basename(model_path)}")
        self._log(f"   语言: {lang_code} | 翻译: {translate}")

        cmd = [
            exe_path,
            "-m", model_path,
            "-otxt",
            "-nc",
            "-f", os.path.abspath(tmp_audio),
        ]
        
        if translate == "en":
            if lang_code != "auto":
                cmd.extend(["-l", lang_code])
            cmd.append("-tr")
        elif translate == "zh":
            cmd.extend(["-l", "zh", "--prompt", "请将以下内容翻译成简体中文。"])
        else:
            if lang_code != "auto":
                cmd.extend(["-l", lang_code])
            if lang_code == "zh":
                cmd.extend(["--prompt", "请使用简体中文。"])
                
        if gpu_adapter:
            cmd.extend(["-gpu", gpu_adapter])
        
        self._log(f"🚀 执行: {' '.join(cmd)}")
        
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 0
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            errors='replace',
            startupinfo=startupinfo,
            cwd=os.path.dirname(exe_path),
        )
        self._whisper_process = process
        
        def read_stderr():
            for line in process.stderr:
                pass # 静默忽略引擎的底层性能采样日志
        
        stderr_thread = threading.Thread(target=read_stderr, daemon=True)
        stderr_thread.start()
        
        import re
        for line in process.stdout:
            if self.stop_event.is_set():
                process.terminate()
                self._log("⏹️ [系统调度] Whisper 进程已被强制终止！")
                return
            line = line.rstrip()
            if line:
                m = re.match(r'\[([^\]]+)\s*-->\s*([^\]]+)\]', line)
                if m:
                    end_time_str = m.group(2).strip()
                    parts = end_time_str.split(':')
                    secs = 0
                    try:
                        if len(parts) == 3:
                            secs = float(parts[0])*3600 + float(parts[1])*60 + float(parts[2])
                        elif len(parts) == 2:
                            secs = float(parts[0])*60 + float(parts[1])
                    except: pass
                    
                    pct_str = "[进度读取中]"
                    if duration and duration > 0 and secs > 0:
                        pct = min(100.0, (secs / duration) * 100)
                        
                        # 构建简单的文本进度条: 比如 ▆▆▆▆▆▆▆▆ 20%
                        bar_len = 20
                        filled = int(bar_len * pct / 100)
                        bar = "█" * filled + "░" * (bar_len - filled)
                        pct_str = f"{bar} {pct:.1f}%"
                        
                    msg = f"🎥 {video_title}: {pct_str} | 运行时间: {end_time_str}"
                    self._log(msg, replace=True)
        
        process.wait()
        stderr_thread.join(timeout=3)
        self._whisper_process = None
        
        if self.stop_event.is_set(): return
        
        exit_code = process.returncode
        if exit_code != 0:
            self._log(f"⚠️ main.exe 退出码: {exit_code}")
        
        os.makedirs(save_dir, exist_ok=True)
        audio_base = os.path.splitext(os.path.abspath(tmp_audio))[0]
        txt_src = audio_base + ".txt"
        
        files_saved = []
        
        if os.path.isfile(txt_src):
            txt_dst = os.path.join(save_dir, f"{video_title}_Whisper讲稿.txt")
            with open(txt_src, 'r', encoding='utf-8', errors='replace') as sf:
                content = sf.read()
            clean_content = "\n".join([ln.strip() for ln in content.splitlines() if ln.strip()])
            with open(txt_dst, 'w', encoding='utf-8') as df:
                df.write(clean_content)
            files_saved.append(txt_dst)
            try: os.remove(txt_src)
            except: pass
        
        if files_saved:
            self._log(f"🎉 [WHISPER DirectCompute] 转录大功告成！")
            for fp in files_saved:
                self._log(f"  >> {fp}")
        else:
            self._log("⚠️ 转录完成但未找到输出文件，请检查日志中的错误信息。")

    # --- API SUBTITLES EXECUTION ---
    def _start_api_subs(self):
        url = self.url_ent.get().strip()
        if not url: return messagebox.showwarning(self.tr("warn_title"), self.tr("warn_empty_url"))
        if self.running: return
        self._lock_ui(True)
        threading.Thread(target=self._api_subs_worker, args=(url, self.save_dir_var.get()), daemon=True).start()

    def _api_subs_worker(self, url, save_dir):
        try:
            self._log("===================\n[API] 发起字幕流探测握手...\n===================")
            if "youtube.com" in url or "youtu.be" in url:
                self._log("🌐 识别为 YouTube 链接，触发 YouTube API 处理逻辑...")
            elif "bilibili.com" in url or "b23.tv" in url:
                self._log("🌐 识别为 B站链接，触发 Bilibili API 处理逻辑...")
            else:
                self._log("❌ 平台校验失败：该功能仅支持 b站 和 youtube。")
                return

            ydl_opts = {'quiet': True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)

            entries = info.get('entries', [info]) if 'entries' in info else [info]
            series_name = re.sub(r'[\\/*?:"<>|]', '_', info.get('title', "未知媒体档案"))

            if len(entries) > 1:
                save_dir = os.path.join(save_dir, series_name)
                os.makedirs(save_dir, exist_ok=True)
                self._log(f"📦 检测到合集/多P视频，共 {len(entries)} 集。已创建文件夹: {series_name}")
            else:
                os.makedirs(save_dir, exist_ok=True)

            for idx, entry in enumerate(entries):
                if self.stop_event.is_set(): break
                if not entry: continue
                ep_title = entry.get('title', f"Episode_{idx+1}")
                ep_title = re.sub(r'[\\/*?:"<>|]', '_', ep_title)

                if len(entries) > 1:
                    self._log(f"\n--- 正在检查分集 [{idx+1}/{len(entries)}]: {ep_title} ---")
                
                manual_subs = entry.get('subtitles')
                auto_subs = entry.get('automatic_captions')
                
                sub_type = None
                if manual_subs and len(manual_subs) > 0:
                    sub_type = "manual"
                    self._log("  >> 探测到【投稿人上传字幕】，准备全量拽取...")
                elif auto_subs and len(auto_subs) > 0:
                    sub_type = "auto"
                    self._log("  >> 未检测到人工字幕，发现【网站自动 AI 转写字幕】。")
                    self._log("  ⚠️ 注意：此为网站自动 AI 转写字幕，准确率较低请核对。")
                else:
                    self._log("  ❌ 拦截通知：该视频没有挂载字幕数据，请使用 OCR 或者 Whisper 转写。")
                    continue

                ep_url = entry.get('webpage_url', entry.get('url', url))
                
                dl_opts = {
                    'skip_download': True,
                    'writesubtitles': sub_type == "manual",
                    'writeautomaticsub': sub_type == "auto",
                    'subtitlesformat': 'srt/vtt/best',
                    'outtmpl': os.path.join(save_dir, f"{ep_title}.%(ext)s"),
                    'quiet': True,
                    # 优先获取中英文，没有则获取全部
                    'subtitleslangs': ['zh-CN', 'zh-Hans', 'zh-TW', 'zh-Hant', 'zh', 'en', 'all']
                }
                
                with yt_dlp.YoutubeDL(dl_opts) as ydl_dl:
                    ydl_dl.download([ep_url])
                    
                self._log(f"  ✅ API 通道提取完毕。文件已存档至目录。")

            if not self.stop_event.is_set():
                self._log("\n🎉 [API] 所有外挂字幕扫描与脱壳作业圆满收官！")

        except Exception as e:
            self._log(f"❌ 链路崩塌: {e}")
        finally:
            self.root.after(0, lambda: self._lock_ui(False))

    # --- LANGUAGE SWITCHING ---
    def _switch_language(self, lang_code):
        self.ui_lang_var.set(lang_code)
        self.root.title(self.tr("window_title"))
        # Update all tracked widgets
        for w, prop, key in self._tw:
            try: w.config(**{prop: self.tr(key)})
            except: pass
        # Update notebook tab titles
        tab_keys = ["tab_general", "tab_ocr", "tab_whisper", "tab_api"]
        tabs = [self.tab_general, self.tab_ocr, self.tab_whisper, self.tab_api]
        for tab, key in zip(tabs, tab_keys):
            self.notebook.tab(tab, text=self.tr(key))
        # Update LabelFrame titles
        if hasattr(self, '_lf_gpu'): self._lf_gpu.config(text=self.tr("gpu_frame"))
        if hasattr(self, '_lf_whisper'): self._lf_whisper.config(text=self.tr("whisper_frame"))
        # Update whisper combobox values (preserve selection by code)
        if hasattr(self, '_cb_wlang'):
            cur_code = self.whisper_lang_var.get().split()[0]
            new_vals = WHISPER_LANG_DISPLAY[lang_code]
            self._cb_wlang['values'] = new_vals
            for v in new_vals:
                if v.split()[0] == cur_code:
                    self.whisper_lang_var.set(v); break
        if hasattr(self, '_cb_wtrans'):
            cur_code = _TRANSLATE_REV.get(self.whisper_translate_var.get(), "none")
            new_vals = WHISPER_TRANSLATE_DISPLAY[lang_code]
            self._cb_wtrans['values'] = new_vals
            try:
                idx = WHISPER_TRANSLATE_CODES.index(cur_code)
                self.whisper_translate_var.set(new_vals[idx])
            except: pass

if __name__ == "__main__":
    root = tk.Tk()
    app = BilibiliVideoApp(root)
    root.mainloop()

