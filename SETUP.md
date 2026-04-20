# Setup & Installation Guide

## Prerequisites
- Python 3.11+
- Git
- Webcam (for hand gesture control)
- Windows 10/11 (or any OS with Python support)

## Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd aiproject
```

## Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Run Games

**Racing Game:**
```bash
python racing.py
```

**Battle Game:**
```bash
python game.py
```

## Troubleshooting

### Camera Not Working
```bash
# Try updating camera drivers
# Windows: Device Manager → Cameras → Right-click → Update driver

# Or use keyboard mode (fully playable)
```

### Module Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Or individual packages
pip install pygame==2.6.0
pip install opencv-python==4.13.0.92
```

### Permission Denied (Camera)
```bash
# Check camera permissions in Windows Settings
# Settings → Privacy & Security → Camera → Enable camera access
```

## Development

### Project Structure
```
aiproject/
├── racing.py          # Racing game source
├── game.py            # Battle game source
├── requirements.txt   # Python dependencies
├── README.md          # Project documentation
├── LICENSE            # MIT License
├── .gitignore         # Git ignore rules
└── SETUP.md           # This file
```

### Adding New Features
1. Create a new branch: `git checkout -b feature/your-feature`
2. Make changes
3. Test thoroughly
4. Commit: `git commit -am 'Add feature description'`
5. Push: `git push origin feature/your-feature`

### Code Style
- Follow PEP 8 guidelines
- Use descriptive variable names
- Add comments for complex logic
- Keep functions focused and small

## Git Commands for Repository Push

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Make initial commit
git commit -m "Initial commit: Hand gesture games"

# Add remote repository
git remote add origin <your-repository-url>

# Push to repository
git push -u origin main
```

## Deployment

### Create Executable (Windows)
```bash
pip install pyinstaller

# Racing game
pyinstaller --onefile --windowed racing.py

# Battle game
pyinstaller --onefile --windowed game.py
```

Executables will be in `dist/` folder.

## Performance Tuning

- **FPS**: Set to 60 (standard)
- **Resolution**: 1200x800 (adjustable in code)
- **Camera**: 320x240 (lower = faster processing)

## Debugging

Enable debug output by checking the console:
```
🔧 Initializing camera...
✅ Camera ready! (or) ⚠️ Camera not available
```

## Support

For issues, check:
1. Camera drivers updated
2. Python version (3.11+)
3. All dependencies installed
4. Sufficient disk space
5. No conflicting applications

## License

MIT License - See LICENSE file for details
