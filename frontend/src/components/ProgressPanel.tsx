import type { AnalysisJob } from "../types";

export function ProgressPanel({ job }: { job: AnalysisJob }) {
  return (
    <section className="progress-card">
      <span className="eyebrow">步骤 3 / 3</span>
      <div className="progress-orbit" aria-hidden="true">
        <span>{job.progress}%</span>
      </div>
      <h2>{job.message}</h2>
      <p>正在本机提取人体关键点、动作阶段和杠铃轨迹。请保持此页面打开。</p>
      <div className="wide-progress">
        <i style={{ width: `${job.progress}%` }} />
      </div>
    </section>
  );
}

