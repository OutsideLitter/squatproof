# SquatProof

[![CI](https://github.com/OutsideLitter/squatproof/actions/workflows/ci.yml/badge.svg)](https://github.com/OutsideLitter/squatproof/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/OutsideLitter/squatproof?display_name=tag&sort=semver)](https://github.com/OutsideLitter/squatproof/releases)
[![Python](https://img.shields.io/badge/Python-3.10–3.12-3776AB)](https://www.python.org/)
[![License](https://img.shields.io/github/license/OutsideLitter/squatproof)](LICENSE)

本地优先、证据驱动的杠铃背蹲视频分析器。用户运行 `squatproof` 后，程序会在本机启动服务并自动打开浏览器；视频不会上传到云端，也不需要 Docker 或云端分析服务。

> **Alpha 提示：** SquatProof 是二维动作观察实验，不提供医疗诊断、受伤风险预测或动作安全保证，也不替代专业教练现场评估。

## 工作方式

```mermaid
flowchart LR
    A[侧面训练视频] --> B[MediaPipe Pose]
    A --> C[CSRT 杠铃跟踪]
    B --> D[动作阶段与关节几何]
    C --> D
    D --> E[证据式网页报告]
    D --> F[标注 MP4]
```

SquatProof 不给出缺少依据的总分。每条观察都尽量包含测量值、规则版本、置信度、时间点和对应画面；关键点或杠铃跟踪不足时会明确降级。

## V1 功能

- 分析 10–90 秒的单人侧面杠铃背蹲视频
- MediaPipe 提取人体关键点，OpenCV CSRT 跟踪用户框选的杠铃片
- 自动分割下降、最低点和上升阶段
- 逐次显示近似深度、节奏、膝角、躯干角度、杠铃水平轨迹与置信度
- 下载带骨架、动作阶段和杠铃轨迹的 H.264 视频
- 全程在本机处理，超过 24 小时的任务在下次启动或上传时清理

## 安装

支持 Windows、macOS 和 Linux，要求 Python 3.10–3.12。FFmpeg 由 Python 依赖提供，不需要单独安装。

### 使用 pipx（推荐）

下载 [GitHub Release](https://github.com/OutsideLitter/squatproof/releases) 中的 wheel 后运行：

```bash
pipx install squat_proof-0.1.0-py3-none-any.whl
squatproof
```

### 从源码安装

```bash
git clone https://github.com/OutsideLitter/squatproof.git
cd squatproof
python3.11 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install .
squatproof
```

程序默认打开 <http://127.0.0.1:8765>。停止时在终端按 `Ctrl+C`。

```text
squatproof --no-browser
squatproof --port 9000
squatproof --data-dir /自定义/目录
```

默认只监听 `127.0.0.1`。数据目录与删除方式见 [隐私说明](PRIVACY.md)。

## 拍摄要求

1. 手机固定在大约髋部高度，镜头与动作方向垂直。
2. 训练者全身、脚和靠近镜头一侧的杠铃片始终入镜。
3. 画面内只保留一名训练者，避免他人遮挡。
4. 从完全站立开始，每次动作后回到完全站立。
5. 避免移动镜头、极暗环境和宽松衣物造成的关键点遮挡。

## 当前限制

- V1 只针对固定侧面机位的杠铃背蹲设计。
- 单机位二维关键点不能可靠判断膝外翻、腰椎弯曲或真实三维杠铃路径。
- “深度”使用髋、膝关键点的二维相对位置，是近似观察而非比赛判罚。
- 尚未经过大规模、多体型、多机位数据集校准。
- CSRT 需要用户在首帧手动框选可见杠铃片，遮挡后可能停止跟踪。

## 开发

只有开发者需要 Node.js 20：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt
npm ci --prefix frontend
npm run build --prefix frontend
pip install -e .
pytest
```

默认分析阈值位于 `backend/squatproof/config/analysis.v1.yaml`，每份报告都会记录规则版本。贡献代码、规则或测试视频前请阅读 [贡献指南](CONTRIBUTING.md)。

## 开源与安全

- 项目代码采用 [Apache License 2.0](LICENSE)。
- 运行依赖及内置 FFmpeg 的授权信息见 [第三方声明](THIRD_PARTY_NOTICES.md)。
- 安全问题请通过 [GitHub Private Vulnerability Reporting](SECURITY.md) 私下报告。
- 版本变化记录在 [CHANGELOG](CHANGELOG.md)。
