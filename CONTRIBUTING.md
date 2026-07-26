# Contributing to SquatProof

感谢你帮助改进 SquatProof。当前项目处于 Alpha 阶段，最有价值的贡献是可复现的问题、获得授权的测试素材、确定性分析规则和跨平台安装验证。

## 报告问题

- 先搜索现有 Issue，确认问题尚未报告。
- 使用仓库提供的 Bug 模板，附上操作系统、Python、SquatProof 和 OpenCV 版本。
- 提供终端错误和最小复现步骤。
- **不要公开上传包含本人或他人的训练视频。** 如确有必要，请先裁剪、匿名化并确认拥有分发权。
- 不要在 Issue 中提交 Token、路径中的用户名或其他私人信息。

安全漏洞请不要创建公开 Issue，改用 [SECURITY.md](SECURITY.md) 中的私密渠道。

## 本地开发

要求 Python 3.10–3.12、Node.js 20：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt
npm ci --prefix frontend
npm run build --prefix frontend
pip install -e .
pytest
```

启动开发服务器：

```bash
make dev-api
make dev-web
```

## Pull Request 要求

- 一个 PR 只解决一个明确问题。
- 行为变化必须添加或更新测试。
- 修改前端后必须提交重新生成的 `backend/squatproof/static`。
- 修改规则阈值时说明依据、适用视角和失败案例，并更新规则版本。
- 不提交视频、运行数据、虚拟环境、模型缓存或凭据。
- 新增依赖时说明必要性和许可证。
- PR 描述需包含验证命令及结果。

提交贡献即表示你有权提交相关内容，并同意贡献按项目的 Apache-2.0 许可证发布。
