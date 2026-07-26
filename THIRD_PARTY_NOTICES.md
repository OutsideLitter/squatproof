# Third-party notices

SquatProof 项目代码采用 Apache-2.0。安装时会从 Python/npm 包仓库获得独立分发的第三方组件；这些组件仍受各自许可证约束。

主要运行依赖：

| Component | Purpose | License |
| --- | --- | --- |
| MediaPipe | 人体姿态关键点 | Apache-2.0 |
| OpenCV / opencv-contrib-python | 视频读取与 CSRT 跟踪 | Apache-2.0 |
| FastAPI | 本地 HTTP API | MIT |
| Uvicorn | ASGI 服务器 | BSD-3-Clause |
| NumPy | 数值计算 | BSD-3-Clause |
| PyYAML | 规则配置 | MIT |
| imageio-ffmpeg | FFmpeg 二进制发现与分发 | BSD-2-Clause |
| React | 前端界面 | MIT |
| Vite | 前端构建 | MIT |

`imageio-ffmpeg` 当前提供的 Linux FFmpeg 静态二进制启用了 GPL 组件，并由 FFmpeg 自身声明按 GPLv3-or-later 分发。SquatProof 通过独立进程调用该二进制，未将 FFmpeg 代码合并进项目源码。重新分发安装包或捆绑式发行版前，应保留 FFmpeg 的许可证和相应源码获取信息。

完整许可证文本随各依赖包提供。上表是便利摘要，不替代各项目的许可证：

- <https://github.com/google-ai-edge/mediapipe>
- <https://github.com/opencv/opencv-python>
- <https://github.com/tiangolo/fastapi>
- <https://github.com/encode/uvicorn>
- <https://github.com/numpy/numpy>
- <https://github.com/imageio/imageio-ffmpeg>
- <https://ffmpeg.org/legal.html>
- <https://github.com/facebook/react>
- <https://github.com/vitejs/vite>
