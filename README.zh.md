<p align="center">
  <img src="docs/icon.png" width="112" alt="Transkriptor 应用图标">
</p>

<h1 align="center">Transkriptor</h1>

<p align="center">
  <b>把音频和视频转成文字——在 Windows 11 和 Linux 本机运行，使用 Whisper，支持 CPU 或 NVIDIA 显卡</b><br>
  时间戳 · 说话人识别 · TXT 与 PDF · 卢森堡语 · 11 种界面语言 · Android 遥控 · 无需云端
</p>

<p align="center">
  <a href="LICENSE"><img alt="许可证：MIT" src="https://img.shields.io/badge/License-MIT-blue"></a>
  <img alt="Windows 11 x64" src="https://img.shields.io/badge/Windows-11%20x64-0078D4">
  <img alt="Linux x86_64" src="https://img.shields.io/badge/Linux-x86__64-FCC624">
  <a href="../../releases/latest"><img alt="版本 3.0.0" src="https://img.shields.io/badge/Version-3.0.0-success"></a>
  <img alt="网络：仅用于下载模型" src="https://img.shields.io/badge/Internet-model%20download%20only-lightgrey">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <b>中文</b> ·
  <a href="README.hi.md">हिन्दी</a>
</p>

---

Transkriptor 把录音变成文字：会议、访谈、讲座、语音备忘录、视频。所有计算都在**你自己的电脑上**完成，没有云端、没有账号、没有遥测。只有第一次下载语音模型时才需要联网。

结果是 TXT 或 PDF 文件，可以带时间戳并区分说话人。TXT 的格式很简洁，适合继续处理，例如交给 AI 助手。

**下载：** [Windows 安装程序](../../releases/latest) · [Linux：AppImage 和 .deb](../../releases/tag/v3.0.0-linux)。需要 Windows 11（64 位）或 2022 年及以后的 64 位 Linux 发行版；NVIDIA 显卡为可选。

## 屏幕截图

![批量处理后的主窗口](docs/images/zh/main.png)

| 正在转写 | PDF 输出 |
|---|---|
| ![正在转写](docs/images/zh/running.png) | ![PDF 输出](docs/images/zh/pdf.png) |

| 用手机远程访问 | 首次启动时选择语言 |
|---|---|
| ![用手机远程访问](docs/images/zh/remote.png) | ![首次启动时选择语言](docs/images/zh/first-start.png) |

| 设置 | 设置：语言列表 |
|---|---|
| ![设置](docs/images/zh/settings.png) | ![设置：语言列表](docs/images/zh/settings-languages.png) |

| Linux：主窗口 | Linux：远程访问 |
|---|---|
| ![Linux：主窗口](docs/images/zh/linux.png) | ![Linux：远程访问](docs/images/zh/linux-remote.png) |

> 这些图片由 `tools/screenshots.py` 直接从界面生成（在 Windows 11 上，最后两张在 Linux 上），其中的文件、路径、时间和地址都是虚构的。

## 目录

- [功能](#功能)
- [速度](#速度)
- [安装](#安装)
- [使用方法](#使用方法)
- [录音语言与模型](#录音语言与模型)
- [输出](#输出)
- [GPU 加速](#gpu-加速)
- [用手机遥控](#用手机遥控)
- [隐私](#隐私)
- [技术](#技术)
- [从源代码构建](#从源代码构建)
- [项目结构](#项目结构)
- [许可证与第三方组件](#许可证与第三方组件)
- [已知限制](#已知限制)

## 功能

- **输入：** mp3、aac、m4a、wav、flac、ogg、opus、wma、amr 以及 mp4、mkv、webm、mov、avi、m4v、ts、3gp；支持单个文件、整个文件夹和拖放
- **录音语言：** 德语、法语、英语、卢森堡语以及自动检测
- **卢森堡语专用模型：** 自动使用 *Zenter fir d'Lëtzebuerger Sprooch*（ZLS）的模型
- **时间戳** `[HH:MM:SS]`，按段落标注，可选
- **说话人识别**（“说话人 1”“说话人 2”……），无需账号或访问令牌；人数可自动判断或固定（2–10）
- **输出** TXT、PDF 或两者；从不覆盖已有文件
- **队列：** 每个文件都有自己的状态，可暂停、继续和取消；损坏的文件不会影响其他文件
- **CPU 或 NVIDIA 显卡：** 一键下载 GPU 组件包，自动测试，失败时改用 CPU
- **手机遥控：** 从 Android 手机发送录音，并在手机上阅读完成的文字
- **11 种界面语言，** 首次启动时选择；阿拉伯语和乌尔都语从右向左显示
- **首次下载模型后可离线使用，** 不写日志文件

## 速度

在 Windows 11 上用已安装的程序测得：录音时长 10 分 10 秒，两位说话人，开启时间戳和说话人识别。

| 模型与硬件 | 总用时 | 其中转写 |
|---|---|---|
| `large-v3`，NVIDIA GeForce RTX 3090 | 1 分 36 秒 | 44 秒 |
| `small`，12 核处理器，无显卡 | 2 分 51 秒 | 2 分 |

每次运行加载模型还需要几秒钟。说话人识别始终在 CPU 上计算。

## 安装

### Windows

1. 在[发布页面](../../releases/latest)下载 **`Transkriptor-v3.0.0-Setup.exe`** 并运行。
2. 程序为当前用户安装到 `%LOCALAPPDATA%\Programs\Transkriptor`，无需管理员权限，并在开始菜单和桌面创建快捷方式。安装界面跟随 Windows 的语言（9 种语言，其余显示英语）。
3. 首次启动时选择界面语言。

Python、FFmpeg 等都已包含在内。安装程序没有代码签名，因此 Windows SmartScreen 可能显示“Windows 已保护你的电脑”：*更多信息 → 仍要运行*。SHA-256 校验和在发布页面的 `SHA256SUMS.txt` 中。

**从版本 2 升级：** 安装程序会移除版本 2。首次启动时会接管原有的设置、模型和 GPU 组件包。

卸载：*Windows 设置 → 应用*。卸载时会询问是否同时删除模型和设置。

### Linux

| 发行版 | [Linux 发布页面](../../releases/tag/v3.0.0-linux)中的文件 |
|---|---|
| Debian 12、Ubuntu 22.04、Linux Mint 21 或更新版本 | `transkriptor_3.0.0_amd64.deb` |
| Fedora、openSUSE、Arch 等（glibc 2.34 或更新版本） | `Transkriptor-v3.0.0-linux-x86_64.AppImage` |

**.deb：** 用 `sudo apt install ./transkriptor_3.0.0_amd64.deb` 安装，用 `sudo apt remove transkriptor` 卸载。

**AppImage：** 将文件设为可执行后直接启动，无需安装：

```bash
chmod +x Transkriptor-v3.0.0-linux-x86_64.AppImage
./Transkriptor-v3.0.0-linux-x86_64.AppImage
./Transkriptor-v3.0.0-linux-x86_64.AppImage --add-to-menu    # 可选：添加到应用程序菜单
```

Python、FFmpeg 以及所有界面语言的字体都已包含在内。卸载后，模型和设置仍保留在 `~/.local/share/transkriptor` 和 `~/.config/transkriptor` 中，直到你删除这些文件夹。

## 使用方法

1. 把文件拖进窗口，或点击 **添加…**。
2. 选择录音语言、模型和输出格式，需要时开启时间戳和说话人识别。
3. 选择输出文件夹；留空则保存在原文件旁边。
4. 点击 **开始转写**。进度条和日志显示处理情况，完成的文件会打上勾。

上次选择的选项会被记住。界面语言可随时在 *设置 → 界面语言* 中更改，立即生效。它也决定输出文件中的标签（“说话人 1”“Speaker 1”……）；转写的文字始终保持录音的语言。

## 录音语言与模型

| 模型 | 大小 | 适用场景 |
|---|---|---|
| `large-v3` | 3.1 GB | 最佳质量，配合显卡 |
| `large-v3-turbo` | 1.6 GB | 很好且明显更快 |
| Lëtzebuergesch · `large-v3-turbo`（ZLS） | 1.6 GB | 卢森堡语 |
| `medium` | 1.5 GB | 均衡 |
| `small` | 485 MB | 没有显卡时质量良好 |
| `base`、`tiny` | 145 / 75 MB | 试用 |

每个模型在首次使用时下载一次，保存到 `%LOCALAPPDATA%\Transkriptor\models`（Windows）或 `~/.local/share/transkriptor/models`（Linux）。其他程序已通过 Hugging Face 下载的模型会直接使用。

标准 Whisper 不擅长**卢森堡语**：常把它当成德语，并按发音拼写。因此选择“卢森堡语”后，Transkriptor 会使用由 [ZLS](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16) 微调的模型：

| 模型 | “Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert.” 的结果 |
|---|---|
| 标准 `small` | “Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad.” |
| ZLS | “Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert.” |

如果录音以德语或法语为主，请使用 `large-v3` 并选择对应的语言。

## 输出

`Meeting.mp4` 会生成 `Meeting.txt` 和/或 `Meeting.pdf`。如果同名文件已存在，新文件名为 `Meeting (2).txt`。

```text
转写稿：Meeting.mp4
创建时间：2026-12-22 14:30
语言：英语 (en)
模型：large-v3 · GPU
时长：00:00:40
说话人数：2

[00:00:00] 说话人 1：Good morning, I would like to talk briefly about the schedule for the new project.

[00:00:06] 说话人 2：Sure. We haven’t decided yet whether the presentation is on Tuesday or on Thursday.
```

TXT 文件采用 UTF-8 编码。PDF 文件为 A4，内嵌所有文字系统的字体并带页码；已关闭连字，复制出的文字保持准确。

## GPU 加速

默认全部由 CPU 计算。如果有 NVIDIA 显卡：

1. *设置 → GPU 加速 → 下载 GPU 组件包*。Transkriptor 从 PyPI 下载 NVIDIA 的 cuBLAS 12 和 cuDNN 9（一次性，约 1.3 GB；Linux 上只需 cuBLAS，约 0.6 GB），并用 SHA-256 校验。
2. 随后在独立进程中测试显卡，并显示“状态：就绪——…”。
3. 此后在 *计算设备：自动* 下就会使用显卡。

需要较新的 NVIDIA 驱动程序。显卡出现故障时由 CPU 接手，日志中会有说明。

## 用手机遥控

Android 应用 [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) 可以把录音机、相册或 WhatsApp 中的录音发送到电脑、控制转写并显示完成的文字。在家通过 Wi-Fi 直接连接，外出时通过 Tailscale 连接，无需端口转发。

1. 在电脑上打开 *设置 → 远程访问（Android）*，勾选 *开启远程访问*。
2. 点击 *在 Windows 防火墙中放行*，并确认 Windows 的提示。在 Linux 上，按钮名为 *在防火墙中放行*，仅在 ufw 或 firewalld 启用时显示。
3. 点击 *显示二维码*，在应用中扫描。

远程访问默认关闭，连接经过加密，只允许已配对的设备。详情（英语）：[docs/REMOTE-ACCESS.md](docs/REMOTE-ACCESS.md)。

## 隐私

- 音频、视频和文字只在你的电脑上处理。
- Transkriptor 只在下载模型（`huggingface.co`）以及按需下载 GPU 组件包（`pypi.org`）时联网。所用库的遥测已关闭。
- 不写日志文件；日志只存在于窗口中。
- 会保存的内容：设置（`%APPDATA%\Transkriptor`，Linux 上为 `~/.config/transkriptor`），以及 `%LOCALAPPDATA%\Transkriptor` 或 `~/.local/share/transkriptor` 中的模型、GPU 组件包和远程访问数据。
- PDF 元数据包含标题和程序名称，不包含用户名。

## 技术

```mermaid
flowchart LR
    A["音频 / 视频"] --> B["PyAV + FFmpeg<br/>16 kHz 单声道"]
    B --> C["Silero VAD<br/>语音片段"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["说话人识别<br/>pyannote + WeSpeaker<br/>sherpa-onnx"]
    D --> F["词 ↔ 说话人<br/>对应"]
    E --> F
    F --> G["TXT · PDF"]
```

| 部分 | 实现方式 |
|---|---|
| 界面 | Qt 6（PySide6），Windows 11 原生外观，Linux 上支持 X11 和 Wayland，切换语言无需重启 |
| 进程 | 转写在独立进程中运行；消息为 JSON 行；暂停会挂起进程，取消会结束进程 |
| 读取音频 | PyAV 加自行编译的精简版 FFmpeg；跳过损坏的数据包 |
| 语音识别 | faster-whisper 1.2 / CTranslate2 4.9，在显卡上批量推理 |
| 说话人识别 | sherpa-onnx 2.0，使用 pyannote segmentation-3.0 和 WeSpeaker ResNet34-LM，逐词对应 |
| 远程访问 | 基于 Python 标准库的 HTTPS 服务器，固定证书，二维码配对 |
| Windows 安装程序 | 内嵌 Python 3.12，小型 C 启动器，NSIS；在 Linux 上交叉构建 |
| Linux 软件包 | 独立的 Python 3.12，AppImage 和 .deb 使用相同的文件，在 glibc 2.34 的容器中构建 |

详细说明（德语）：[docs/TECHNIK.md](docs/TECHNIK.md)。

## 从源代码构建

**在 Windows 上运行**（Python 3.12，64 位）：

```bat
install.bat     :: 创建 .venv 并安装 requirements.txt
start.bat       :: 启动程序
```

**在 Linux 上运行**（Python 3.12 或更新版本）：

```bash
./install.sh    # 创建 .venv 并安装 requirements.txt
./start.sh      # 启动程序
```

**构建 Windows 安装程序**，在 Linux 上进行，例如 Ubuntu 24.04：

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip git make nasm
pip install huggingface-hub pefile
installer/build_windows.sh       # -> dist/Transkriptor-v3.0.0-Setup.exe
python tools/check_windows_bundle.py build/windows/stage
```

**构建 Linux 软件包**（只需 Docker 或 Podman）：

```bash
installer/build_linux.sh         # -> dist/*.AppImage 和 dist/*.deb
```

每种构建第一次运行时还会编译 FFmpeg（双核约 10 分钟）。

**测试**，在 Linux 上进行，无需显示器：

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia        # 合成语音，mp3、aac、mp4、mkv、webm
python tools/gui_smoke_test.py testmedia tiny    # 界面测试，包含真实转写
python tools/remote_test.py                      # 从外部测试远程访问
python tools/linux_test.py transkriptor testmedia  # 已安装的 Linux 软件包
```

## 项目结构

```text
src/transkriptor/        程序
  app.py                 主窗口、设置、首次启动
  runner.py              队列，工作进程的启动、暂停和取消
  worker.py              工作进程
  engine.py              读取音频、Whisper、说话人识别
  export.py              TXT 和 PDF
  gpu.py                 GPU 组件包与显卡测试
  i18n.py                11 种语言的文本
  linux.py               Linux：启动、字体、应用程序菜单
  remote/                远程访问：HTTPS 服务器、配对、接收文件夹、Windows 与 Linux 设置
installer/               Windows 构建、FFmpeg 构建、NSIS 脚本、启动器
  linux/                 Linux 构建：容器、AppImage、.deb
tools/                   测试、屏幕截图、测试录音
docs/                    技术说明、远程访问、图片
licenses/                随附库的许可证文本
```

## 许可证与第三方组件

Transkriptor 是自由软件，采用 [MIT 许可证](LICENSE)。模型、Qt、FFmpeg、NVIDIA 库和其他组件各自保留原有许可证，见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。随附的 FFmpeg 为 LGPL 构建，不含 GPL 部分；其源代码附在发布页面。更新记录：[CHANGELOG.md](CHANGELOG.md)。

## 已知限制

- 卢森堡语仍比德语、法语和英语困难。录音中切换语言时，ZLS 模型会把文字偏向卢森堡语。
- 说话人识别只是估计。同时说话、简短插话或相似的声音可能被分错；固定说话人数会有帮助。
- 录音结尾静音时，Whisper 偶尔会凭空写出一句话（如“谢谢”）。
- 界面翻译由 AI 完成，欢迎指正（`src/transkriptor/i18n.py`）。
- 未在 Windows 10 上测试。
- Linux：GPU 加速尚未在 NVIDIA 显卡上试过，由内置的 GPU 测试决定；测试失败时由 CPU 计算。
- Linux：GNOME 需要安装 *AppIndicator* 扩展才会显示通知区域图标（Ubuntu 已自带）。
