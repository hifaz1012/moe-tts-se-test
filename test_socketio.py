import socketio
import asyncio

# Create a Socket.IO client
sio = socketio.AsyncClient()

async def stream_audio():
    print("hello")
    await sio.connect('http://localhost:5000')
    # Open the audio file and read it in chunks
    with open("katiesteve.wav", "rb") as audio_file:
        audio_data = audio_file.read(3200)
        
        while audio_data:
            sio.emit('audio_data', audio_data)
            audio_data = audio_file.read(3200)
    # Close the stream
    await sio.emit('audio_data', b"")
    await asyncio.sleep(1000)  # Give some time for the server to process
    await sio.disconnect()

if __name__ == "__main__":
    asyncio.run(stream_audio())