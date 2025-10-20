# MetaVacuum 🧹

<div align="center">

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Arch Linux](https://img.shields.io/badge/Arch%20Linux-1793D1?logo=arch-linux&logoColor=fff)
![License](https://img.shields.io/badge/license-MIT-green.svg)

*A simple tool to strip metadata from your files*

</div>

---

<h2 align="center"><kbd>What is this?</kbd></h2>

MetaVacuum is a Python tool that strips metadata from your files. It uses ExifTool, mat2, and FFmpeg under the hood to clean things up without messing with your actual file content.

You can think of metadata as hidden info packed into almost every file you create or receive. think of stuff like photos, documents, videos, you name it. This **can** include things like GPS locations, when the file was made, what device or software was used, and much more. In short: most files are loaded with details you may not even realize could reveal personal information.

<h2 align="center"><kbd>Features</kbd></h2>

| Feature | Description |
|---------|-------------|
| 🎯 **Universal Support** | Works with images, docs, videos, audio - pretty much everything |
| 🖱️ **Easy Interface** | Just run it and follow the menus, no complicated commands |
| 📁 **Batch Processing** | Clean one file or a whole folder at once |
| 👀 **Preview Mode** | See what metadata is there without touching anything |
| 🛡️ **Safety First** | Optional backups with a simple prompt |
| 📊 **Real-time Updates** | Shows you exactly what's happening |
| 📋 **Detailed Reports** | See what metadata was stripped from each file |
| 🔧 **Auto Setup** | Checks dependencies and *shouldnt* break if something is missing |

<h2 align="center"><kbd>Supported File Types</kbd></h2>
<p align="center">
  <img src="https://media1.tenor.com/m/Oxgz9Xfc_zMAAAAd/workbook-writing.gif" width="90" alt="File Types">
</p>

| File Type   | Tool      | Common Formats / Extensions                                |
|-------------|-----------|-----------------------------------------------------------|
| **Images**  | ExifTool  | JPEG (.jpg, .jpeg, .jpe, .jfif), PNG (.png), GIF (.gif),  |
|             |           | BMP (.bmp, .dib), TIFF (.tiff, .tif), HEIC (.heic),       |
|             |           | SVG (.svg, .svgz), WebP (.webp), *and more...*            |
| **Documents** | mat2    | PDF (.pdf), Microsoft Office (.docx, .xlsx, .pptx),       |
|             |           | OpenDocument (.odt, .ods, .odp, .odg, .odc, .odf, .odi),  |
|             |           | EPUB (.epub), Text (.txt, .log, .conf, .ini, .cfg),       |
|             |           | Web (.html, .htm, .css, .xml), Archives (.zip, .tar),     |
|             |           | *and more...*                                             |
| **Videos**  | FFmpeg    | MP4 (.mp4, .m4v), AVI (.avi), MOV (.mov), MKV (.mkv),     |
|             |           | WebM (.webm), WMV (.wmv), *and more...*                   |
| **Audio**   | mat2      | MP3 (.mp3, .mp2, .mp1, .mpga), FLAC (.flac), WAV (.wav),  |
|             |           | OGG (.ogg, .opus, .spx, .oga), AIFF (.aif, .aifc, .aiff), |
|             |           | *etc, there's alot of stuff lol*                          |

> **Note**: This was built and tested on 🐧 Arch Linux. It *should* work on Windows too, but I cant be bothered to test it since I dont really use Windows ¯\\\_(ツ)\_/¯

<h2 align="center"><kbd>Quick Start</kbd></h2>

<div align="center">

### 1️⃣ Install Dependencies

MetaVacuum needs some external tools to work:

```bash
# Install required stuff:
sudo pacman -S perl-image-exiftool mat2 ffmpeg

# or via yay
yay -S perl-image-exiftool mat2 ffmpeg
```

### 2️⃣ Install Python Package

```bash
# Clone the repo
git clone https://github.com/maybescripted/MetaVacuum.git
cd MetaVacuum

# Install Python dependencies (as of writing this, its literally just colorama)
pip install -r requirements.txt
```

### 3️⃣ Running it

```bash
python metavacuum.py
```

</div>

<h2 align="center"><kbd>How to Use</kbd></h2>

<div align="center">

MetaVacuum has a super simple interactive menu:

| Option | What it does |
|--------|--------------|
| **1** | Process a single file |
| **2** | Process an entire directory |
| **3** | Just peek at metadata (dont remove anything) |
| **exit** | Quit the application |

</div>

<h2 align="center"><kbd>Contributing</kbd></h2>

<div align="center">

Want to help make MetaVacuum better? its actually pretty easy.

<table align="center">
  <tr>
    <td><strong>Step</strong></td>
    <td><strong>Description</strong></td>
  </tr>
  <tr>
    <td>1</td>
    <td>Fork this repository to your own GitHub account</td>
  </tr>
  <tr>
    <td>2</td>
    <td>Create a new branch for your feature or bugfix</td>
  </tr>
  <tr>
    <td>3</td>
    <td>Make your changes</td>
  </tr>
  <tr>
    <td>4</td>
    <td>Test thoroughly to ensure everything works (so i dont have to fix your stuff)</td>
  </tr>
  <tr>
    <td>5</td>
    <td>Submit a pull request with a clear description of your changes</td>
  </tr>
</table>

<p>
  If you have ideas, find a bug, or want to discuss improvements, feel free to open an Issue too.
</p>

<table width="100%" align="center">
  <tr>
    <td align="center" width="50%">
      <a href="https://github.com/maybescripted/metavacuum/issues" title="Open an issue">
        <img src="https://img.shields.io/badge/%F0%9F%91%89%20Create%20an%20Issue%20-%20Click%20Here-red?style=for-the-badge&logo=github&logoColor=white" alt="Issue Badge" style="margin-bottom:10px;"/>
      </a>
      <br>
      <a href="https://github.com/maybescripted/metavacuum/pulls" title="Submit a pull request">
        <img src="https://img.shields.io/badge/%F0%9F%9A%80%20Submit%20a%20Pull%20Request-blue?style=for-the-badge&logo=github" alt="Pull Request Badge" style="margin-bottom:10px;"/>
      </a>
      <br>
    </td>
    <td align="center" width="50%">
      <img src="https://media1.tenor.com/m/KsvZ1G5XL1UAAAAC/drake-computer.gif" width="265" alt="drake using computer" style="margin-bottom:10px;"/><br>
      <sub>
        <em>Open an issue, make a suggestion, etc
      </sub>
    </td>
  </tr>
</table>


</div>

<h2 align="center"><kbd>Disclaimer</kbd></h2>

<div align="center">

MetaVacuum is pretty solid so far but:

- test on sample files first
- Some metadata may be impossible to fully remove
- Use responsibly :)

</div>