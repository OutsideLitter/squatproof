import { useEffect, useState } from "react";
import { createAnalysis, getAnalysis } from "./api";
import { BarbellSelector } from "./components/BarbellSelector";
import { ProgressPanel } from "./components/ProgressPanel";
import { Report } from "./components/Report";
import { UploadPanel } from "./components/UploadPanel";
import type { AnalysisJob, BoundingBox, VideoMetadata } from "./types";

export default function App() {
  const [video, setVideo] = useState<VideoMetadata | null>(null);
  const [job, setJob] = useState<AnalysisJob | null>(null);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!job || job.status === "completed" || job.status === "failed") return;
    const timer = window.setTimeout(async () => {
      try {
        setJob(await getAnalysis(job.id));
      } catch (pollError) {
        setError(pollError instanceof Error ? pollError.message : "无法查询分析进度");
      }
    }, 900);
    return () => window.clearTimeout(timer);
  }, [job]);

  const begin = async (box: BoundingBox) => {
    if (!video) return;
    setStarting(true);
    setError("");
    try {
      const created = await createAnalysis(video.id, box);
      setJob({
        id: created.id,
        video_id: video.id,
        status: "queued",
        progress: 0,
        message: "等待分析",
        error: null,
        report: null,
      });
    } catch (startError) {
      setError(startError instanceof Error ? startError.message : "无法创建分析任务");
    } finally {
      setStarting(false);
    }
  };

  const reset = () => {
    setVideo(null);
    setJob(null);
    setError("");
    setStarting(false);
  };

  return (
    <div className="app-shell">
      <nav>
        <button className="brand" onClick={reset}>
          <span className="brand-mark">SP</span>
          <span>SquatProof <sup>Alpha</sup></span>
        </button>
        <div className="nav-meta">
          <span><i /> 本地运行</span>
          <a
            href="https://github.com/OutsideLitter/squatproof"
            target="_blank"
            rel="noreferrer"
          >
            GitHub
          </a>
        </div>
      </nav>

      <main>
        {!video && !job && (
          <>
            <header className="intro">
              <div className="intro-index">01</div>
              <div>
                <span className="eyebrow">证据驱动 · 不做医疗判断</span>
                <h1>看见每一次<br /><em>深蹲的证据。</em></h1>
                <p>
                  上传一组侧面杠铃背蹲。SquatProof 在你的电脑上测量动作阶段、
                  深度、节奏与杠铃轨迹，并把每条结论指回具体画面。
                </p>
              </div>
            </header>
            <UploadPanel onUploaded={setVideo} />
            <section className="principles">
              <article><span>01</span><h3>视频不离开设备</h3><p>分析服务运行在本机，任务文件 24 小时后清理。</p></article>
              <article><span>02</span><h3>数值先于评价</h3><p>每条观察都包含测量值、参考阈值与时间点。</p></article>
              <article><span>03</span><h3>不确定就不判断</h3><p>遮挡或跟踪失败时明确降级，不编造动作建议。</p></article>
            </section>
          </>
        )}

        {video && !job && (
          <BarbellSelector video={video} onConfirm={(box) => void begin(box)} disabled={starting} />
        )}

        {job && (job.status === "queued" || job.status === "processing") && (
          <ProgressPanel job={job} />
        )}

        {job?.status === "failed" && (
          <section className="failure-card">
            <span className="eyebrow">分析未完成</span>
            <h2>这段视频暂时无法分析</h2>
            <p>{job.error || "未知错误"}</p>
            <button className="button button-primary" onClick={reset}>换一个视频</button>
          </section>
        )}

        {job?.status === "completed" && <Report job={job} onReset={reset} />}
        {error && <div className="global-error">{error}</div>}
      </main>

      <footer>
        <span>SquatProof / Apache-2.0</span>
        <span>二维动作观察工具，不替代教练或医疗建议</span>
      </footer>
    </div>
  );
}
