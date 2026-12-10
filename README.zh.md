<p align="center">
  <img src="src/transkriptor/assets/icon-512.png" width="112" alt="Transkriptor 图标">
</p>

<h1 align="center">Transkriptor (W01 V2)</h1>

<p align="center">
  在本机将音频和视频文件转写为文字——带时间戳、说话人识别，<br>
  并可输出为 TXT 或 PDF。适用于 Windows 11（64 位），无需云端。
</p>

<p align="center">
  <img alt="Windows 11" src="https://img.shields.io/badge/Windows%2011-64--bit-0078D4">
  <img alt="Version" src="https://img.shields.io/badge/Version-2.0.0-5b4bdb">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-2ea44f">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB">
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.fr.md">Français</a> · <a href="README.ru.md">Русский</a> · <b>中文</b> · <a href="README.hi.md">हिन्दी</a></p>

![完成转写后的主窗口](docs/images/zh/main.png)

## 目录

- [功能](#功能)
- [安装](#安装)
- [使用方法](#使用方法)
- [界面语言](#界面语言)
- [录音语言与模型](#录音语言与模型)
- [输出](#输出)
- [GPU 加速 (NVIDIA)](#gpu-加速-nvidia)
- [隐私](#隐私)
- [技术](#技术)
- [从源代码运行与构建](#从源代码运行与构建)
- [已知限制](#已知限制)
- [许可证](#许可证)

## 功能

- **格式：** mp3、aac、m4a、wav、flac、ogg、opus、wma 以及 mp4、mkv、webm、mov、avi、m4v、ts——无需单独安装 FFmpeg
- **录音语言：** 德语、法语、英语、卢森堡语以及自动检测
- **卢森堡语专用模型：** 选择卢森堡语时，自动使用由 *Zenter fir d'Lëtzebuerger Sprooch*（ZLS）微调的 Whisper 模型
- **时间戳** `[HH:MM:SS]`，按段落标注（可关闭）
- **说话人识别**（“说话人 1”“说话人 2”……）——在 CPU 上离线运行，无需账号或访问令牌；人数可自动或固定（2–10）
- **输出为 TXT、PDF 或两者**；从不覆盖已有文件
- **进度条**、每个文件的状态、日志、任意数量文件的批量处理、拖放（包括整个文件夹）
- **11 种界面语言**，默认德语，可在设置中切换；阿拉伯语和乌尔都语从右向左显示
- **CPU 或 NVIDIA GPU**（如 RTX 3090）：一键下载 GPU 组件包，自动测试，失败时回退到 CPU
- **稳健：** 转写在独立进程中运行；“取消”立即生效，损坏的文件不会中断批处理
- **首次下载模型后即可离线使用**，无遥测，无日志文件

## 安装

1. 在 [**Releases**](https://github.com/MolNi1993/Transkriptor/releases) 下载 `Transkriptor-W01-V2-Setup-2.0.0-x64.exe`。
2. 运行安装程序。程序**为当前用户安装，无需管理员权限**，安装到
   `%LOCALAPPDATA%\Programs\Transkriptor (W01 V2)`，并创建开始菜单和桌面快捷方式。
3. 安装程序未经代码签名。首次启动时 Windows SmartScreen 可能显示
   “Windows 已保护你的电脑”→ **更多信息 → 仍要运行**。
   SHA-256 校验和与文件一同发布。

**无需**安装 Python、FFmpeg 或其他程序——所有内容都包含在安装程序中（约 110 MB）。
Whisper 模型会在首次使用时由程序自动下载。

卸载：通过 *设置 → 应用* 或 `Deinstallieren.exe`。卸载时会询问是否同时删除模型、GPU 组件包和设置。

## 使用方法

1. 将文件拖入窗口，或点击 **添加…**（Ctrl+O）。
2. 选择**录音语言**、**模型**、**计算设备**和**输出格式**；
   可选择开启**时间戳**和**说话人识别**。
3. 可选择**输出文件夹**（留空 = 保存在原文件旁边）。
4. **开始转写。** 进度条和日志显示处理情况，完成的文件会打上勾。
5. **打开输出文件夹**即可查看结果。

上次选择的选项会被保存。

## 界面语言

在 **设置 → 界面语言** 中设置。安装后界面为**德语**。
可选语言列表**默认处于折叠状态**，点击标题即可展开。
更改会立即生效（无需重启）并被保存。

| 折叠（默认） | 展开 |
|---|---|
| ![设置，语言列表折叠](docs/images/zh/settings.png) | ![设置，语言列表展开](docs/images/zh/settings-languages.png) |

可选：**德语**（默认）、英语、普通话（简体中文）、印地语、西班牙语、法语、阿拉伯语（标准语）、
孟加拉语、葡萄牙语、俄语和乌尔都语。每种语言都以其自身文字显示，并附上当前界面语言中的名称。
选择阿拉伯语和乌尔都语时，整个窗口会镜像显示（从右向左）：

![阿拉伯语界面（从右向左）](docs/images/shared/main-ar.png)

界面语言也决定 TXT 和 PDF 中的标签（“说话人 1”“Speaker 1”“Sprecher 1”……）。
转写出的文字始终保持录音本身的语言。

## 录音语言与模型

| 模型 | 大小 | 推荐用途 |
|---|---|---|
| `large-v3` | 3.1 GB | 最佳质量——配合 GPU |
| `large-v3-turbo` | 1.6 GB | 很好且明显更快 |
| **Lëtzebuergesch · large-v3-turbo (ZLS)** | 1.6 GB | **卢森堡语** |
| `medium` | 1.5 GB | 均衡 |
| `small` | 485 MB | 快速、质量良好——仅用 CPU 时 |
| `base`、`tiny` | 145 / 75 MB | 非常快，用于测试 |

每个模型在首次使用时下载一次（以百分比显示进度），之后保存在
`%LOCALAPPDATA%\Transkriptor (W01 V2)\models`。此后所有功能均可离线使用。

Whisper 对**德语、法语和英语**的识别效果非常好；选择“自动检测”时，程序会为每个文件判断语言。

**卢森堡语**对标准 Whisper 来说是“小语种”：自动检测常将其误判为德语，结果更像拼音式的转写。
因此选择“卢森堡语”时，程序会自动使用
[Zenter fir d'Lëtzebuerger Sprooch](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16)
的模型（基于约 75 小时卢森堡语微调，MIT 许可证）。测试结果：

| 模型 | “Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert.” 的识别结果 |
|---|---|
| 标准 `small` | “Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad.” |
| ZLS 模型 | “Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert.” |

不过，ZLS 模型也会把德语片段“卢森堡语化”——对于以德语或法语为主的录音，请使用 `large-v3` 并选择对应语言。

## 输出

文件名 = 源文件名（`Meeting.mp4` → `Meeting.txt` / `Meeting.pdf`）。
如果文件已存在，则生成 `Meeting (2).txt` 等——不会覆盖任何文件。

**TXT**（UTF-8）——非常适合后续处理，例如交给 AI：

```text
转写稿：Meeting.mp4
创建时间：2026-12-10 18:25
语言：德语 (de)
模型：small · CPU
时长：00:00:30
说话人数：2

[00:00:00] 说话人 1：Guten Morgen, ich möchte heute kurz über den Zeitplan für das neue Projekt sprechen.

[00:00:05] 说话人 2：Gerne.
[00:00:06] 说话人 2：Wir haben noch nicht entschieden, ob die Präsentation am Dienstag oder am Donnerstag stattfindet.
```

不带时间戳时，文字按说话人或停顿分段。

**PDF**（A4）——嵌入所有文字系统的字体，带页码，说话人加粗，时间戳为灰色。
已关闭连字，复制出的文字保持准确。

<p align="center"><img src="docs/images/zh/pdf.png" width="560" alt="PDF 输出片段"></p>

## GPU 加速 (NVIDIA)

不做任何额外设置时，所有处理都在 CPU 上运行。对于 NVIDIA 显卡（如 RTX 3090）：

1. **设置 → GPU 加速 → 下载 GPU 组件包。** 程序从 PyPI 下载 NVIDIA 官方的 cuBLAS 12 和 cuDNN 9 库
   （一次性，约 1.3 GB），通过 SHA-256 校验，并只解压所需的 DLL。
2. 随后在独立进程中自动测试 GPU（“状态：就绪——NVIDIA GeForce RTX 3090”）。
3. 此时 **计算设备：自动** 会使用 GPU（float16，每批 16 段的批量推理）。

需要较新的 NVIDIA 驱动程序。如果 GPU 出现故障，程序会回退到 CPU，并在日志中说明。

## 隐私

- 处理**完全在本地**进行。音频、视频和文字不会离开电脑。
- 仅在下载模型（`huggingface.co`）以及按需下载 GPU 组件包（`pypi.org`）时访问网络。遥测已关闭。
- **不写入任何日志文件**；日志只存在于窗口中。
- 只保存设置（`%APPDATA%\Transkriptor (W01 V2)\settings.json`：界面语言、上次选择的选项、
  输出文件夹、GPU 测试结果），以及 `%LOCALAPPDATA%\Transkriptor (W01 V2)` 中的模型和 GPU 组件包。
- PDF 元数据包含标题和程序名称，但不包含用户名。

## 技术

```mermaid
flowchart LR
    A["音频 / 视频<br/>mp3 · aac · mp4 · mkv · webm …"] --> B["PyAV (FFmpeg)<br/>16 kHz 单声道"]
    B --> C["Silero VAD<br/>语音片段"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["说话人识别<br/>pyannote 分割 + WeSpeaker<br/>sherpa-onnx"]
    D --> F["词 ↔ 说话人<br/>对应与平滑"]
    E --> F
    F --> G["TXT"]
    F --> H["PDF (Qt)"]
```

| 组件 | 实现 |
|---|---|
| 界面 | 通过 PySide6 使用 Qt 6；原生 Windows 11 风格；11 种语言实时切换，支持 RTL |
| 进程模型 | 界面为每个任务启动一个工作进程；消息以 JSON 行传递；“取消”即结束该进程 |
| 音频 | 基于 PyAV（内置 FFmpeg）的自有解码器，跳过损坏的数据包 |
| 语音识别 | faster-whisper 1.2 / CTranslate2 4.9；CPU int8，GPU float16 批量推理 |
| 说话人识别 | sherpa-onnx 2.0，配合 pyannote segmentation-3.0 和 WeSpeaker ResNet34-LM；按词对应 |
| PDF | QTextDocument + QPdfWriter，嵌入字体 |
| 安装程序 | 内嵌 Python 3.12、小型 C 启动器（`Transkriptor.exe`）、NSIS；在 Linux 上交叉构建 |

详细技术说明（流程、参数、协议、构建、测试——德语）：**[docs/TECHNIK.md](docs/TECHNIK.md)**。

### 项目结构

```text
src/transkriptor/        程序
  app.py                 界面（主窗口、设置、GPU）
  worker.py              工作进程（执行任务，JSON 消息）
  engine.py              读取音频、Whisper、说话人识别、生成文本行
  export.py              TXT 与 PDF 输出
  gpu.py                 GPU 组件包（下载、校验）、GPU 测试
  i18n.py                11 种界面语言的翻译
  settings.py, paths.py  设置与存储位置
installer/               Windows 构建：build_windows.sh、NSIS 脚本、C 启动器
tools/                   测试文件、界面测试、安装包检查、截图、图标
docs/                    技术说明、简要指南、图片
```

## 从源代码运行与构建

**在 Windows 上从源代码运行**（Python 3.12，64 位）：

```bat
install.bat     :: 创建 .venv 并安装 requirements.txt
start.bat       :: 启动程序
```

**构建安装程序**（在 Linux 上，如 Ubuntu 24.04）：

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip
pip install huggingface-hub
bash installer/build_windows.sh        # -> dist/Transkriptor-W01-V2-Setup-2.0.0-x64.exe
pip install pefile && python tools/check_windows_bundle.py build/windows/stage
```

**测试**（在 Linux 上，无需显示器）：

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia          # 合成语音，mp3/aac/mp4/mkv/webm
python tools/gui_smoke_test.py testmedia tiny       # 72 项检查，含一次真实转写
```

## 已知限制

- **卢森堡语**仍比德语、法语和英语更难识别；频繁切换语言（卢森堡语/法语/德语）的录音会被 ZLS 模型偏向卢森堡语。
- **说话人识别**是一种估计：重叠讲话、很短的插话或相似的声音可能被错误归属。固定说话人数有帮助。
- Whisper 偶尔会在录音结尾的静音中凭空生成套话（例如“谢谢。”）。
- 安装程序**未签名**（首次启动时有 SmartScreen 提示）。
- 中文、印地语、西班牙语、阿拉伯语、孟加拉语、葡萄牙语、俄语和乌尔都语的翻译借助 AI 完成——欢迎指正（`src/transkriptor/i18n.py`）。
- 截图在 Linux 上自动生成（Qt “Fusion” 风格）；在 Windows 11 上程序使用原生 Windows 11 风格。

## 许可证

发布者：[MolNi1993](https://github.com/MolNi1993) · [MIT](LICENSE)。包含及下载的组件（Whisper 模型、Qt、
FFmpeg、sherpa-onnx、pyannote、WeSpeaker、NVIDIA 库等）适用各自的许可证——见
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。更新记录：[CHANGELOG.md](CHANGELOG.md)。
