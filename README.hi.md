<p align="center">
  <img src="docs/icon.png" width="112" alt="Transkriptor ऐप आइकन">
</p>

<h1 align="center">Transkriptor</h1>

<p align="center">
  <b>ऑडियो और वीडियो को टेक्स्ट में बदलें – सीधे अपने Windows 11 या Linux PC पर, CPU या NVIDIA GPU पर Whisper के साथ</b><br>
  टाइमस्टैम्प · वक्ता पहचान · TXT और PDF · लक्ज़मबर्गिश · इंटरफ़ेस की 11 भाषाएँ · Android रिमोट कंट्रोल · कोई क्लाउड नहीं
</p>

<p align="center">
  <a href="LICENSE"><img alt="लाइसेंस: MIT" src="https://img.shields.io/badge/License-MIT-blue"></a>
  <img alt="Windows 11 x64" src="https://img.shields.io/badge/Windows-11%20x64-0078D4">
  <img alt="Linux x86_64" src="https://img.shields.io/badge/Linux-x86__64-FCC624">
  <a href="../../releases/latest"><img alt="संस्करण 3.0.0" src="https://img.shields.io/badge/Version-3.0.0-success"></a>
  <img alt="इंटरनेट: केवल मॉडल डाउनलोड के लिए" src="https://img.shields.io/badge/Internet-model%20download%20only-lightgrey">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh.md">中文</a> ·
  <b>हिन्दी</b>
</p>

---

Transkriptor रिकॉर्डिंग को टेक्स्ट में बदलता है: मीटिंग, इंटरव्यू, लेक्चर, वॉइस नोट, वीडियो। सारी गणना **आपके अपने कंप्यूटर पर** होती है। न क्लाउड, न खाता, न
टेलीमेट्री। इंटरनेट केवल एक बार स्पीच मॉडल डाउनलोड करने के लिए चाहिए।

परिणाम एक TXT या PDF फ़ाइल है, चाहें तो टाइमस्टैम्प और अलग-अलग वक्ताओं के साथ। TXT फ़ाइल का सरल ढाँचा आगे के काम के लिए सुविधाजनक है, जैसे किसी AI सहायक के साथ।

**डाउनलोड:** [Windows इंस्टॉलर](../../releases/latest) · [Linux: AppImage और .deb](../../releases/tag/v3.0.0-linux)। Windows 11 (64-बिट) या 2022 या उसके बाद का 64-बिट
Linux डिस्ट्रिब्यूशन ज़रूरी है; NVIDIA GPU वैकल्पिक है।

## स्क्रीनशॉट

![सभी फ़ाइलें पूरी होने के बाद मुख्य विंडो](docs/images/hi/main.png)

| ट्रांसक्रिप्शन जारी | PDF आउटपुट |
|---|---|
| ![ट्रांसक्रिप्शन जारी](docs/images/hi/running.png) | ![PDF आउटपुट](docs/images/hi/pdf.png) |

| फ़ोन से रिमोट एक्सेस | पहली शुरुआत पर भाषा का चुनाव |
|---|---|
| ![फ़ोन से रिमोट एक्सेस](docs/images/hi/remote.png) | ![पहली शुरुआत पर भाषा का चुनाव](docs/images/hi/first-start.png) |

| सेटिंग्स | सेटिंग्स: भाषाओं की सूची |
|---|---|
| ![सेटिंग्स](docs/images/hi/settings.png) | ![सेटिंग्स: भाषाओं की सूची](docs/images/hi/settings-languages.png) |

| Linux: मुख्य विंडो | Linux: रिमोट एक्सेस |
|---|---|
| ![Linux: मुख्य विंडो](docs/images/hi/linux.png) | ![Linux: रिमोट एक्सेस](docs/images/hi/linux-remote.png) |

> ये चित्र `tools/screenshots.py` सीधे इंटरफ़ेस से बनाता है (Windows 11 पर, आख़िरी दो Linux पर); इनमें दिखने वाली फ़ाइलें, पथ, समय और पते काल्पनिक हैं।

## विषय-सूची

- [विशेषताएँ](#विशेषताएँ)
- [गति](#गति)
- [इंस्टॉलेशन](#इंस्टॉलेशन)
- [उपयोग](#उपयोग)
- [रिकॉर्डिंग की भाषाएँ और मॉडल](#रिकॉर्डिंग-की-भाषाएँ-और-मॉडल)
- [आउटपुट](#आउटपुट)
- [GPU त्वरण](#gpu-त्वरण)
- [फ़ोन से रिमोट कंट्रोल](#फ़ोन-से-रिमोट-कंट्रोल)
- [गोपनीयता](#गोपनीयता)
- [तकनीक](#तकनीक)
- [सोर्स कोड से बिल्ड करना](#सोर्स-कोड-से-बिल्ड-करना)
- [प्रोजेक्ट की संरचना](#प्रोजेक्ट-की-संरचना)
- [लाइसेंस और थर्ड-पार्टी घटक](#लाइसेंस-और-थर्ड-पार्टी-घटक)
- [ज्ञात सीमाएँ](#ज्ञात-सीमाएँ)

## विशेषताएँ

- **इनपुट:** mp3, aac, m4a, wav, flac, ogg, opus, wma, amr और mp4, mkv, webm, mov, avi, m4v, ts, 3gp; अलग-अलग फ़ाइलें, पूरे फ़ोल्डर, ड्रैग-एंड-ड्रॉप
- **रिकॉर्डिंग की भाषाएँ:** जर्मन, फ़्रेंच, अंग्रेज़ी, लक्ज़मबर्गिश और स्वचालित पहचान
- **लक्ज़मबर्गिश के लिए अलग मॉडल:** *Zenter fir d'Lëtzebuerger Sprooch* (ZLS) का मॉडल अपने-आप चुना जाता है
- **टाइमस्टैम्प** `[HH:MM:SS]` हर अंश के लिए, वैकल्पिक
- **वक्ता पहचान** (“वक्ता 1”, “वक्ता 2” …) बिना खाते या एक्सेस टोकन के; संख्या स्वचालित या तय (2–10)
- **आउटपुट** TXT, PDF या दोनों में; मौजूदा फ़ाइलें कभी ओवरराइट नहीं होतीं
- **कतार:** हर फ़ाइल की अपनी स्थिति, रोकना और जारी रखना, रद्द करना; एक ख़राब फ़ाइल बाकी को नहीं रोकती
- **CPU या NVIDIA GPU:** एक क्लिक में GPU पैकेज, स्वचालित जाँच, समस्या होने पर CPU काम सँभालता है
- **रिमोट कंट्रोल:** Android फ़ोन से रिकॉर्डिंग भेजें और तैयार टेक्स्ट वहीं पढ़ें
- **इंटरफ़ेस की 11 भाषाएँ,** पहली शुरुआत पर चुनें; अरबी और उर्दू दाएँ से बाएँ
- **ऑफ़लाइन** – पहला मॉडल डाउनलोड होने के बाद; कोई लॉग फ़ाइल नहीं

## गति

Windows 11 पर इंस्टॉल किए गए प्रोग्राम से मापा गया: 10 मिनट 10 सेकंड की रिकॉर्डिंग, दो वक्ता, टाइमस्टैम्प और वक्ता पहचान चालू।

| मॉडल और हार्डवेयर | कुल समय | इसमें ट्रांसक्रिप्शन |
|---|---|---|
| `large-v3`, NVIDIA GeForce RTX 3090 पर | 1 मिनट 36 सेकंड | 44 सेकंड |
| `small`, 12-कोर प्रोसेसर पर, बिना GPU | 2 मिनट 51 सेकंड | 2 मिनट |

मॉडल लोड होने में हर बार कुछ सेकंड और लगते हैं। वक्ता पहचान हमेशा CPU पर चलती है।

## इंस्टॉलेशन

### Windows

1. [रिलीज़ पेज](../../releases/latest) से **`Transkriptor-v3.0.0-Setup.exe`** डाउनलोड करके चलाएँ।
2. प्रोग्राम मौजूदा उपयोगकर्ता के लिए, बिना एडमिनिस्ट्रेटर अधिकारों के, `%LOCALAPPDATA%\Programs\Transkriptor` में इंस्टॉल होता है और स्टार्ट मेनू तथा डेस्कटॉप पर
   शॉर्टकट बनाता है। सेटअप आपके Windows की भाषा में चलता है (9 भाषाएँ, बाकी में अंग्रेज़ी)।
3. पहली शुरुआत पर इंटरफ़ेस की भाषा चुनें।

Python, FFmpeg और बाकी सब कुछ शामिल है। इंस्टॉलर कोड-साइन नहीं है, इसलिए Windows SmartScreen “Windows ने आपके PC को सुरक्षित रखा” दिखा सकता है: *अधिक जानकारी →
फिर भी चलाएँ*। SHA-256 चेकसम रिलीज़ की `SHA256SUMS.txt` फ़ाइल में हैं।

**संस्करण 2 से अपग्रेड:** इंस्टॉलर संस्करण 2 को हटा देता है। सेटिंग्स, मॉडल और GPU पैकेज पहली शुरुआत पर ले लिए जाते हैं।

अनइंस्टॉल: *Windows सेटिंग्स → ऐप्स*। तब पूछा जाता है कि मॉडल और सेटिंग्स भी हटाई जाएँ या नहीं।

### Linux

| डिस्ट्रिब्यूशन | [Linux रिलीज़](../../releases/tag/v3.0.0-linux) की फ़ाइल |
|---|---|
| Debian 12, Ubuntu 22.04, Linux Mint 21 या नया | `transkriptor_3.0.0_amd64.deb` |
| Fedora, openSUSE, Arch और अन्य (glibc 2.34 या नया) | `Transkriptor-v3.0.0-linux-x86_64.AppImage` |

**.deb:** `sudo apt install ./transkriptor_3.0.0_amd64.deb` से इंस्टॉल करें, `sudo apt remove transkriptor` से हटाएँ।

**AppImage:** फ़ाइल को चलाने योग्य बनाकर शुरू करें, इंस्टॉल करने की ज़रूरत नहीं:

```bash
chmod +x Transkriptor-v3.0.0-linux-x86_64.AppImage
./Transkriptor-v3.0.0-linux-x86_64.AppImage
./Transkriptor-v3.0.0-linux-x86_64.AppImage --add-to-menu    # वैकल्पिक: ऐप्लिकेशन मेनू में जोड़ें
```

Python, FFmpeg और इंटरफ़ेस की सभी भाषाओं के फ़ॉन्ट शामिल हैं। हटाने के बाद भी मॉडल और सेटिंग्स `~/.local/share/transkriptor` और `~/.config/transkriptor` में रहते हैं,
जब तक आप ये फ़ोल्डर न मिटाएँ।

## उपयोग

1. फ़ाइलें विंडो में खींचें या **जोड़ें …** पर क्लिक करें।
2. रिकॉर्डिंग की भाषा, मॉडल और आउटपुट चुनें; चाहें तो टाइमस्टैम्प और वक्ता पहचान चालू करें।
3. गंतव्य फ़ोल्डर चुनें या खाली छोड़ें, तब परिणाम मूल फ़ाइल के पास सहेजा जाता है।
4. **ट्रांसक्रिप्शन शुरू करें** पर क्लिक करें। प्रगति पट्टी और लॉग स्थिति दिखाते हैं; पूरी हुई फ़ाइलों पर सही का निशान लगता है।

पिछली बार चुने गए विकल्प याद रखे जाते हैं। इंटरफ़ेस की भाषा कभी भी *सेटिंग्स → इंटरफ़ेस की भाषा* में बदली जा सकती है और तुरंत लागू होती है। वही आउटपुट के लेबल भी तय करती है
(“वक्ता 1”, “Speaker 1” …); ट्रांसक्राइब किया गया टेक्स्ट रिकॉर्डिंग की भाषा में रहता है।

## रिकॉर्डिंग की भाषाएँ और मॉडल

| मॉडल | आकार | किसके लिए अच्छा |
|---|---|---|
| `large-v3` | 3.1 GB | सर्वोत्तम गुणवत्ता, GPU के साथ |
| `large-v3-turbo` | 1.6 GB | बहुत अच्छा और काफ़ी तेज़ |
| Lëtzebuergesch · `large-v3-turbo` (ZLS) | 1.6 GB | लक्ज़मबर्गिश |
| `medium` | 1.5 GB | संतुलित |
| `small` | 485 MB | बिना GPU के अच्छी गुणवत्ता |
| `base`, `tiny` | 145 / 75 MB | आज़माने के लिए |

हर मॉडल पहली बार उपयोग पर एक बार `%LOCALAPPDATA%\Transkriptor\models` (Windows) या `~/.local/share/transkriptor/models` (Linux) में डाउनलोड होता है। जो मॉडल किसी दूसरे प्रोग्राम ने Hugging Face से पहले ही डाउनलोड किए हैं, वे दोबारा काम
में लिए जाते हैं।

सामान्य Whisper **लक्ज़मबर्गिश** को ठीक से नहीं सँभालता: अक्सर उसे जर्मन समझता है और उच्चारण के अनुसार लिखता है। इसलिए लक्ज़मबर्गिश चुनते ही Transkriptor
[ZLS](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16) द्वारा प्रशिक्षित मॉडल का उपयोग करता है:

| मॉडल | “Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert.” का परिणाम |
|---|---|
| सामान्य `small` | “Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad.” |
| ZLS | “Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert.” |

जो रिकॉर्डिंग मुख्य रूप से जर्मन या फ़्रेंच में हों, उनके लिए संबंधित भाषा के साथ `large-v3` बेहतर है।

## आउटपुट

`Meeting.mp4` से `Meeting.txt` और/या `Meeting.pdf` बनती है। अगर इस नाम की फ़ाइल पहले से है, तो नई फ़ाइल `Meeting (2).txt` कहलाती है।

```text
ट्रांसक्रिप्ट: Meeting.mp4
बनाया गया: 2026-12-22 14:30
भाषा: अंग्रेज़ी (en)
मॉडल: large-v3 · GPU
अवधि: 00:00:40
वक्ता: 2

[00:00:00] वक्ता 1: Good morning, I would like to talk briefly about the schedule for the new project.

[00:00:06] वक्ता 2: Sure. We haven’t decided yet whether the presentation is on Tuesday or on Thursday.
```

TXT फ़ाइलें UTF-8 में होती हैं। PDF फ़ाइलें A4 में, सभी लिपियों के लिए एम्बेडेड फ़ॉन्ट और पृष्ठ संख्या के साथ; लिगेचर बंद हैं, ताकि कॉपी किया गया टेक्स्ट सही रहे।

## GPU त्वरण

बिना कुछ किए सब कुछ CPU पर चलता है। NVIDIA ग्राफ़िक्स कार्ड के लिए:

1. *सेटिंग्स → GPU त्वरण → GPU पैकेज डाउनलोड करें*। Transkriptor PyPI से NVIDIA की cuBLAS 12 और cuDNN 9 डाउनलोड करता है (एक बार, लगभग 1.3 GB; Linux पर केवल cuBLAS, लगभग 0.6 GB) और SHA-256 से जाँचता है।
2. फिर वह GPU को अलग प्रोसेस में जाँचता है और “स्थिति: तैयार – …” दिखाता है।
3. *प्रोसेसर: स्वचालित* पर इसके बाद GPU का उपयोग होता है।

नया NVIDIA ड्राइवर ज़रूरी है। GPU में समस्या होने पर CPU काम सँभालता है और लॉग में इसकी सूचना रहती है।

## फ़ोन से रिमोट कंट्रोल

Android ऐप [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) वॉइस रिकॉर्डर, गैलरी या WhatsApp की रिकॉर्डिंग PC पर भेजता है, ट्रांसक्रिप्शन को नियंत्रित करता है और तैयार
टेक्स्ट दिखाता है। घर पर कनेक्शन सीधे वाई-फ़ाई से, बाहर Tailscale से होता है, बिना पोर्ट फ़ॉरवर्डिंग के।

1. PC पर *सेटिंग्स → रिमोट एक्सेस (Android)* खोलें और *रिमोट एक्सेस चालू करें* पर निशान लगाएँ।
2. *Windows फ़ायरवॉल में अनुमति दें* पर क्लिक करें और Windows के प्रश्न की पुष्टि करें। Linux पर बटन का नाम *फ़ायरवॉल में अनुमति दें* है और वह तब दिखता है जब ufw या
   firewalld चालू हो।
3. *QR कोड दिखाएँ* पर क्लिक करें और ऐप में कोड स्कैन करें।

रिमोट एक्सेस शुरू में बंद रहता है, एन्क्रिप्टेड है और केवल जोड़े गए डिवाइस के लिए है। विवरण (अंग्रेज़ी): [docs/REMOTE-ACCESS.md](docs/REMOTE-ACCESS.md)।

## गोपनीयता

- ऑडियो, वीडियो और टेक्स्ट केवल आपके कंप्यूटर पर संसाधित होते हैं।
- Transkriptor केवल मॉडल (`huggingface.co`) और आपके कहने पर GPU पैकेज (`pypi.org`) डाउनलोड करने के लिए इंटरनेट से जुड़ता है। लाइब्रेरी की टेलीमेट्री बंद है।
- कोई लॉग फ़ाइल नहीं लिखी जाती; लॉग केवल विंडो में होता है।
- सेटिंग्स `%APPDATA%\Transkriptor` (Linux पर `~/.config/transkriptor`) में, तथा मॉडल, GPU पैकेज और रिमोट एक्सेस का डेटा `%LOCALAPPDATA%\Transkriptor` (Linux पर
  `~/.local/share/transkriptor`) में सहेजे जाते हैं।
- PDF मेटाडेटा में शीर्षक और प्रोग्राम का नाम होता है, उपयोगकर्ता का नाम नहीं।

## तकनीक

```mermaid
flowchart LR
    A["ऑडियो / वीडियो"] --> B["PyAV + FFmpeg<br/>16 kHz मोनो"]
    B --> C["Silero VAD<br/>बोले गए अंश"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["वक्ता पहचान<br/>pyannote + WeSpeaker<br/>sherpa-onnx"]
    D --> F["शब्द ↔ वक्ता<br/>मिलान"]
    E --> F
    F --> G["TXT · PDF"]
```

| भाग | कार्यान्वयन |
|---|---|
| इंटरफ़ेस | Qt 6 (PySide6), Windows 11 की मूल शैली, Linux पर X11 और Wayland, बिना रीस्टार्ट के भाषा बदलना |
| प्रोसेस | ट्रांसक्रिप्शन अलग प्रोसेस में चलता है; संदेश JSON पंक्तियों में; रोकने पर प्रोसेस ठहरता है, रद्द करने पर समाप्त होता है |
| ऑडियो पढ़ना | PyAV, साथ में FFmpeg का अपना हल्का बिल्ड; ख़राब पैकेट छोड़ दिए जाते हैं |
| वाक् पहचान | faster-whisper 1.2 / CTranslate2 4.9, GPU पर बैच में गणना |
| वक्ता पहचान | sherpa-onnx 2.0, pyannote segmentation-3.0 और WeSpeaker ResNet34-LM के साथ, शब्द-दर-शब्द मिलान |
| रिमोट एक्सेस | Python की मानक लाइब्रेरी पर आधारित HTTPS सर्वर, पिन किया गया सर्टिफ़िकेट, QR कोड से जोड़ना |
| Windows इंस्टॉलर | एम्बेडेड Python 3.12, छोटा C लॉन्चर, NSIS; Linux पर क्रॉस-बिल्ड |
| Linux पैकेज | स्वतंत्र Python 3.12, एक ही फ़ाइलों से AppImage और .deb, glibc 2.34 वाले कंटेनर में बनाए गए |

विस्तार से (जर्मन): [docs/TECHNIK.md](docs/TECHNIK.md)।

## सोर्स कोड से बिल्ड करना

**Windows पर चलाना** (Python 3.12, 64-बिट):

```bat
install.bat     :: .venv बनाता है और requirements.txt इंस्टॉल करता है
start.bat       :: प्रोग्राम शुरू करता है
```

**Linux पर चलाना** (Python 3.12 या नया):

```bash
./install.sh    # .venv बनाता है और requirements.txt इंस्टॉल करता है
./start.sh      # प्रोग्राम शुरू करता है
```

**Windows इंस्टॉलर बनाना** Linux पर, जैसे Ubuntu 24.04:

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip git make nasm
pip install huggingface-hub pefile
installer/build_windows.sh       # -> dist/Transkriptor-v3.0.0-Setup.exe
python tools/check_windows_bundle.py build/windows/stage
```

**Linux पैकेज बनाना** (केवल Docker या Podman चाहिए):

```bash
installer/build_linux.sh         # -> dist/*.AppImage और dist/*.deb
```

पहली बार हर बिल्ड में FFmpeg भी कंपाइल होता है (दो कोर पर लगभग 10 मिनट)।

**परीक्षण** Linux पर, बिना डिस्प्ले के:

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia        # कृत्रिम आवाज़ें: mp3, aac, mp4, mkv, webm
python tools/gui_smoke_test.py testmedia tiny    # असली ट्रांसक्रिप्शन के साथ इंटरफ़ेस
python tools/remote_test.py                      # बाहर से रिमोट एक्सेस
python tools/linux_test.py transkriptor testmedia  # इंस्टॉल किया हुआ Linux पैकेज
```

## प्रोजेक्ट की संरचना

```text
src/transkriptor/        प्रोग्राम
  app.py                 मुख्य विंडो, सेटिंग्स, पहली शुरुआत
  runner.py              कतार, वर्कर प्रोसेस को शुरू करना, रोकना, रद्द करना
  worker.py              वर्कर प्रोसेस
  engine.py              ऑडियो पढ़ना, Whisper, वक्ता पहचान
  export.py              TXT और PDF
  gpu.py                 GPU पैकेज और GPU जाँच
  i18n.py                11 भाषाओं के टेक्स्ट
  linux.py               Linux: शुरुआत, फ़ॉन्ट, ऐप्लिकेशन मेनू
  remote/                रिमोट एक्सेस: HTTPS सर्वर, जोड़ना, इनबॉक्स, Windows और Linux सेटिंग्स
installer/               Windows बिल्ड, FFmpeg बिल्ड, NSIS स्क्रिप्ट, लॉन्चर
  linux/                 Linux बिल्ड: कंटेनर, AppImage, .deb
tools/                   परीक्षण, स्क्रीनशॉट, परीक्षण रिकॉर्डिंग
docs/                    तकनीकी विवरण, रिमोट एक्सेस, चित्र
licenses/                शामिल लाइब्रेरी के लाइसेंस
```

## लाइसेंस और थर्ड-पार्टी घटक

Transkriptor [MIT लाइसेंस](LICENSE) के तहत मुक्त सॉफ़्टवेयर है। मॉडल, Qt, FFmpeg, NVIDIA लाइब्रेरी और अन्य घटकों के अपने लाइसेंस लागू रहते हैं, देखें
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)। शामिल FFmpeg एक LGPL बिल्ड है, बिना GPL हिस्सों के; उसका सोर्स कोड रिलीज़ के साथ दिया गया है। बदलाव: [CHANGELOG.md](CHANGELOG.md)।

## ज्ञात सीमाएँ

- लक्ज़मबर्गिश अब भी जर्मन, फ़्रेंच और अंग्रेज़ी से कठिन है। जिन रिकॉर्डिंग में भाषा बदलती है, उनमें ZLS मॉडल टेक्स्ट को लक्ज़मबर्गिश की ओर ले जाता है।
- वक्ता पहचान एक अनुमान है। एक साथ बोलना, छोटी टिप्पणियाँ या मिलती-जुलती आवाज़ें ग़लत वक्ता को दी जा सकती हैं; वक्ताओं की संख्या तय करने से मदद मिलती है।
- रिकॉर्डिंग के अंत में सन्नाटा होने पर Whisper कभी-कभी कोई वाक्य गढ़ लेता है (“धन्यवाद।”)।
- इंटरफ़ेस के अनुवाद AI से बने हैं। सुधारों का स्वागत है (`src/transkriptor/i18n.py`)।
- Windows 10 पर परीक्षण नहीं हुआ है।
- Linux: GPU त्वरण को अभी NVIDIA कार्ड पर आज़माया नहीं गया है। अंतर्निहित GPU जाँच तय करती है; वह असफल हो तो CPU काम करता है।
- Linux: GNOME में सूचना क्षेत्र का आइकन केवल *AppIndicator* एक्सटेंशन के साथ दिखता है (Ubuntu में शामिल है)।
