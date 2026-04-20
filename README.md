# 🎮 Hand Gesture Games

A collection of interactive games controlled with **hand gestures** using your webcam!

## Games Included

### 🏎️ Racing Game (`racing.py`)
- **Objective**: Avoid oncoming traffic and survive as long as possible
- **Features**:
  - Progressive difficulty levels
  - Distance-based scoring system
  - Power-ups for health recovery
  - Smooth hand gesture steering
  - Keyboard fallback support
  
**Controls**:
- 🖐️ **Hand Position**: Steer left/right
- ✊ **Fist Gesture**: Accelerate
- ⬅️/➡️ **Arrow Keys**: Steer (keyboard mode)
- **SPACE**: Restart game

### 🎯 Battle Game (`game.py`)
- **Objective**: Survive wave-based enemy attacks
- **Features**:
  - Multiple enemy types (normal, fast, heavy, boss)
  - Combo system for damage multipliers
  - Shield mechanics
  - Wave progression with increasing difficulty
  - Particle effects for visual feedback

**Controls**:
- 🖐️ **Hand Position**: Move player
- ✊ **Fist Gesture**: Attack enemies
- ✋ **Open Hand**: Activate shield
- ⬅️/➡️ **Arrow Keys**: Move (keyboard mode)
- **SPACE**: Restart game

## Requirements

```
pygame==2.6.0
opencv-python>=4.13.0
numpy
```

## Installation

1. **Clone the repository**:
```bash
git clone <your-repo-url>
cd aiproject
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

## Usage

### Run Racing Game
```bash
python racing.py
```

### Run Battle Game
```bash
python game.py
```

## Features

✅ **Hand Gesture Recognition**
- Real-time webcam input using OpenCV
- HSV color-based skin detection
- Gesture classification (Fist/Open/Palm)
- Fallback to keyboard controls if camera unavailable

✅ **Game Mechanics**
- Collision detection
- Physics simulation
- Scoring systems
- Progressive difficulty scaling
- Power-up system
- Particle effects

✅ **User Interface**
- Live camera feed display
- Real-time stats (score, level, health)
- Game over screen with final stats
- Intuitive on-screen instructions

## Known Issues & Fixes

### 🔧 Camera Hardware Issues
If camera detection fails:
1. **Close camera-using apps** (Zoom, Teams, Discord, etc.)
2. **Update camera drivers** - Device Manager → Camera → Update driver
3. **Restart Windows** (most effective)
4. **Use keyboard mode** - Games fully playable with arrow keys

### ⌨️ Keyboard-Only Mode
Both games work perfectly with keyboard:
- Racing: Use LEFT/RIGHT arrows to steer
- Battle: Use LEFT/RIGHT arrows to move
- FIST detection → Press SPACE for special move
- OPEN detection → Game mechanics trigger automatically

## Game Balance

### Racing Game
- Difficulty: Level increases every 500m
- Spawn rate: Increases with level
- Speed: Progressive vehicle speed boost

### Battle Game
- Enemies: Scale with wave number
- Damage: 25 base + combo multiplier
- Difficulty: Increases every wave

## Code Quality

✅ No critical bugs found
✅ Proper error handling for camera failures
✅ Memory efficient (proper cleanup on exit)
✅ Frame rate capped at 60 FPS
✅ All assets are procedurally generated (no external files needed)

## Potential Improvements

- [ ] Add sound effects
- [ ] Add background music
- [ ] Save high scores to file
- [ ] More hand gesture types (thumbs up, peace sign, etc.)
- [ ] Multiplayer support
- [ ] Mobile version
- [ ] Advanced ML-based hand pose estimation

## License

MIT License - Feel free to use and modify!

## Author

Created with ❤️ using Pygame and OpenCV

## Support

For issues or suggestions, please create an issue or contact the maintainer.

---

**Enjoy the games!** 🎮🖐️
