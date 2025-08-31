import os
import subprocess
import json
import base64
import time
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from gtts import gTTS

# Initialize Flask app and enable CORS
app = Flask(__name__)
CORS(app)

# Simple rate limiter
request_lock = False
last_request_time = 0

# Determine the correct command for Rhubarb based on the OS
# On Windows, it's 'rhubarb.exe'. On macOS/Linux, it's './rhubarb'.
RHUBARB_EXECUTABLE = './rhubarb'
if os.name == 'nt':
    RHUBARB_EXECUTABLE = 'rhubarb.exe'

# Check if the Rhubarb executable exists
if not os.path.exists(RHUBARB_EXECUTABLE):
    print(f"ERROR: Rhubarb executable not found at '{RHUBARB_EXECUTABLE}'")
    print("Please download it from https://github.com/DanielSWolf/rhubarb-lip-sync/releases and place it in this directory.")
    # You might want to exit here in a real application
    # exit()


@app.route('/generate-speech', methods=['POST'])
def generate_speech():
    """
    API endpoint to generate speech audio and lip-sync data from text.
    Accepts a JSON payload with a "text" field.
    Returns a JSON payload with base64 encoded audio and viseme data.
    """
    global request_lock, last_request_time
    
    # Simple rate limiting - prevent concurrent requests
    current_time = time.time()
    if request_lock:
        if current_time - last_request_time < 2:  # Wait 2 seconds between requests
            return jsonify({"error": "Request in progress. Please wait a moment."}), 429
    
    request_lock = True
    last_request_time = current_time
    
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "No text provided"}), 400

        input_text = data['text']
        
        if not input_text.strip():
            return jsonify({"error": "Text cannot be empty"}), 400
        
        # Generate unique filenames to prevent conflicts
        unique_id = str(uuid.uuid4())[:8]
        temp_audio_mp3_path = f"temp_{unique_id}.mp3"
        temp_audio_wav_path = f"temp_{unique_id}.wav"
        temp_json_path = f"temp_{unique_id}.json"

        try:
            # 1. Generate speech using Google Text-to-Speech (gTTS)
            print(f"Generating speech for text: {input_text}")
            tts = gTTS(text=input_text, lang='en', tld='co.in', slow=False)
            tts.save(temp_audio_mp3_path)
            print("Speech generated successfully")

            # Verify MP3 file was created
            if not os.path.exists(temp_audio_mp3_path):
                raise Exception("MP3 file was not created successfully")

            # Convert MP3 to WAV using ffmpeg
            print("Converting MP3 to WAV...")
            ffmpeg_command = [
                "ffmpeg",
                "-i", temp_audio_mp3_path,
                temp_audio_wav_path,
                "-y"  # Overwrite output file if it exists
            ]
            result = subprocess.run(ffmpeg_command, check=True, capture_output=True, text=True)
            print("WAV conversion completed")

            # Verify WAV file was created
            if not os.path.exists(temp_audio_wav_path):
                raise Exception("WAV file was not created successfully")

            # Wait a moment to ensure file is fully written
            time.sleep(0.1)

            # 2. Run Rhubarb Lip Sync to generate viseme data
            print("Generating lip-sync data...")
            rhubarb_command = [
                RHUBARB_EXECUTABLE,
                "-f", "json",
                temp_audio_wav_path,
                "-o", temp_json_path
            ]
            result = subprocess.run(rhubarb_command, check=True, capture_output=True, text=True)
            print("Lip-sync data generated successfully")

            # Verify JSON file was created
            if not os.path.exists(temp_json_path):
                raise Exception("JSON file was not created successfully")

            # 3. Read the generated viseme JSON file
            with open(temp_json_path, 'r') as f:
                viseme_data = json.load(f)

            # 4. Read the audio file and encode it in Base64
            with open(temp_audio_wav_path, 'rb') as f:
                audio_bytes = f.read()
                audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')

            # 5. Prepare the final JSON response
            response_data = {
                "audio_base64": audio_base64,
                "visemes": viseme_data.get("mouthCues", [])
            }

            print(f"Response prepared with {len(viseme_data.get('mouthCues', []))} visemes")
            return jsonify(response_data)

        except FileNotFoundError:
            return jsonify({"error": f"Rhubarb executable not found. Please ensure '{RHUBARB_EXECUTABLE}' is in the same directory."}), 500
        except subprocess.CalledProcessError as e:
            # This will catch errors from the Rhubarb tool itself
            error_message = e.stderr or e.stdout
            print(f"Subprocess Error: {error_message}")
            return jsonify({"error": "Failed to process audio with external tools.", "details": error_message}), 500
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return jsonify({"error": "An internal server error occurred."}), 500
        finally:
            # 6. Clean up temporary files with better error handling
            for temp_file in [temp_audio_mp3_path, temp_audio_wav_path, temp_json_path]:
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                        print(f"Cleaned up: {temp_file}")
                    except Exception as e:
                        print(f"Warning: Could not remove temporary file {temp_file}: {e}")
    
    finally:
        # Always release the lock
        request_lock = False


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint to verify the server is running"""
    return jsonify({"status": "healthy", "rhubarb_available": os.path.exists(RHUBARB_EXECUTABLE)})


if __name__ == '__main__':
    print("Starting 3D Avatar Lip-Sync Server...")
    print(f"Rhubarb executable: {RHUBARB_EXECUTABLE}")
    print(f"Rhubarb available: {os.path.exists(RHUBARB_EXECUTABLE)}")
    app.run(port=5001, debug=True, host='0.0.0.0')