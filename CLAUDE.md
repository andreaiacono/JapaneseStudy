# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

JapaneseStudy is a GNOME desktop application for learning Japanese characters (hiragana, katakana, and kanji). Built with Python 3, GTK 4, and Libadwaita. Uses GStreamer for audio playback of pronunciations.

## Build Commands

```bash
# Setup build directory
meson setup builddir

# Compile
meson compile -C builddir

# Install
meson install -C builddir

# Run directly during development (without installing)
python3 -m src.main
```

## Architecture

### Layer Structure

```
Application (main.py, window.py)
    ↓
Views (views/study_view.py, views/quiz_view.py)
    ↓
Services (services/data_loader.py, services/quiz_engine.py)
    ↓
Models (models/character.py, models/audio_manager.py)
    ↓
Audio Files (src/audio/)
```

### Key Components

- **main.py**: Application entry point, creates `JapaneseStudyApplication` (Adw.Application subclass)
- **window.py**: Main window with tabbed view switcher between Study and Quiz views
- **DataLoader**: Scans audio directory structure to populate Character objects. Audio filename convention:
  - Kana: `character_romaji.mp3` (e.g., `あ_a.mp3`)
  - Kanji: `character_readingtype_reading.mp3` (e.g., `一_kun_ひと.mp3`)
- **QuizEngine**: Generates quiz questions with random distractors, tracks scoring
- **AudioManager**: GStreamer-based playback for pronunciation files

### Data Model

`Character` dataclass holds:
- `character`: The Japanese character
- `character_type`: 'hiragana', 'katakana', 'kanji_n5', 'kanji_n4'
- `readings`: List of `Reading` objects with text, audio path, and type (kun/on)
- `meaning`: English meaning (kanji only)

### Audio Resources

748 MP3 files in `src/audio/` organized by type:
- `hiragana/` (46 files)
- `katakana/` (46 files)
- `kanji_n5/` (297 files - JLPT N5)
- `kanji_n4/` (359 files - JLPT N4)

## GNOME/GTK Patterns

- Uses Libadwaita (Adw) widgets for modern GNOME look
- GSettings schema defined in `data/me.andreaiacono.japanesestudy.gschema.xml`
- Desktop integration files in `data/` (desktop file, D-Bus service, metainfo)
- GResource bundling configured in `src/japanesestudy.gresource.xml`

## Application ID

`me.andreaiacono.japanesestudy`
