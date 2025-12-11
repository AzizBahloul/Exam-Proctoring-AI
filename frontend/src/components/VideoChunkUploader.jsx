import { useEffect, useRef, useState } from 'react';

export default function VideoChunkUploader({ stream, onChunkReady, sessionToken }) {
  const mediaRecorderRef = useRef(null);
  const [isRecording, setIsRecording] = useState(false);

  useEffect(() => {
    if (!stream) return;

    try {
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'video/webm;codecs=vp8',
        videoBitsPerSecond: 500000
      });

      let chunks = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          chunks.push(event.data);
        }
      };

      mediaRecorder.onstop = () => {
        if (chunks.length > 0) {
          const blob = new Blob(chunks, { type: 'video/webm' });
          onChunkReady(blob);
          chunks = [];
        }
      };

      mediaRecorderRef.current = mediaRecorder;

      // Start recording and create chunks every 5 seconds
      mediaRecorder.start();
      setIsRecording(true);

      const interval = setInterval(() => {
        if (mediaRecorder.state === 'recording') {
          mediaRecorder.stop();
          mediaRecorder.start();
        }
      }, 5000);

      return () => {
        clearInterval(interval);
        if (mediaRecorder.state !== 'inactive') {
          mediaRecorder.stop();
        }
      };
    } catch (err) {
      console.error('MediaRecorder error:', err);
    }
  }, [stream, sessionToken]);

  return (
    <div className="chunk-uploader">
      {isRecording && (
        <div className="recording-indicator">
          <span className="recording-dot"></span>
          Recording
        </div>
      )}
    </div>
  );
}
