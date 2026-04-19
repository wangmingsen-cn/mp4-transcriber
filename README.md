# MP4Transcriber — 智能语音转录神器

> **批量视频转文字，让知识触手可及**

<p align="center">
  <img src="https://img.shields.io/badge/Windows-10%2F11-blue?logo=windows" alt="Windows">
  <img src="https://img.shields.io/badge/Python-3.9%2B-green?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License">
  <img src="https://img.shields.io/badge/Whisper-OpenAI-orange" alt="Whisper">
</p>

---

## 🎯 产品故事：为什么做这个项目？

想象一下这样的场景：

你花了大价钱买了投资大师的线上课程，几十个高清视频，每节两小时。你满怀期待地点开第一个视频，讲师口若悬河，干货满满。你奋笔疾书，生怕漏掉任何一个关键点。三小时后，你看着密密麻麻的笔记，却发现自己只记住了不到30%的内容。

更痛苦的是，当你想复习某个知识点时，你必须重新打开视频，拖动进度条，反复听那段讲解。**你的时间，就这样被一点点吞噬。**

这不仅仅是你的困境。在知识付费时代，我们囤积了大量的视频课程，却苦于无法高效吸收。投资大师的视频、行业专家的讲座、学术会议的录像、企业内部培训……这些珍贵的知识资产，被锁死在视频格式中，无法被搜索、无法被整理、更无法被智能系统利用。

**MP4Transcriber 正是为了解决这个痛点而生。**

它的诞生源于一个宏大的愿景：将海量投资大师的 MP4 视频课程，通过智能转录技术，提炼成结构化的知识（SKILL），最终构建一个多智能体投资决策系统。每一个转录的文档，都是通往智能决策的一块基石。

---

## ✨ 核心价值：四大革新

### 🚀 效率革命：批量处理，解放双手
传统转录方式，要么是一句一句听写，要么是逐一手动上传云端。MP4Transcriber 支持**整个文件夹的批量导入**，一次选择，全部处理。原本需要数小时的手动工作，现在只需点击一次按钮。

### 🔒 隐私守护：本地运行，数据不出境
你的商业机密、学习笔记、内部培训视频——这些敏感内容**无需上传到任何第三方服务器**。所有转录过程都在你的本地电脑完成，真正做到数据主权完全掌握在自己手中。

### 💰 成本归零：一次下载，永久使用
没有按分钟计费，没有订阅费用，没有 API 调用限制。**下载一次，终身免费使用**。对于需要处理大量视频的用户来说，这意味着数千甚至数万元的成本节省。

### 📝 格式友好：Markdown 输出，万物互联
转录结果以标准 **Markdown** 格式输出，天然支持所有现代知识管理工具：Notion、Obsidian、语雀、飞书文档……你的知识可以无缝融入现有的工作流。

---

## 🎬 功能特性

| 功能 | 说明 |
|------|------|
| 🗂️ **文件夹批量导入** | 选择任意文件夹，自动扫描并列出其中所有 MP4 文件 |
| 🎙️ **Whisper 语音识别** | 使用 OpenAI Whisper 模型（`base`）进行中文语音识别，无需 GPU |
| 📝 **Markdown 输出** | 每个视频生成独立的 `.md` 文件，包含文件名、源文件、语言检测结果和转录正文 |
| ⏳ **实时进度条** | 显示当前处理进度和已完成/失败统计 |
| 🛑 **随时停止** | 点击「停止转录」可中断正在进行的转录任务，已完成的文件会被保存 |
| 🖥️ **开箱即用的 EXE** | 无需安装 Python 环境，双击即用 |

### 输出文件格式示例

```markdown
# video_name

**源文件**: video_name.mp4

**语言**: zh (概率: 0.99)

---

段落1文字内容

段落2文字内容
```

---

## 🏗️ 技术架构

MP4Transcriber 采用经典的三层桌面应用架构：

```
┌─────────────────────────────────────────────────────────┐
│  表现层 (Presentation)                                   │
│  ├── Tkinter GUI 框架                                   │
│  └── Linear Design 暗色主题                              │
├─────────────────────────────────────────────────────────┤
│  业务层 (Business Logic)                                 │
│  ├── 文件扫描与列表管理                                  │
│  ├── 多线程任务调度                                      │
│  └── 状态管理与进度追踪                                  │
├─────────────────────────────────────────────────────────┤
│  引擎层 (Engine)                                         │
│  ├── Faster-Whisper (CTranslate2 加速)                  │
│  └── FFmpeg (音频解码)                                  │
└─────────────────────────────────────────────────────────┘
```

### 核心技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 语音识别 | [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) | 基于 CTranslate2 的 Whisper 加速实现，速度提升 4 倍 |
| 音频解码 | FFmpeg / av | 高效提取视频音频流 |
| 界面框架 | tkinter | Python 内置 GUI 框架，深度定制 Linear Design 风格 |
| 打包工具 | PyInstaller | 单文件 EXE 构建 |

### 为什么选择 Faster-Whisper？

- **量化技术**：将模型权重从 32 位压缩到 8 位，内存占用减半
- **算子融合**：合并多个计算步骤，减少 CPU 调度开销
- **批处理优化**：智能合并短音频片段，提升并行效率
- **纯 CPU 运行**：无需独立显卡，普通办公电脑即可流畅使用

---

## 📦 安装与使用

### 系统要求

| 项目 | 要求 |
|------|------|
| 操作系统 | Windows 10/11（64位） |
| 内存 | 推荐 8GB 以上 |
| 磁盘 | 约 200MB（EXE 约 186MB + 模型约 140MB） |
| 网络 | 首次运行需要联网下载模型 |

### 方式一：直接使用 EXE（推荐）

1. **下载** `MP4Transcriber.exe` 到任意目录
2. **双击运行**，无需安装任何依赖
3. **首次运行**时，程序会自动下载 Whisper 模型（约 140MB），请保持网络连接
4. 点击「浏览」选择包含 MP4 文件的文件夹
5. 点击「开始转录」，等待完成
6. 转录的 Markdown 文件保存在原始 MP4 所在文件夹

### 方式二：从源码运行

**前置依赖：**
- Python 3.9+ (推荐 3.11)
- ffmpeg（用于音频解码，需添加到系统 PATH）

**安装步骤：**

```bash
# 1. 克隆或下载本仓库

# 2. 安装 Python 依赖
pip install faster-whisper==1.2.1

# 3. 安装 ffmpeg（Windows）
# 方法A: winget
winget install ffmpeg
# 方法B: choco
choco install ffmpeg
# 方法C: 直接下载 https://www.gyan.dev/ffmpeg/builds/

# 4. 运行
python main.py
```

### 方式三：打包为 EXE

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包（--onefile 产生单一 EXE，--windowed 隐藏命令行窗口）
pyinstaller --onefile --name "MP4Transcriber" --windowed --noconfirm main.py

# EXE 输出在 dist/ 目录
dist\MP4Transcriber.exe
```

---

## 🎨 界面预览

MP4Transcriber 采用 **Linear Design System** 设计语言：

- 🌙 **深色主题**：减少视觉疲劳，长时间使用不刺眼
- 💜 **紫色强调**：Linear 标志性的品牌紫，传递专业与科技感
- 📐 **极简留白**：去除一切不必要的装饰，让功能本身说话
- ✨ **精确排版**：每一个像素都经过精心计算

---

## 💡 应用场景

### 📈 投资学习：大师智慧的结构化沉淀
将投资大师的视频课程批量转录为 Markdown，导入 Obsidian/Notion 建立知识图谱，通过关键词瞬间定位知识点，提炼为结构化的投资规则。

### 📝 会议记录：从语音到行动项
会后将会议录音批量转录，通过关键词快速提取「行动项」「截止日期」「负责人」，建立可搜索的会议知识库。

### 🎬 内容创作：视频博主的效率神器
口播转脚本、提取金句、生成字幕文本，视频内容转文字后可改编为公众号文章、知乎回答、小红书笔记。

### 🎓 教育培训：在线课程的二次开发
课程转教材、知识点提取、智能问答训练、多语言翻译，充分释放录播课程的价值。

### ⚖️ 法律与医疗：专业领域的精准记录
庭审录音、问诊记录、咨询对话的本地转录，敏感数据不上传云端，符合隐私合规要求。

### 🔬 科研与学术：访谈与讲座的数字化
质性研究访谈转录、学术讲座观点提取、论文引文生成，加速研究进程。

---

## ❓ 常见问题

**Q: 首次运行提示 "faster-whisper 未安装"？**
> 下载 [faster-whisper](https://github.com/guillaumekln/faster-whisper) 并安装：`pip install faster-whisper`

**Q: 模型下载失败/超时？**
> 程序已配置 HuggingFace 国内镜像，如仍超时可手动设置：
> ```bash
> set HF_ENDPOINT=https://hf-mirror.com
> ```

**Q: 转录结果为空或质量很差？**
> Whisper `base` 模型适合标准普通话音频。如需更高精度，可更换为 `medium` 或 `large-v3`（需要更多内存和更长时间）。

**Q: 能否指定输出目录？**
> 当前版本输出到 MP4 源文件所在目录，未来版本会支持自定义输出路径。

**Q: 支持哪些语言？**
> 当前版本针对中文优化，Whisper 本身支持 99 种语言。后续版本将提供多语言切换功能。

---

## 🗺️ 路线图

### 短期规划（3-6个月）
- [ ] 多语言支持（英语、日语、韩语等）
- [ ] 模型选择（medium、large-v3 等更高精度模型）
- [ ] 自定义输出路径
- [ ] 时间戳标注

### 中期规划（6-12个月）
- [ ] 说话人分离
- [ ] 关键词自动提取
- [ ] 情感分析
- [ ] 批量导出格式（Word、PDF、SRT 字幕）

### 长期愿景（1-2年）
- [ ] 智能知识图谱构建
- [ ] 多智能体决策系统
- [ ] 实时语音转文字
- [ ] 云端协作与团队知识库

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的修改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开一个 Pull Request

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## 🙏 致谢

- [OpenAI Whisper](https://github.com/openai/whisper) — 强大的语音识别模型
- [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) — Whisper 的高效实现
- [CTranslate2](https://github.com/OpenNMT/CTranslate2) — 高性能推理引擎
- [FFmpeg](https://ffmpeg.org/) — 音视频处理的瑞士军刀
- [Linear](https://linear.app/) — 设计灵感来源

---

<p align="center">
  <b>让知识触手可及</b><br>
  Made with 💜 by MP4Transcriber Team
</p>
