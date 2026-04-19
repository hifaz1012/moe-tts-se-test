import React, { useState, useEffect } from 'react';
import io from 'socket.io-client';

const AudioStreamer = () => {
  const [recorder, setRecorder] = useState(null);
  const [socket, setSocket] = useState(null);

  useEffect(() => {
    const newSocket = io('http://localhost:5000');
    setSocket(newSocket);
    return () => newSocket.close();
  }, []);

  const startRecording = async () => {
    console.log('Hello from startRecording() in AudioStreamer component!')
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const newRecorder = new MediaRecorder(stream, { recorderType: StereoAudioRecorder });
    newRecorder.ondataavailable = (e) => {
      const blob = e.data;
      if (blob.size > 0 && socket) {
        console.log('Hello from startRecording() in AudioStreamer component! Sending audio stream to server...')
        console.log('blob:', blob)
        socket.emit('audio_data', blob);
      }
    };
    newRecorder.start(1000); // Send data every 1000ms
    setRecorder(newRecorder);
  };

  const stopRecording = () => {
    console.log('Hello from stopRecording() in AudioStreamer component!')
    if (recorder) {
      recorder.stop();
      setRecorder(null);
    }
  };

  return (
    <div>
      <button onClick={startRecording}>Start Recording</button>
      <button onClick={stopRecording}>Stop Recording</button>
    </div>
  );
};

export default AudioStreamer;