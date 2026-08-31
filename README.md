# 🎹 Rust MIDI Backup — RGL

> A curated backup of MIDI tracks for the **instruments** folder in [Rust](https://rust.facepunch.com/), plus a small toolkit to browse them, simplify them, and keep everything versioned on GitHub.

![Platform](https://img.shields.io/badge/platform-Windows-blue)
![Requires](https://img.shields.io/badge/requires-Python%203.8%2B-brightgreen)
![Game](https://img.shields.io/badge/game-Rust-red)
![License](https://img.shields.io/badge/license-personal%20backup-lightgrey)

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
> ⚠️ Tracks live in `Simplificados/` and `Legacy/`. If Rust cannot find a track
> from a subfolder, copy that single file into the **root** of `instruments`
> and play it by its plain name. The browser's option `2` copies the command
> with the subfolder path so you can try that first.

---

## 📁 What is in here

| Folder / file | What it is |
|---|---|
| `Simplificados/` | 🎯 Single-instrument versions — one note at a time, melody only |
| `Legacy/` | 🗄️ The original files: full arrangements (`.mid`) and in-game recordings (`.rec`) |
| `RustMidi.bat` | 🧭 File browser + toolkit (double click) |
| `Subir_cambios.bat` | ☁️ Two-click upload of the current state to GitHub |
| `simplificar_midi.py` | 🛠️ The MIDI simplifier engine |
| `rust_explorer.py` | 🛠️ The browser engine |
| `git_sync.py` | 🛠️ The versioning / upload engine |
| `rust_lang.py` | 🌍 English / Spanish strings for the whole toolkit |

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

Double click it. You get a menu to move around the whole `instruments` tree.
`Simplificados` and `Legacy` are always pinned to the top of the list, ahead of
the big third-party packs.

🌍 The first time it runs it asks for a language — **English or Español** — and
remembers it. Press `I` at any time to change it; the upload tool follows the
same choice.

```
============================================================
  RUST - INSTRUMENTOS      instruments\
============================================================

   [1]  > Simplificados
   [2]  > Legacy
   [3]  > Piano (Main folder)
   [4]    CHANGELOG.md
   [5]    README.md

  ---- pagina 1 de 1   (16 elementos) ----

  [numero] abrir          [V] volver atras         [S] pag. siguiente
  [A] pag. anterior       [F] buscar               [T] simplificar .mid de aqui
  [B] backup al Escritorio[G] subir a GitHub       [I] idioma: Espanol
  [Q] salir
```

| Key | Action |
|---|---|
| `number` | 📂 Open a folder / 📄 open a file |
| `V` | ↩️ Go back one folder |
| `S` / `A` | ⏭️ / ⏮️ Next / previous page |
| `F` | 🔎 Search by name across the whole tree |
| `T` | 🎯 Simplify every `.mid` in the current folder |
| `B` | 💾 Full backup of `instruments` to your Desktop |
| `G` | ☁️ Upload the current state to GitHub |
| `I` | 🌍 Switch language — **English / Español** |
| `Q` | 🚪 Quit |

### 📄 When you open a file

| Option | `.mid` | `.rec` |
|---|:---:|:---:|
| 1 · Copy `instruments.playrecording …` to the clipboard | ✅ | ✅ |
| 2 · Copy it with the subfolder path | ✅ | ✅ |
| 3 · Simplify | ✅ | ❌ |
| 4 · Delete | ✅ | ✅ |

The command is quoted automatically when the name contains spaces or lives in a subfolder.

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
| 🔇 Rust does not find the track | Move the file to the **root** of `instruments`, or use option 2 to copy the path |
| 🎼 A simplified track sounds off | Its source is probably an audio transcription — open an issue with the file name |

---

## 🙏 Credits

The instrument packs are third-party community collections and are not redistributed here.
This repository holds a personal selection plus the tooling around it.
