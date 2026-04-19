from flask import Flask
from flask_socketio import SocketIO, emit
import os
import time
import azure.cognitiveservices.speech as speechsdk

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

AZURE_SPEECH_KEY = 'dc24f893fece4b3eb3e2ce390bf8b74a'
AZURE_SERVICE_REGION = 'eastasia'

auto_detect_source_language_config = speechsdk.AutoDetectSourceLanguageConfig(languages=["en-US", "hi-IN"])

speech_config = speechsdk.SpeechConfig(subscription=AZURE_SPEECH_KEY, region=AZURE_SERVICE_REGION)
speech_config.speech_recognition_language="en-US"

#compressed_format = speechsdk.audio.AudioStreamFormat(compressed_stream_format=speechsdk.AudioStreamContainerFormat.MP3)
audio_input_stream = speechsdk.audio.PushAudioInputStream()
audio_config = speechsdk.audio.AudioConfig(stream=audio_input_stream)
speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config, auto_detect_source_language_config=auto_detect_source_language_config)
 
def handle_transcription_result(event_args):
    print("Recognized:")
    transcription = event_args.result.text
    print(f'Transcription: {transcription}')
    #socketio.emit('transcription_result', {'text': transcription})

def handle_transcription_result_recognizing(event_args):
    print("Recognizing:")
    transcription = event_args.result.text
    print(f'Transcription: {transcription}')
 
def handle_session_stopped(event_args):
    print("Recognition session stopped")

def handle_session_started(event_args):
    print("Recognition session start")
 
#speech_recognizer.recognized.connect(handle_transcription_result)
speech_recognizer.recognizing.connect(handle_transcription_result_recognizing)
speech_recognizer.recognized.connect(handle_transcription_result)
speech_recognizer.session_started.connect(handle_session_started)
speech_recognizer.session_stopped.connect(handle_session_stopped)
speech_recognizer.start_continuous_recognition()

UPLOAD_FOLDER ="./uploads"

@socketio.on('audio_data')
def handle_audio_data(audio_data):
    print("Received audio data")
    if audio_data:
        try:
            print(f"Received audio data: {audio_data[:10].hex()}")

            # filename = 'recorded_audio.wav'
            # file_path = os.path.join(UPLOAD_FOLDER, filename)
            # with open(file_path, 'ab') as audio_file:
            #     audio_file.write(audio_data)
 
            audio_input_stream.write(audio_data)
            # # Close the push stream
            #audio_input_stream.close()

            # # Keep the application alive while the recognition is running
            # import time
            # time.sleep(.5)
 
        except Exception as e:
            app.logger.error(f"Error handling audio data: {e}")
    else:
        app.logger.error("Received empty audio data")


if __name__ == '__main__':
    print("Starting server")
    socketio.run(app, host="localhost", port=5000)