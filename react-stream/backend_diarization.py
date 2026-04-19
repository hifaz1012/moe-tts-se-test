from flask import Flask
from flask_socketio import SocketIO, emit
import os
import time
import azure.cognitiveservices.speech as speechsdk

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

AZURE_SPEECH_KEY = 'dc24f893fece4b3eb3e2ce390bf8b74a'
AZURE_SERVICE_REGION = 'eastasia'

speech_config = speechsdk.SpeechConfig(subscription=AZURE_SPEECH_KEY, region=AZURE_SERVICE_REGION)
speech_config.speech_recognition_language="en-US"

#compressed_format = speechsdk.audio.AudioStreamFormat(compressed_stream_format=speechsdk.AudioStreamContainerFormat.MP3)

channels = 1
bits_per_sample = 16
samples_per_second = 16000

    # Create audio configuration using the push stream
wave_format = speechsdk.audio.AudioStreamFormat(samples_per_second, bits_per_sample, channels)
audio_input_stream = speechsdk.audio.PushAudioInputStream(stream_format=wave_format)
audio_config = speechsdk.audio.AudioConfig(stream=audio_input_stream)

auto_detect_source_language_config = speechsdk.AutoDetectSourceLanguageConfig(languages=["en-US", "hi-IN"])
conversation_transcriber = speechsdk.transcription.ConversationTranscriber(speech_config=speech_config, 
                                                                           audio_config=audio_config, 
                                                                           auto_detect_source_language_config=auto_detect_source_language_config)
 
def conversation_transcriber_recognition_canceled_cb(evt: speechsdk.SessionEventArgs):
    print('Canceled event')

def conversation_transcriber_session_stopped_cb(evt: speechsdk.SessionEventArgs):
    print('SessionStopped event')

def conversation_transcriber_transcribed_cb(evt: speechsdk.SpeechRecognitionEventArgs):
    print('TRANSCRIBED:')
    if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
        print('\tText={}'.format(evt.result.text))
        print('\tSpeaker ID={}'.format(evt.result.speaker_id))
    elif evt.result.reason == speechsdk.ResultReason.NoMatch:
        print('\tNOMATCH: Speech could not be TRANSCRIBED: {}'.format(evt.result.no_match_details))

def conversation_transcriber_session_started_cb(evt: speechsdk.SessionEventArgs):
    print('SessionStarted event')



 
#speech_recognizer.recognized.connect(handle_transcription_result)
# Connect callbacks to the events fired by the conversation transcriber
conversation_transcriber.transcribed.connect(conversation_transcriber_transcribed_cb)
conversation_transcriber.session_started.connect(conversation_transcriber_session_started_cb)
conversation_transcriber.session_stopped.connect(conversation_transcriber_session_stopped_cb)
conversation_transcriber.canceled.connect(conversation_transcriber_recognition_canceled_cb)

transcribing_stop = False

def stop_cb(evt: speechsdk.SessionEventArgs):
    #"""callback that signals to stop continuous recognition upon receiving an event `evt`"""
    print('CLOSING on {}'.format(evt))
    transcribing_stop = True

# # stop transcribing on either session stopped or canceled events
conversation_transcriber.session_stopped.connect(stop_cb)
conversation_transcriber.canceled.connect(stop_cb)




# # Waits for completion.
# while not transcribing_stop:
#     time.sleep(.5)

# conversation_transcriber.stop_transcribing_async()

conversation_transcriber.start_transcribing_async()

UPLOAD_FOLDER ="./uploads"


@socketio.on('audio_data')
def handle_audio_data(audio_data):
    print("Received audio data")
    if audio_data:
        try:
            print(f"Received audio data: {audio_data[:10].hex()}")

            filename = 'recorded_audio.wav'
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            with open(file_path, 'ab') as audio_file:
                audio_file.write(audio_data)
 
            audio_input_stream.write(audio_data)

            #Close the push stream
            audio_input_stream.close()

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