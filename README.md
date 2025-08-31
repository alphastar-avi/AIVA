# 3D Avatar Lip-Sync Project

A real-time 3D avatar lip-sync system that converts text to speech and animates a 3D model with synchronized mouth movements.

## Features

- **Text-to-Speech**: Converts text input to natural-sounding speech using Google TTS
- **Lip-Sync Animation**: Generates precise mouth animation data using Rhubarb Lip Sync
- **3D Avatar Rendering**: Displays a 3D avatar using Three.js with real-time animation
- **Real-time Processing**: Generates speech and animation data on-demand

## Project Structure

```
3d_ava/
├── app.py              # Flask backend server
├── index.html          # Frontend with 3D avatar
├── requirements.txt    # Python dependencies
├── rhubarb            # Rhubarb Lip Sync executable
├── venv/              # Python virtual environment
└── README.md          # This file
```

## Prerequisites

- **Python 3.6+** with pip
- **ffmpeg** (for audio conversion)
- **Rhubarb Lip Sync** (included in project)
- **Modern web browser** (Chrome, Firefox, Safari, Edge)

## Setup Instructions

### 1. Install Python Dependencies

```bash
# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows

# Install required packages
pip install -r requirements.txt
```

### 2. Verify External Tools

The project requires:
- **ffmpeg**: Should be available in your system PATH
- **Rhubarb**: Already included in the project directory

### 3. Start the Backend Server

```bash
# Activate virtual environment
source venv/bin/activate

# Start the Flask server
python app.py
```

The server will start on `http://127.0.0.1:5001`

### 4. Open the Frontend

Open `index.html` in your web browser. The page will:
1. Load a 3D avatar from Ready Player Me
2. Display controls for text input and speech generation
3. Animate the avatar's mouth based on the generated speech

## Usage

1. **Enter Text**: Type or paste text into the input field
2. **Click Speak**: The system will generate speech and lip-sync data
3. **Watch Animation**: The 3D avatar will speak with synchronized mouth movements

## API Endpoints

- `GET /health` - Health check and system status
- `POST /generate-speech` - Generate speech and lip-sync data from text

## Troubleshooting

### Common Issues

1. **Port 5000 in use**: The system automatically uses port 5001 to avoid conflicts
2. **Audio not playing**: Ensure your browser allows audio playback
3. **Avatar not loading**: Check internet connection (avatar loads from external source)
4. **Speech generation fails**: Verify ffmpeg and rhubarb are properly installed

### Error Messages

- **"Rhubarb executable not found"**: Ensure the rhubarb file is in the project directory
- **"ffmpeg not found"**: Install ffmpeg and add it to your system PATH
- **"Audio not supported"**: Try a different browser or check audio permissions

## Technical Details

### Backend (Python/Flask)
- **gTTS**: Google Text-to-Speech for audio generation
- **ffmpeg**: Audio format conversion (MP3 → WAV)
- **Rhubarb Lip Sync**: Phoneme analysis and viseme generation
- **Flask**: Web server and API endpoints

### Frontend (HTML/JavaScript)
- **Three.js**: 3D graphics and rendering
- **Web Audio API**: Audio playback and synchronization
- **GLTF Loader**: 3D model loading and animation

### Audio Processing Pipeline
1. Text → gTTS → MP3
2. MP3 → ffmpeg → WAV
3. WAV → Rhubarb → Viseme JSON
4. Audio + Visemes → Frontend → 3D Animation

## Development

To modify the project:

- **Backend**: Edit `app.py` for server-side changes
- **Frontend**: Edit `index.html` for UI and 3D rendering changes
- **Dependencies**: Update `requirements.txt` for Python packages

## License

This project is for educational and demonstration purposes.

## Credits

- **Rhubarb Lip Sync**: Daniel S. Wolf
- **Three.js**: Three.js contributors
- **gTTS**: Google Text-to-Speech
- **Ready Player Me**: 3D avatar models
