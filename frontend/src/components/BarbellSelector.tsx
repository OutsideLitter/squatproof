import { useEffect, useRef, useState } from "react";
import type { BoundingBox, VideoMetadata } from "../types";

type Point = { x: number; y: number };

type Props = {
  video: VideoMetadata;
  onConfirm: (box: BoundingBox) => void;
  disabled?: boolean;
};

export function BarbellSelector({ video, onConfirm, disabled }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const imageRef = useRef<HTMLImageElement | null>(null);
  const [start, setStart] = useState<Point | null>(null);
  const [box, setBox] = useState<BoundingBox | null>(null);

  const draw = (currentBox: BoundingBox | null = box) => {
    const canvas = canvasRef.current;
    const image = imageRef.current;
    if (!canvas || !image) return;
    const context = canvas.getContext("2d");
    if (!context) return;
    context.clearRect(0, 0, canvas.width, canvas.height);
    context.drawImage(image, 0, 0, canvas.width, canvas.height);
    if (currentBox) {
      context.fillStyle = "rgba(244, 182, 66, 0.14)";
      context.strokeStyle = "#f4b642";
      context.lineWidth = Math.max(3, canvas.width / 400);
      context.setLineDash([12, 8]);
      context.fillRect(currentBox.x, currentBox.y, currentBox.width, currentBox.height);
      context.strokeRect(currentBox.x, currentBox.y, currentBox.width, currentBox.height);
      context.setLineDash([]);
    }
  };

  useEffect(() => {
    const image = new Image();
    image.onload = () => {
      imageRef.current = image;
      const canvas = canvasRef.current;
      if (!canvas) return;
      canvas.width = video.width;
      canvas.height = video.height;
      draw(null);
    };
    image.src = video.preview_url;
  }, [video.id]);

  const pointFromEvent = (event: React.PointerEvent<HTMLCanvasElement>): Point => {
    const canvas = event.currentTarget;
    const bounds = canvas.getBoundingClientRect();
    return {
      x: Math.max(0, Math.min(canvas.width, ((event.clientX - bounds.left) / bounds.width) * canvas.width)),
      y: Math.max(0, Math.min(canvas.height, ((event.clientY - bounds.top) / bounds.height) * canvas.height)),
    };
  };

  const pointerDown = (event: React.PointerEvent<HTMLCanvasElement>) => {
    if (disabled) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    const point = pointFromEvent(event);
    setStart(point);
    setBox({ x: point.x, y: point.y, width: 0, height: 0 });
  };

  const pointerMove = (event: React.PointerEvent<HTMLCanvasElement>) => {
    if (!start || disabled) return;
    const point = pointFromEvent(event);
    const next = {
      x: Math.min(start.x, point.x),
      y: Math.min(start.y, point.y),
      width: Math.abs(point.x - start.x),
      height: Math.abs(point.y - start.y),
    };
    setBox(next);
    draw(next);
  };

  const pointerUp = () => {
    setStart(null);
    if (box && (box.width < 8 || box.height < 8)) {
      setBox(null);
      draw(null);
    } else {
      draw();
    }
  };

  return (
    <div className="selector">
      <div className="selector-heading">
        <div>
          <span className="eyebrow">步骤 2 / 3</span>
          <h2>框选可见的杠铃片</h2>
        </div>
        <span className="privacy-chip">仅用于本次跟踪</span>
      </div>
      <p className="muted">
        在首帧上拖动一个紧贴杠铃片的矩形。优先选择全程无遮挡、离镜头较近的一侧。
      </p>
      <div className="canvas-shell">
        <canvas
          ref={canvasRef}
          onPointerDown={pointerDown}
          onPointerMove={pointerMove}
          onPointerUp={pointerUp}
          onPointerCancel={pointerUp}
          aria-label="框选杠铃片"
        />
        {!box && <div className="canvas-hint">拖动框选杠铃片</div>}
      </div>
      <div className="selector-actions">
        <span className="selection-status">
          {box ? `${Math.round(box.width)} × ${Math.round(box.height)} px` : "尚未框选"}
        </span>
        <button
          className="button button-primary"
          disabled={!box || disabled}
          onClick={() => box && onConfirm(box)}
        >
          开始本地分析
        </button>
      </div>
    </div>
  );
}

