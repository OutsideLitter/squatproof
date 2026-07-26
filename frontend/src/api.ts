import type { AnalysisJob, BoundingBox, VideoMetadata } from "./types";

async function jsonOrError<T>(response: Response): Promise<T> {
  if (response.ok) return response.json() as Promise<T>;
  let message = "请求失败";
  try {
    const body = (await response.json()) as { detail?: string };
    if (body.detail) message = body.detail;
  } catch {
    // Keep the generic message when a proxy or server returns non-JSON.
  }
  throw new Error(message);
}

export async function uploadVideo(
  file: File,
  onProgress: (progress: number) => void,
): Promise<VideoMetadata> {
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest();
    request.open("POST", "/api/videos");
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) onProgress(Math.round((event.loaded / event.total) * 100));
    };
    request.onerror = () => reject(new Error("无法连接本地分析服务"));
    request.onload = () => {
      try {
        const body = JSON.parse(request.responseText) as VideoMetadata & { detail?: string };
        if (request.status >= 200 && request.status < 300) resolve(body);
        else reject(new Error(body.detail || "视频上传失败"));
      } catch {
        reject(new Error("分析服务返回了无法识别的响应"));
      }
    };
    const data = new FormData();
    data.append("file", file);
    request.send(data);
  });
}

export async function createAnalysis(
  videoId: string,
  box: BoundingBox,
): Promise<{ id: string }> {
  const response = await fetch("/api/analyses", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ video_id: videoId, barbell_box: box }),
  });
  return jsonOrError(response);
}

export async function getAnalysis(id: string): Promise<AnalysisJob> {
  const response = await fetch(`/api/analyses/${id}`);
  return jsonOrError(response);
}

