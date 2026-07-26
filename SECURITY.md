# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.x | Yes |
| Earlier | No |

## Reporting a vulnerability

请使用仓库的 [Private Vulnerability Reporting](https://github.com/OutsideLitter/squatproof/security/advisories/new) 私下提交安全问题，不要创建公开 Issue。

报告请包含：

- 受影响版本与操作系统；
- 最小复现步骤；
- 可能影响的数据或权限范围；
- 已知缓解方式；
- 如适用，概念验证代码，但不要包含真实私人视频或凭据。

维护者会尽力在 7 天内确认报告，并在修复发布后公开致谢（除非报告者要求匿名）。

## Security boundaries

- 默认服务只监听 `127.0.0.1`，不应直接暴露到公网。
- 输入视频属于不可信内容，应使用非特权用户运行应用。
- SquatProof 不提供多用户隔离或远程认证。
- 训练视频可能包含面部和居住环境，使用者应妥善保护本地数据目录。
