export default function ReviewPlayer({ clipUrl }) {
  return (
    <div className="review-player">
      {clipUrl ? (
        <video controls className="clip-video">
          <source src={clipUrl} type="video/mp4" />
          Your browser does not support video playback.
        </video>
      ) : (
        <div className="no-clip">No clip available</div>
      )}
    </div>
  );
}
