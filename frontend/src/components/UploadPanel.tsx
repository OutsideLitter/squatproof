import { useRef, useState } from "react";
import type { VideoMetadata } from "../types";
import { uploadVideo } from "../api";

type Props = {
  onUploaded: (video: VideoMetadata) => void;
};

export function UploadPanel({ onUploaded }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [progress, setProgress] = useState<number | null>(null);
  const [error, setError] = useState("");

  const accept = async (file?: File) => {
    if (!file) return;
    setError("");
    setProgress(0);
    try {
      const metadata = await uploadVideo(file, setProgress);
      onUploaded(metadata);
    } catch (uploadError) {
      setError(uploadError instanceof Error ? uploadError.message : "视频上传失败");
      setProgress(null);
    }
  };

  return (
    <section className="upload-card">
      <div className="step-copy">
        <span className="eyebrow">步骤 1 / 3</span>
        <h2>上传一组侧面深蹲</h2>
        <p>固定机位、单人、全身与杠铃片始终入镜。建议视频从完全站立开始。</p>
      </div>
      <button
        className={`drop-zone ${dragging ? "is-dragging" : ""}`}
        onClick={() => inputRef.current?.click()}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => {
          event.preventDefault();
          setDragging(false);
          void accept(event.dataTransfer.files[0]);
        }}
        disabled={progress !== null}
      >
        <span className="upload-icon" aria-hidden="true">↗</span>
        <strong>{progress === null ? "拖入视频或点击选择" : "正在标准化视频…"}</strong>
        <small>MP4 / MOV / WebM · 10–90 秒 · 最大 200 MB</small>
        {progress !== null && (
          <span className="upload-progress">
            <i style={{ width: `${progress}%` }} />
          </span>
        )}
      </button>
      <input
        ref={inputRef}
        type="file"
        accept=".mp4,.mov,.webm,video/mp4,video/quicktime,video/webm"
        hidden
        onChange={(event) => void accept(event.target.files?.[0])}
      />
      {error && <div className="inline-error">{error}</div>}
    </section>
  );
}

