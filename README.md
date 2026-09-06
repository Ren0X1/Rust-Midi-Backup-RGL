# 🎹 RNX Instruments Tool — Rust MIDI Backup

> A curated backup of MIDI tracks for the **instruments** folder in [Rust](https://rust.facepunch.com/), plus a neon terminal toolkit to browse them with the arrow keys, simplify them for a single instrument, and keep everything versioned on GitHub.

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white) ![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D4?style=flat-square&logo=windows&logoColor=white) ![Rust](https://img.shields.io/badge/Rust-instruments-CD412B?style=flat-square&logo=steam&logoColor=white) ![MIDI](https://img.shields.io/badge/MIDI-pure%20Python-8A2BE2?style=flat-square&logo=midi&logoColor=white) ![Git](https://img.shields.io/badge/Git-auto%20sync-F05032?style=flat-square&logo=git&logoColor=white) ![License](https://img.shields.io/badge/license-personal%20backup-lightgrey?style=flat-square)

---

## 🚀 Quick start

1. ⬇️ Download the latest ZIP from the [**Releases**](../../releases) page.
2. 📂 Extract it into your Rust instruments folder:
   ```
   Steam\steamapps\common\Rust\instruments
   ```
3. 🎮 In game, open the console (`F1`) and play a track:
   ```
   instruments.playrecording asereje
   ```

> 💡 If the file name has spaces, wrap it in quotes:
> `instruments.playrecording "hotel california"`
>
> 📁 Subfolders use **forward slashes**:
> `instruments.playrecording "Simplificados/asereje"`
>
> ⚠️ Tracks live in `Simplificados/` and `Legacy/`. If Rust cannot find one from
> a subfolder, copy that file into the **root** of `instruments` and play it by
> its plain name. The browser copies both forms so you can try the path first.

---

## ⚙️ Requirements

**There are no pip packages to install.** Everything is written against the
Python standard library — the MIDI parser and writer are built from scratch in
`simplificar_midi.py`, so there is no `requirements.txt` and nothing to
`pip install`.

You only need two programs on the machine:

| Program | Needed for | Check |
|---|---|---|
| 🐍 **Python 3.8+** | the browser and the simplifier | `python --version` |
| 🌱 **Git** | only for uploading to GitHub | `git --version` |

### 📦 One-line install (Windows 10/11)

Open **PowerShell** and paste:

```powershell
winget install -e --id Python.Python.3.13; winget install -e --id Git.Git
```

Then **close and reopen** the terminal so the new `PATH` is picked up.

> 💡 `winget` ships with Windows 11 and with Windows 10 21H2+. If it is missing,
> install *App Installer* from the Microsoft Store, or grab the installers by
> hand from [python.org](https://www.python.org/downloads/) (tick **Add Python
> to PATH**) and [git-scm.com](https://git-scm.com/download/win).

If you only want to play the tracks and never upload anything, Python alone is
enough — you can skip Git.

---

## 📁 What is in here

| Folder / file | What it is |
|---|---|
| `Simplificados/` | 🎯 Single-instrument versions — one note at a time, melody only |
| `Legacy/` | 🗄️ The original files: full arrangements (`.mid`) and in-game recordings (`.rec`) |
| `RustMidi.bat` | 🧭 **RNX Instruments Tool** — the browser (double click) |
| `Subir_cambios.bat` | ☁️ Two-click upload of the current state to GitHub |
| `simplificar_midi.py` | 🛠️ The MIDI simplifier engine |
| `rust_explorer.py` | 🛠️ The browser engine |
| `git_sync.py` | 🛠️ The versioning / upload engine |
| `rust_lang.py` | 🌍 English / Spanish strings for the whole toolkit |
| `rust_ui.py` | 🎨 Neon palette, arrow-key input and banner rendering |

> ⚠️ The large third-party instrument packs (`Piano (Main folder)`, `Drums`, `Guitar`, …) are **intentionally excluded** from this repository — roughly 90.000 files and 2 GB. They live in `.gitignore`.

---

## 🎯 The `Simplificados` folder

Rust instruments are played **one note at a time**. A normal MIDI is full of chords, bass lines, pads and drums, so it comes out as mush.

Every track in `Simplificados/` has been reduced to a **single playable melodic line**:

- 🥁 Drums removed (channel 10)
- 🎼 The most melodic track is picked automatically (coverage, register, how monophonic it is, and the track name)
- 🔝 Within it, the **top voice wins** — the highest note sounding at each moment
- 🎹 Chords collapse to one note; overlaps are cut so nothing ever plays at the same time
- ⚡ Ornaments faster than ~75 ms are thinned out so the line stays playable
- 📐 Everything is folded into **C3–C6**, the comfortable range of a single instrument
- 🎚️ Tempo and time signature are preserved exactly

### 🔬 Dense sources

Some files are automatic audio-to-MIDI transcriptions with **50+ note attacks per second** and hundreds of spurious harmonics. Those are detected automatically and get a different treatment: weak and ultra-short notes are dropped as artifacts, then the melody is traced with dynamic programming that rewards high, loud, sustained notes and **penalises big leaps**, so the tune stays recognisable instead of jumping between registers.

---

## 🧭 The browser — `RustMidi.bat`

Double click it. A neon terminal UI opens and you move around with the **arrow
keys** — no typing numbers.

```
  ==========================================================================
  |  ____  _   _ __  __
  | |  _ \| \ | |\ \/ /   INSTRUMENTS TOOL
  | | |_) |  \| | \  /    v1.0   ::   RNX SYSTEMS
  | |  _ <| |\  | /  \
  | |_| \_\_| \_|/_/\_\
  ==========================================================================
   PATH instruments  DIRS 8  TRACKS 0  LANG ES
  ==========================================================================

    > Simplificados/                                CARPETA
      Legacy/                                       CARPETA
      Piano (Main folder)/                          CARPETA

  ==========================================================================
  [F] buscar  [T] simplificar  [B] backup  [G] github  [I] idioma
  ==========================================================================

    FLECHAS moverse   ENTER abrir   IZQUIERDA volver   ESC salir
```

The selected row is highlighted in magenta. `Simplificados` and `Legacy` are
always pinned to the top, ahead of the big third-party packs, and loose files
in the root (scripts, docs) are hidden — only folders and playable tracks show.

| Key | Action |
|---|---|
| ↑ ↓ | 🔼 Move through the list |
| → / `ENTER` | 📂 Enter a folder / 📄 open a track |
| ← / `Backspace` | ↩️ Go back (keeps your place in the parent folder) |
| `PgUp` `PgDn` `Home` `End` | ⏩ Jump around long lists |
| `F` | 🔎 Search by name across the whole tree |
| `T` | 🎯 Simplify every `.mid` in the current folder |
| `B` | 💾 Full backup of `instruments` to your Desktop |
| `G` | ☁️ Upload the current state to GitHub |
| `I` | 🌍 Switch language — **English / Español** |
| `ESC` / `Q` | 🚪 Quit |

🌍 The first run asks for a language and remembers it; the upload tool follows
the same choice.

### 📄 When you open a track

The file view shows folder, size and type, the ready-to-paste Rust command, and
an arrow-navigable action list:

| Action | `.mid` | `.rec` |
|---|:---:|:---:|
| 📋 Copy `instruments.playrecording …` | ✅ | ✅ |
| 📋 Copy it with the subfolder path | ✅ | ✅ |
| 🎯 Simplify | ✅ | ❌ marked `N/A` |
| 🗑️ Delete | ✅ | ✅ |

Names with spaces are quoted automatically, and subfolders use `/`.

---

## 💾 Backup

Option `B` copies the **entire** `instruments` folder to your Desktop as
`instruments_backup_YYYY-MM-DD_HHMMSS`, using `robocopy` so it is fast and resumable.
It is a full copy — around 2 GB — so give it a few minutes.

---

## ☁️ Versioning and releases

Double click **`Subir_cambios.bat`** and confirm. It will:

1. 🔧 Initialise the repository the first time (identity, remote, safe binary settings)
2. 📋 Stage everything that is not ignored
3. 📝 Prepend an entry to `CHANGELOG.md` with what changed
4. 🏷️ Create a version tag `vYYYY.MM.DD` (adding `.2`, `.3`… for several uploads on the same day)
5. 🚀 Push the branch and the tag

Pushing the tag fires the [workflow](.github/workflows/release.yml), which zips the
whole repository and publishes it as a **GitHub Release** with generated notes.

> 🔐 The first push asks for GitHub credentials. Use a **Personal Access Token** as the password, or run `gh auth login` beforehand.

### 📦 Why no Git LFS?

It was considered and deliberately **not** used:

- 📏 The largest file is ~1.4 MB — far below GitHub's 100 MB per-file limit.
- 🗜️ MIDI compresses to about 26 % of its size inside Git.
- 💸 LFS stores objects **uncompressed** with only 1 GB free — it would cost money and give nothing back.

Plain Git is simply the better fit here.

---

## 🛠️ Using the simplifier on its own

```bat
:: one file
python simplificar_midi.py --one "input.mid" "output.mid"

:: a whole folder (does not recurse)
python simplificar_midi.py "C:\path\to\midis" "C:\path\to\output"
```

Pure Python, no dependencies — the MIDI parser and writer are built in.

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| 🐍 *"No se encuentra Python"* | Install [Python](https://www.python.org/downloads/) and tick **Add Python to PATH** |
| 🌱 *"No se encuentra Git"* | Install [Git for Windows](https://git-scm.com/download/win) |
| 🔇 Rust does not find the track | Move the file to the **root** of `instruments`, or copy the command with the `/` path |
| 🎨 Colours show as `←[38;5;51m` | Very old console; run it from Windows Terminal or PowerShell |
| 🎼 A simplified track sounds off | Its source is probably an audio transcription — open an issue with the file name |

---

## 🙏 Credits

The instrument packs are third-party community collections and are not redistributed here.
This repository holds a personal selection plus the tooling around it.
