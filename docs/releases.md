# GitHub Actions 发布

本项目通过版本标签触发 `.github/workflows/release.yml`，生成供使用方集成的 npm 基座包，先发布 GitHub Release，再发布公开 npm 包 `@ycp424c/dsh-feishu`。整个过程无需飞书或模型凭据。

## 首次配置 npm

1. 确认 npm 账号有权在 `@ycp424c` 下创建公开包。在 GitHub 仓库 Settings → Environments 创建 `npm` 环境，建议限制为受保护的 `v*` 标签并配置发布审批。
2. 首次发包时，在该环境临时添加 Secret `NPM_TOKEN`。使用短期 granular access token，允许在该 scope 创建包、读写包并为自动化启用 Bypass 2FA。只在发布步骤读取该值。
3. 首次发布成功后，在 npm 包 Settings → [Trusted Publisher](https://docs.npmjs.com/trusted-publishers/) 选择 GitHub Actions，填写 Owner `ycp424c`、Repository `dsh-feishu`、Workflow filename `release.yml`、Environment `npm`，允许 publish。删除环境 Secret 并撤销临时 token。后续通过 GitHub OIDC 获取短期凭据。

## 触发发布

1. 更新并核对 `package.json`、根 `package-lock.json` 中的版本与 CHANGELOG，提交代码，等待 main 的 CI 通过。
2. 在包含发布工作流的目标提交上创建并推送 `v<版本>` 标签；标签必须与 `package.json` 的版本完全一致。

确认当前版本尚未发布后执行以下命令。

```sh
version=$(node -p 'require("./package.json").version')
git tag -a "v$version" -m "发布 $version"
git push origin "v$version"
```

命令由维护者确认目标提交后执行。普通分支推送和 PR 继续走原有 CI，不创建 Release。`alpha`、`beta`、`rc` 等带预发布后缀的版本自动标记为预发布；无后缀版本发布为普通 Release。

## 产物与校验

发布工作流在 Ubuntu 22.04 / Node.js 22.19.0 上安装锁定依赖、运行源码/许可/文档检查和 Node/Python 测试，再执行 `npm pack`。它还会解包检查路径、包版本及飞书 SDK，确认 SDK 不借用构建目录中的依赖。

Release 附件包含：

- `dsh-feishu-<版本>.tgz`：包含 `package/` 根目录、基座源码和打包的飞书 SDK 依赖，不包含完整 DSH runtime。
- `SHA256SUMS`：基座包的 SHA-256，下载两个附件后可执行 `sha256sum --check SHA256SUMS`。

工作流从校验过的附件派生 npm 包，只修改包名并移除 `private`。npm 发布使用 Node.js 24.14.0，附带 provenance。预发布版本使用 `next`，稳定版使用 `latest`。预发布安装示例为 `npm install @ycp424c/dsh-feishu@next`，代码中使用 `@ycp424c/dsh-feishu/contracts` 等 scoped 路径。需要兼容旧导入路径时可使用 `npm install dsh-feishu@npm:@ycp424c/dsh-feishu@next`。

使用方仍需安装与包内 peerDependencies 匹配的 DSH runtime。模型/飞书真实调用、审批和投递不在发布流水线中执行；Linux 测试若因缺少用户 systemd 会话跳过，也不能视作线上验收通过。

`npm run pack:release` 是另一条独立部署包制作路径，会打入完整 Linux runtime，不是本工作流发布的 npm 基座包，两种压缩包不可互换。源码的 `private: true` 保持不变，避免意外执行 npm publish。

## 权限与失败处理

构建 job 只有仓库读取权限；GitHub Release job 使用 GitHub 自动提供的 GITHUB_TOKEN，并仅授予 contents: write。仓库或组织策略必须允许该发布权限，无需配置个人访问令牌。

npm job 仅授予 contents: read 和 id-token: write。若 npm 发布失败，先核对 registry 上的版本和 dist.integrity。确认该版本尚未发布后，修复凭据或权限并仅重跑失败的 npm job，复用 7 天内的 npm-package artifact。

上传完成前 Release 保持草稿，附件上传成功后才公开。工作流不覆盖已有同名 Release 或附件；不要移动已发布标签或重新构建后覆盖同名包。修复应发布新版本。

若首次上传失败并遗留草稿，由维护者检查草稿和附件后决定是否删除草稿，再重跑失败的发布 job，使用原构建产物。中间 Actions artifact 保留 7 天，长期下载使用 Release 附件。

使用方应固定版本、下载位置和 SHA-256；重新构建的同版本包不保证摘要与旧包一致，变更依赖需显式审核，不能自动刷新锁定摘要。
