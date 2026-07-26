import type { AnalysisJob, Observation, RepResult } from "../types";

const metricLabels: Record<string, [string, string]> = {
  duration_seconds: ["完整时长", "秒"],
  eccentric_seconds: ["下降", "秒"],
  concentric_seconds: ["上升", "秒"],
  bottom_knee_angle_degrees: ["最低点膝角", "°"],
  bottom_torso_angle_degrees: ["躯干倾角", "°"],
  depth_torso_ratio: ["深度比", ""],
  bar_excursion_foot_lengths: ["杠铃水平范围", " 足长"],
  bar_tracking_ratio: ["杠铃跟踪率", ""],
};

function ObservationCard({ item }: { item: Observation }) {
  return (
    <div className={`observation ${item.level}`}>
      <span className="observation-dot" />
      <div>
        <strong>{item.title}</strong>
        <p>{item.detail}</p>
        {item.measured !== null && (
          <small>
            测量值 {item.measured}
            {item.threshold !== null ? ` · 参考值 ${item.threshold}` : ""}
            {" · "}
            {item.timestamp.toFixed(2)}s
          </small>
        )}
      </div>
    </div>
  );
}

function RepCard({
  rep,
  evidenceBase,
}: {
  rep: RepResult;
  evidenceBase: string;
}) {
  return (
    <article className="rep-card">
      <header>
        <div>
          <span className="rep-number">REP {String(rep.number).padStart(2, "0")}</span>
          <h3>{rep.bottom_time.toFixed(2)} 秒到达最低点</h3>
        </div>
        <span className="confidence">{Math.round(rep.confidence * 100)}% 置信度</span>
      </header>
      {rep.evidence_image && (
        <img
          className="evidence-image"
          src={`${evidenceBase}${rep.evidence_image}`}
          alt={`第 ${rep.number} 次深蹲最低点证据`}
        />
      )}
      <div className="metrics-grid">
        {Object.entries(rep.metrics).map(([key, value]) => {
          if (value === null || !metricLabels[key]) return null;
          const [label, unit] = metricLabels[key];
          const display =
            key === "bar_tracking_ratio" ? `${Math.round(value * 100)}%` : `${value}${unit}`;
          return (
            <div className="metric" key={key}>
              <span>{label}</span>
              <strong>{display}</strong>
            </div>
          );
        })}
      </div>
      <div className="observation-list">
        {rep.observations.map((item) => <ObservationCard key={item.code} item={item} />)}
      </div>
    </article>
  );
}

export function Report({ job, onReset }: { job: AnalysisJob; onReset: () => void }) {
  if (!job.report || !job.artifacts) return null;
  const report = job.report;
  return (
    <section className="report">
      <header className="report-hero">
        <div>
          <span className="eyebrow">分析完成 · 规则版本 {report.config_version}</span>
          <h2><em>{report.rep_count}</em> 次完整深蹲</h2>
          <p>
            检测到{report.visible_side === "left" ? "左侧" : "右侧"}身体关键点，
            整体置信度 {Math.round(report.confidence * 100)}%。
          </p>
        </div>
        <div className="report-actions">
          <a className="button button-primary" href={job.artifacts.video_url} download>
            下载标注视频
          </a>
          <button className="button button-ghost" onClick={onReset}>分析新视频</button>
        </div>
      </header>

      {report.warnings.length > 0 && (
        <div className="warning-stack">
          {report.warnings.map((warning) => <p key={warning}>{warning}</p>)}
        </div>
      )}

      {report.summary.length > 0 && (
        <div className="summary-card">
          <span className="eyebrow">整组观察</span>
          {report.summary.map((item) => <ObservationCard key={item.code} item={item} />)}
        </div>
      )}

      <div className="report-layout">
        <div className="rep-list">
          {report.reps.map((rep) => (
            <RepCard rep={rep} evidenceBase={job.artifacts!.evidence_base_url} key={rep.number} />
          ))}
        </div>
        <aside>
          <div className="sticky-card">
            <span className="eyebrow">标注回放</span>
            <video controls preload="metadata" src={job.artifacts.video_url} />
            <h3>不可评估项</h3>
            <ul>
              {report.unavailable.map((item) => <li key={item}>{item}</li>)}
            </ul>
          </div>
        </aside>
      </div>
    </section>
  );
}

