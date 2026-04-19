import azure.cognitiveservices.speech as speechsdk

# Replace with your own Azure Speech service key and region
speech_key = "dc24f893fece4b3eb3e2ce390bf8b74a"
service_region = "eastasia"

def recognize_speech_from_push_stream():
    # Create an instance of a speech config with specified subscription key and service region.
    speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=service_region)
    
    # Create a push stream
    push_stream = speechsdk.audio.PushAudioInputStream()

    # Create an audio configuration instance using the push stream
    audio_config = speechsdk.audio.AudioConfig(stream=push_stream)

    # Create a speech recognizer with the given settings
    speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

    # Subscribe to events
    speech_recognizer.recognizing.connect(recognizing_callback)
    speech_recognizer.recognized.connect(recognized_callback)
    speech_recognizer.session_started.connect(lambda evt: print("SESSION STARTED"))
    speech_recognizer.session_stopped.connect(lambda evt: print("SESSION STOPPED"))


    async def recognizing_callback(evt):
        await print(f"RECOGNIZED: '{evt.result.text}'")

    async def recognized_callback(evt):
        await print(f"RECOGNIZED: '{evt.result.text}'")

    # Start continuous speech recognition
    speech_recognizer.start_continuous_recognition()

    

    try:
        # Simulate pushing audio data into the stream
        # In a real scenario, replace this with pushing actual audio data chunks
        with open("katiesteve.wav", "rb") as audio_file:
            audio_data = audio_file.read(3200)
            while audio_data:
                push_stream.write(audio_data)
                audio_data = audio_file.read(3200)

        # Close the push stream
        #push_stream.close()

        # Keep the application alive while the recognition is running
        # import time
        # while not push_stream.is_closed:
        #     time.sleep(.5)
    finally:
        # Stop continuous recognition
        speech_recognizer.stop_continuous_recognition()

        speech_recognizer.session_stopped.disconnect_all()
        speech_recognizer.canceled.disconnect_all()
        speech_recognizer.recognized.disconnect_all()

if __name__ == "__main__":
    recognize_speech_from_push_stream()