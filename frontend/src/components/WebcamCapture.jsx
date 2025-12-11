import { useRef, useEffect } from 'react';

export default function WebcamCapture({ stream }) {
  const videoRef = useRef(null);

  useEffect(() => {
    if (videoRef.current && stream) {
      videoRef.current.srcObject = stream;
    }
  }, [stream]);

  return (
    <div className="webcam-capture">
      <video
        ref={videoRef}
        autoPlay
        playsInline
        muted
        className="webcam-video"
      />
      {!stream && (
        <div className="webcam-placeholder">
          <p>Webcam not available</p>
        </div>
      )}
    </div>
  );
}
