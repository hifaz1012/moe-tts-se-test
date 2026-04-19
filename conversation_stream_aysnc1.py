import asyncio
import websockets
import azure.cognitiveservices.speech as speechsdk

# Azure Speech SDK configuration
speech_key = "dc24f893fece4b3eb3e2ce390bf8b74a"
service_region = "eastasia"

speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=service_region)

# Create a push stream
push_stream = speechsdk.audio.PushAudioInputStream()

# Create an audio configuration instance using the push stream
audio_config = speechsdk.audio.AudioConfig(stream=push_stream)

# Create a speech recognizer with the given settings
speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

# Event loop for handling async tasks
loop = asyncio.get_event_loop()
message_queue = asyncio.Queue()

async def recognizing_callback(evt):
    print(f"RECOGNIZING: '{evt.result.text}'")

async def recognized_callback(evt):
    print(f"RECOGNIZED: '{evt.result.text}'")
    await websocket.send(evt.result.text)

def recognized_callback1(evt):
    print(f"RECOGNIZED: '{evt.result.text}'")
    asyncio.run_coroutine_threadsafe(message_queue.put(evt.result.text), loop)

def recognizing_callback_sync(evt):
    loop.create_task(recognizing_callback(evt))

def recognized_callback_sync(evt):
    loop.create_task(recognized_callback(evt))

# Subscribe to events
speech_recognizer.recognizing.connect(recognizing_callback_sync)
speech_recognizer.recognized.connect(recognized_callback1)
speech_recognizer.session_started.connect(lambda evt: print("SESSION STARTED"))
speech_recognizer.session_stopped.connect(lambda evt: print("SESSION STOPPED"))

# Start continuous speech recognition
speech_recognizer.start_continuous_recognition()

async def send_messages():
        """
        Allows messages recognized by the Azure service to be sent to the client via the websocket to the client
        """
        while True: # As long as the customer is connected
            print("Trying to get message")
            message = await message_queue.get() # Get the recognized text from the queue
            print(f"Sending message: {message}")
            await websocket.send_text(message) # Send the text to the websocket client

global websocket
async def process_audio(websocket):
    
    websocket = websocket

    try:
        async for message in websocket:
            print(f"Received audio data: {message[:10].hex()}")
            # Write the received audio data to the push stream
            push_stream.write(message)
    except websockets.ConnectionClosed:
        print("Connection closed")

    # Stop continuous speech recognition
    # speech_recognizer.stop_continuous_recognition()
    # push_stream.close()

async def main():
    async with websockets.serve(process_audio, "localhost", 8000):
        print("hi")
        await send_messages()
        print("hi1")
        #await asyncio.Future()  # Run forever
        

if __name__ == "__main__":
    asyncio.run(main())