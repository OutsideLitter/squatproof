# Privacy

SquatProof 默认是本地应用。

## 数据流

- 浏览器只连接本机的 `127.0.0.1` 服务。
- 上传的视频、首帧预览、分析状态、证据图片和标注视频写入本地数据目录。
- SquatProof 不包含账户系统、遥测、广告 SDK 或云端视频上传逻辑。
- 安装依赖和打开 GitHub 链接会正常访问互联网，但分析视频本身不需要联网。

## 本地目录

- Windows：`%LOCALAPPDATA%\SquatProof`
- macOS：`~/Library/Application Support/SquatProof`
- Linux：`$XDG_DATA_HOME/squatproof` 或 `~/.local/share/squatproof`
- 使用 `--data-dir` 时：用户指定的目录

任务超过 24 小时后，会在下一次应用启动或视频上传时被清理。这不是安全擦除；磁盘备份、文件恢复工具或操作系统快照仍可能保留副本。

## 手动删除

停止 SquatProof 后，删除上述数据目录即可移除应用生成的数据。删除前请自行备份需要保留的标注视频。

## 公开报告问题

请勿将本人或他人的训练视频直接附加到公开 GitHub Issue。必要时应先获得授权，并移除面部、室内环境、文件路径和其他身份信息。
