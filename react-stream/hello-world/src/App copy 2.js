import React, { useState, useEffect } from 'react';
import io from 'socket.io-client';
import RecordRTC from 'recordrtc'; // Ensure RecordRTC is imported

const AudioStreamer = () => {
  const [recorder, setRecorder] = useState(null);
  const [socket, setSocket] = useState(null);

  useEffect(() => {
    const newSocket = io('http://localhost:5000');
    setSocket(newSocket);
    return () => newSocket.close();
  }, []);


  function dataURLToBlob(dataURL) {
    // Decode the dataURL    
    let binary = atob(dataURL.split(',')[1]);
    // Create 8-bit unsigned array
    let array = [];
    for(let i = 0; i < binary.length; i++) {
      array.push(binary.charCodeAt(i));
    }
    // Return our Blob object
    return new Blob([new Uint8Array(array)], {type: 'audio/wav'});
  }

const startRecording = async () => {
  console.log('Hello from startRecording() in AudioStreamer component!');
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

  // Replace the MediaRecorder with RecordRTC
  const recorder = new RecordRTC(stream, {
    type: 'audio',
    mimeType: 'audio/wav',
    //recorderType: RecordRTC.StereoAudioRecorder, // Force StereoAudioRecorder for all browsers
    //numberOfAudioChannels: 2, // Use 2 audio channels
    audioBitsPerSecond: 256000 // Set bit rate to 256 kbps
  });

  // Start recording
  recorder.startRecording();

  // To handle data availability and sending it to the server
  const handleDataAvailable = () => {
    recorder.getDataURL((dataURL) => {
      console.log('dataURL:', dataURL);
      const blob = dataURLToBlob(dataURL);
      if (blob.size > 0 && socket) {
        console.log('Sending audio stream to server...');
        console.log('blob:', blob);
        socket.emit('audio_data', blob);
      }
    });
  };

  // Stop recording after a certain time or based on some event
  // For example, to stop after 1000ms, you can use setTimeout
  setTimeout(() => {
    recorder.stopRecording(handleDataAvailable);
  }, 3000);

  // Update your state or handle the recorder instance as needed
  setRecorder(recorder); // Assuming you have a state or way to manage the recorder instance
};

const stopRecording = () => {
  console.log('Hello from stopRecording() in AudioStreamer component!')
  if (recorder) {
    recorder.stopRecording();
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