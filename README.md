# SquatProof

本地优先、证据驱动的杠铃背蹲视频分析器。用户安装后运行 `squatproof`，程序会自动打开浏览器；视频不会上传到云端，也不需要 Codex、Docker或外部 LLM。

> SquatProof 是二维动作观察工具，不提供医疗诊断、受伤风险预测，也不替代专业教练现场评估。

## V1 功能

- 分析 10–90 秒的单人侧面杠铃背蹲视频
- MediaPipe 人体关键点和 OpenCV CSRT 杠铃跟踪
- 自动分割下降、最低点和上升阶段
- 逐次显示深度、节奏、躯干角度、杠铃轨迹、置信度和证据帧
- 关键点或杠铃跟踪不足时明确降级
- 下载带骨架、动作阶段和杠铃轨迹的 H.264 视频
- 全程在本机处理，任务数据 24 小时后自动清理

侧面单机位无法可靠判断膝外翻、腰椎弯曲或医学意义上的损伤风险，因此报告不会生成这些结论。

## 用户安装

支持 Windows、macOS 和 Linux，要求 Python 3.10–3.12。FFmpeg 随 Python 依赖安装，不需要单独配置。

下载源码或 GitHub Release 后，在项目目录运行：

```bash
python -m pip install .
```

推荐使用 `pipx`，可以避免污染系统 Python：

```bash
pipx install .
```

安装完成后执行：

```bash
squatproof
```

程序默认启动在 <http://127.0.0.1:8765> 并自动打开浏览器。停止程序时，在终端按 `Ctrl+C`。

可选参数：

```text
squatproof --no-browser
squatproof --port 9000
squatproof --data-dir /自定义/目录
```

默认只监听 `127.0.0.1`，其他设备无法访问。数据默认保存在操作系统的用户应用数据目录：

- Windows：`%LOCALAPPDATA%\SquatProof`
- macOS：`~/Library/Application Support/SquatProof`
- Linux：`$XDG_DATA_HOME/squatproof` 或 `~/.local/share/squatproof`

## 从源码构建

只有开发者需要 Node.js。最终用户安装发布版时不需要 Node.js。

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt
npm install --prefix frontend
npm run build --prefix frontend
pip install -e .
```

开发时分别运行：

```bash
make dev-api
make dev-web
```

前端开发服务器位于 <http://localhost:5173>，并将 `/api` 代理到端口 8000。

## 测试

```bash
pytest
npm run build --prefix frontend
```

几何、动作分段与结论生成使用确定性规则。默认阈值位于 `backend/app/config/analysis.v1.yaml`，每份报告都会记录规则版本。

## 拍摄建议

1. 手机固定在大约髋部高度，镜头与动作方向垂直。
2. 全身、脚和靠近镜头一侧的杠铃片始终入镜。
3. 画面内只保留一名训练者，避免他人遮挡。
4. 从完全站立开始，每次动作后回到完全站立。
5. 避免移动镜头、极暗环境和宽松衣物造成的关键点遮挡。

## License

[Apache License 2.0](LICENSE)
