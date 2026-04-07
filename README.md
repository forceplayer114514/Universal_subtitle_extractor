# 🚀 Universal Subtitle Extractor (视觉 OCR / 语音 Whisper / API 嗅探)

这是一个功能强大的多媒体数据提取工具，专为 Bilibili 视频、YouTube 视频及本地媒体设计。它整合了 OCR 视觉识别、Whisper 语音转放以及平台 API 抓取三大核心模块，旨在为用户提供全面、高效的字幕提取解决方案。

## ✨ 核心特性

- **🌍 全球化 UI (i18n)**: 支持 **简体中文 / English** 实时切换，适配不同语言习惯。
- **👁️ 视觉 OCR 模块**: 基于 RapidOCR (ONNXRuntime) 和 DirectML，支持多核并发处理，能够从视频画面中物理提取硬字幕。支持手动框选 ROI 区域以提高精准度。
- **🎧 Whisper 语音转录**: 内置 Const-me/Whisper DirectCompute 引擎，利用 GPU 硬加速（无需 CUDA），实现极速音频转文字。
- **🌐 平台 API 抓取**: 智能探测 Bilibili 和 YouTube 的弹幕/外挂字幕接口，支持自动下载投稿人上传的字幕或 AI 自动生成的字幕。
- **⚡ GPU 硬加速**: 深度优化 Windows DirectML 支持，无论是 OCR 还是语音转录，都能充分释放你的显卡性能。
- **📦 一键式 GUI**: 简洁直观的 Tkinter 界面，支持配置持久化，操作门槛极低。

## 🛠️ 安装与运行

### 1. 依赖环境
- Windows 10/11 (推荐，因为使用了 DirectML 加速)
- Python 3.8+

### 2. 安装依赖
```bash
pip install opencv-python Pillow yt-dlp rapidocr_onnxruntime imageio-ffmpeg
```

### 3. Whisper 补丁 (可选)
若要使用 Whisper 语音转录功能，请确保项目中包含 `_internal/main.exe` (来自 Const-me/Whisper) 并在 `whisper/models/` 目录下放置 GGML 模型文件。

### 4. 启动应用
```bash
python bilibili_ocr.py
```

## 📖 使用指南
1. **输入来源**: 支持粘贴 Bilibili/YouTube 链接，或直接拖入本地视频/音频文件。
2. **选择模块**: 
   - 想要提取画面硬字幕？使用 **视觉 OCR 模块**。
   - 想要转录视频/音频对白？使用 **Whisper 语音转录**。
   - 想要直接下载现成的外挂字幕？使用 **平台 API 抓取**。
3. **查看日志**: 底部终端会实时滚动显示处理进度和发现的文本。

## ⚠️ 注意事项
- 首次使用 OCR 时，建议开启“启用鼠标截取”以精准框选字幕区域，防止背景干扰。
- 请确保网络环境良好以支持 `yt-dlp` 下载视频流。

## 📄 开源协议
本项目采用 [MIT License](LICENSE) 协议开源。
