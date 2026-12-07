# The book's own sample files

Small real files for the File Formats chapter (everyday formats, JPEG, photo metadata), the macOS section of System,
Processes & macOS Tools and the OSINT chapter of Ethical Hacking. `chapters/samples.py` reads them at build time and embeds
them in the page as base64, so the page makes no network request.

All of them were made for this book by `tools/make_samples.py` and are part of it; nothing here is copied from elsewhere.
The people, the camera, the serial number and the address in the metadata are made up: "Ada Example" and "A. Example"
are placeholder names, and the GPS position is in Greenwich Park, by the Royal Observatory: a public place.

| File | What it is | Used by |
|---|---|---|
| `photo.jpg` | a drawing of a desk cropped to 160 x 160, with Exif (camera, time, serial number, GPS), XMP, and a thumbnail that still shows the uncropped desk | `exifmap` in File Formats and OSINT |
| `desk-progressive.jpg`, `desk-baseline.jpg` | the whole desk, 240 x 160, saved progressive and baseline at quality 80 | `jpegdct`, `jpegscans` |
| `chord.wav` | 0.25 s of three tones (440, 660 and 1320 Hz), 8000 Hz 16-bit mono, with a LIST INFO chunk | `fmtanat` (everyday files), the WAV exercise |
| `chord.mp3`, `sunrise.mp4`, `desk.webp` | the same sound, an 8-frame 96 x 64 video and a 96 x 64 image | `fmtanat` (everyday files) |
| `notes.tar`, `report.docx` | a two-file ustar archive and a one-paragraph Word document | `fmtanat` (everyday files) |
| `lab.api.plist`, `universal`, `hello.xar`, `app.icns` | a binary launchd plist, a two-slice universal binary (tiny i386 and arm64 stubs), a xar archive and an icon file with 16 and 32 pixel PNGs | `fmtanat` in System, Processes & macOS Tools |

To remake them: `python3 tools/make_samples.py` (needs Pillow, and `ffmpeg` with libmp3lame and libx264). The build does
not need either: it reads the committed files.
