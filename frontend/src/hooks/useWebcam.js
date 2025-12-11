import { useState, useEffect, useRef } from 'react';

export const useWebcam = () => {
  const [stream, setStream] = useState(null);
  const [error, setError] = useState(null);
  const [permissionGranted, setPermissionGranted] = useState(false);

  const startWebcam = async () => {
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 1280 },
          height: { ideal: 720 },
          facingMode: 'user'
        },
        audio: false
      });
      
      setStream(mediaStream);
      setPermissionGranted(true);
      setError(null);
      return mediaStream;
    } catch (err) {
      setError(err.message);
      setPermissionGranted(false);
      return null;
    }
  };

  const stopWebcam = () => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
    }
  };

  useEffect(() => {
    return () => {
      stopWebcam();
    };
  }, []);

  return {
    stream,
    error,
    permissionGranted,
    startWebcam,
    stopWebcam
  };
};
