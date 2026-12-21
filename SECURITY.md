# 安全与隐私策略

## 报告问题

若你发现脚本存在安全风险、凭证泄露风险，或可能意外公开学校 / 学生个人信息的缺陷，请**不要**公开提交 Issue，也不要附带真实凭证或未脱敏照片。

请通过 GitHub 的私密漏洞报告功能提交（仓库页 **Security → Report a vulnerability**），或通过 [GitHub 私信 @zhoumengyang17](https://github.com/zhoumengyang17) 联系维护者。请包含受影响的技能 / 脚本、所在提交（commit）、复现步骤与最小化、脱敏后的示例。

## 凭证与隐私设计

- 采集脚本不接收账号密码，只复用本机浏览器登录态 / 扫码登录产生的 cookies；默认保存位置为 `~/.wb_audit_profile` 与 `~/.wb_audit_cookies.json`（可用 `WB_AUDIT_PROFILE` / `WB_AUDIT_COOKIES` 覆盖）。
- 请勿将 cookies、浏览器 profile、含真实学校信息的采集结果、证据拼图或报告提交到本仓库。
- 示例与测试只允许使用合成数据或已获授权且可再分发的材料。
- 技能只做核查、提醒与留痕，不自动发送评论、私信或表单。

## 支持范围

仅支持 `main` 分支最新提交。第三方平台（微博）账号与接口问题请通过微博官方渠道处理，不在本仓库支持范围内。