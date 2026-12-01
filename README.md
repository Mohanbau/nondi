# Nondi: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2.6.1-green.svg)](https://www.pygame.org/)
[![Culture](https://img.shields.io/badge/Tamil%20Heritage-Nondi%20(நொண்டி)-gold.svg)]()
[![Offline](https://img.shields.io/badge/Offline-100%25%20Standalone-brightgreen.svg)]()

A high-fidelity 2D digital recreation of **Nondi (நொண்டி)**, the cherished traditional Tamil outdoor game of hopscotch played in village streets and temple courtyards. Built natively using **Python** and **Pygame**, the game preserves the authentic rules of single-leg hopping, chalk-drawn numbered grid traversal, stone toss physics, straddle landings, and cultural heritage.

---

## 🏛️ Cultural Background & Authenticity

Traditional games like Nondi are a cornerstone of South Indian folk culture. Drawn with rice flour chalk (*kolam*) on temple courtyards or red mud streets, Nondi develops agility, single-leg balance, and tactical precision.

### Key Traditional Elements Implemented
1. **The 8-Box Kolam Grid**:
   - **Boxes 1, 2, 5**: Single boxes requiring single-leg hopping (*Nondi*).
   - **Boxes 3 & 4, 6 & 7**: Double adjacent boxes requiring a two-footed straddle split landing (*Irattakkal*).
   - **Box 8 (Malai / மலை)**: The semicircular peak safe-haven where players may rest on both feet and turn 180 degrees.
2. **The Stone (*Kattakoi* / சில்லு)**:
   - A flat river stone is tossed sequentially into target boxes (Round 1 into Box 1, Round 2 into Box 2, up to Round 8).
   - Players must never step into the box that contains the stone!
   - On the return trip, the player must balance on one leg in the adjacent box, retrieve the stone, and hop home cleanly.
3. **Fouls (*Out* / அவுட்)**:
   - **Line Touch (*Kodu Midhi*)**: Stepping on any chalk boundary or tossing the stone onto the border.
   - **Stone Box Step**: Stepping into the box holding the stone.
   - **Balance Loss**: Landing two feet inside a single-leg box.
   - **Out of Bounds**: Stone landing outside the grid.
4. **House Ownership (*Veedu* / வீடு)**:
   - Conquering rounds unlocks private house claims that grant permanent safe rests.

---

## 🎮 Game Flow (One Round)

```
Start Game → Select Game Mode (Single Player vs AI / Two Players)
    ↓
Generate Nondi Grid & Display Heritage Courtyard
    ↓
Toss / Place Stone (Aim angle & charging power meter)
    ↓
Validate Stone Landing (Clean Toss vs Line Foul / Out of Bounds)
    ↓
Perform Single-Leg Hops (Forward traversal skipping stone box)
    ↓
Reach Malai (Box 8 Rest) → Execute 180° Turn
    ↓
Return Journey → Single-Leg Balance → Retrieve Stone (Kattakoi)
    ↓
Cross Home Line → Calculate Score & Bonuses
    ↓
Opponent Turn (Rule-Based AI or Second Player)
    ↓
Repeat for Rounds 1 through 8 → Crown Champion on Final Podium
```

---

## 🛠️ Architecture & Modular Structure

The project strictly follows clean modular separation:

| Module | File | Responsibility |
|---|---|---|
| **Configuration** | [`config.py`](config.py) | Central repository for screen resolution, color palette, scoring values, grid geometry, and AI settings. |
| **Grid Generation** | [`grid.py`](grid.py) | Dynamic 2D Nondi board layout, chalk borders, pulli kolam corner dots, Tamil numerals (௧-௮), and boundary collision. |
| **Stone Toss** | [`stone_toss.py`](stone_toss.py) | Aim oscillation, power charging, parabolic 3D flight trajectory, and landing validation. |
| **Hop Validation** | [`hop_validation.py`](hop_validation.py) | Rule checker enforcing single-leg hops, straddles, stone avoidance, line touches, and fouls. |
| **Player Movement** | [`movement.py`](movement.py) | Avatar animation, vertical hop arcs, straddle poses, facing direction, and stone pickup. |
| **Scoring** | [`scoring.py`](scoring.py) | Point calculations, fouls tracking (3 strikes), round progression, and house claims. |
| **AI Opponent** | [`ai_opponent.py`](ai_opponent.py) | Rule-based AI with 3 difficulty scales (Muthu, Selvi, Velu) using physics heuristics and error variance. |
| **Audio Manager** | [`audio_manager.py`](audio_manager.py) | Synthesized 16-bit WAV audio (foot thuds, clacks, temple bell chime, victory fanfare) & voice clips. |
| **Asset Manager** | [`asset_generator.py`](asset_generator.py) | AI-generated village artwork, festive banner, and procedural fallbacks. |
| **UI Components** | [`ui.py`](ui.py) | Temple-aesthetic buttons, HUD cards, power meters, and notification toasts. |
| **Screens** | [`screens/`](screens/) | `main_menu.py`, `game_screen.py`, `scoreboard_screen.py`, `final_score_screen.py`. |
| **Main Loop** | [`main.py`](main.py) | State machine coordinating screen transitions, input events, and headless test runners. |

---

## ⚙️ Sensible Defaults Chosen (in [`config.py`](config.py))

Where rules and technical parameters vary across regions, the following sensible defaults were chosen:

- **Window Resolution**: `1024 x 768` pixels (crisp 4:3 ratio with centered courtyard board and right-hand action HUD).
- **Target Frame Rate**: `60 FPS`.
- **Grid Layout**: 8-cell layout with vertical progression:
  - Box 1 (Center Single), Box 2 (Center Single), Boxes 3 & 4 (Double Straddle Left & Right), Box 5 (Center Single), Boxes 6 & 7 (Double Straddle Left & Right), Box 8 (Malai Semicircle Rest Zone).
- **Scoring System**:
  - Clean Stone Toss: `+50 pts`
  - Bullseye Center Bonus: `+25 pts`
  - Successful Single-Leg Hop: `+10 pts`
  - Clean Straddle Landing: `+15 pts`
  - Single-Leg Stone Pickup: `+40 pts`
  - Round Completion: `+100 pts`
  - House Claim (*Veedu*): `+300 pts`
  - Line Touch Foul: `-20 pts`
  - Stone Box Step Foul: `-30 pts`
  - Wrong Toss Foul: `-15 pts`
  - Balance Loss Foul: `-25 pts`
  - Turn Forfeit: `3 fouls` in a single turn hands turn to opponent.
- **AI Difficulties**:
  - **Easy (Muthu - முத்து)**: 65% toss accuracy, 0.55s hop delay, higher foul risk.
  - **Medium (Selvi - செல்வி)**: 85% toss accuracy, 0.40s hop delay, balanced.
  - **Hard (Velu - வேலு)**: 96% toss accuracy, 0.28s hop delay, champion precision.
- **Controls**:
  - **Keyboard**:
    - `[SPACE]`: Charge/Throw Stone, Hop Next, or Select
    - `[T]`: Turn Around 180° at Malai (Box 8)
    - `[P]`: Pick Up Stone on One Leg
    - `[ESC]`: Return to Menu
  - **Mouse**: Fully playable via interactive on-screen buttons (`THROW STONE`, `HOP NEXT`, `TURN AROUND`, `PICK UP STONE`, `NEXT TURN`).

---

## 🚀 How to Run the Game

### Prerequisites
- Python 3.10+ (tested on Python 3.12)
- Pygame (`pip install pygame`)

### Run the Game (Offline)
Launch the full interactive game:
```bash
python main.py
```

### Run the Smoke Test Suite
Run the built-in headless smoke test verifying all 9 core features and screen flows:
```bash
python main.py --test
```

### Run Comprehensive Multi-Step Gameplay Simulation
Run the full round simulation, foul checks, and AI battle tests:
```bash
python test_gameplay.py
```

---

## 🖼️ AI-Generated & Offline Assets

- **Courtyard Background**: `assets/images/village_bg.jpg` (Generates authentic South Indian village courtyard with temple gopuram, sacred banyan tree, and earthen ground).
- **Festival Title Banner**: `assets/images/menu_banner.jpg` (Features temple entrance, mango leaf toranam, marigold flowers, and traditional Tamil children playing).
- **Android Launcher Icon**: `assets/images/icon.png` (512×512 app icon for Android builds).
- **Sound Effects**: Synthesized natively on first run into `assets/audio/` (No external audio files required, fully 100% offline).
- If you have your own ElevenLabs audio narrations or custom artwork, simply place them into `assets/audio/` or `assets/images/` and the game will automatically utilize them.

---

## 📱 Building the Android APK

The Python/Pygame app includes responsive aspect-preserving scaling, touch-coordinate mapping, Android Back button support, [`buildozer.spec`](buildozer.spec), and an automated GitHub Actions workflow ([`.github/workflows/build_apk.yml`](.github/workflows/build_apk.yml)).

### Option 1: Automatic Cloud Build via GitHub Actions (Recommended)
1. Push this folder to a GitHub repository (`main` or `master` branch):
   ```powershell
   cd "C:\nondi game"
   git init
   git add .
   git commit -m "Add Nondi game and Android APK build setup"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. Open your repository on GitHub → **Actions** tab → **Build Android APK** (you can also trigger it manually with **Run workflow**).
3. Once the workflow finishes, download the **`nondi-android-apk`** artifact from the workflow summary and install the `.apk` file on your Android device.

### Option 2: Local Build via WSL2 (Ubuntu on Windows)
If you prefer building locally on Windows:
1. Install WSL2 (`wsl --install` in an Administrator PowerShell, then reboot).
2. Inside Ubuntu WSL2, navigate to `/mnt/c/nondi game`, install `buildozer` and Android dependencies, and run:
   ```bash
   buildozer -v android debug
   ```
   The generated `.apk` will be placed in `bin/`.
