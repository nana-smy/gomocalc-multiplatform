# Tauri 桌面版封装说明

本仓库已用 [Tauri v2](https://tauri.app) 封装为桌面应用（Gomoku Calculator 五子棋计算器），
可通过 GitHub Actions 一键构建 **Windows (exe) / macOS / Linux** 三端安装包。

## 本次封装做了什么

| 项目 | 说明 |
|---|---|
| `src-tauri/` | Tauri v2 工程（Cargo.toml、tauri.conf.json、src/、capabilities/、icons/） |
| `src-tauri/tauri.conf.json` | `frontendDist` 指向仓库根目录，静态站点直接作为前端资源打包 |
| `.github/workflows/build.yml` | 官方 `tauri-apps/tauri-action` 矩阵构建：Windows(x86_64)、macOS(arm64+x86_64)、Linux |
| 资源路径改写 | 原站部署在 `/gomocalcoffline/` 子路径下，所有资源以绝对路径 `/gomocalcoffline/...` 引用。封装时统一改写为 `/`，应用改从仓库根目录加载 |
| 删除 `gomocalcoffline/` 嵌套副本 | 该目录是原站点的重复副本（含 VConsole 调试面板），对桌面版无用，删除后安装包体积减半 |
| 图标 | 由仓库根目录 `icon.png` 经 `npx @tauri-apps/cli icon` 生成全套平台图标 |

原应用代码（除路径前缀改写外）未做任何改动：WASM 引擎、Service Worker 注册、
广告/统计脚本均保持原样。桌面环境下 Service Worker 注册会失败，但应用自带兜底逻辑，不影响使用；
离线能力由 Tauri 本地打包天然提供。

## 推荐方式：GitHub Actions 构建（无需本地环境）

1. 把本仓库推到你的 GitHub（首次请先在你的 GitHub 创建同名仓库，然后）：
   ```bash
   git remote set-url origin https://github.com/<你的用户名>/gomocalcoffline.git
   git push -u origin main
   ```
2. 打标签触发构建，或在 GitHub 页面 **Actions → Build & Release → Run workflow** 手动触发：
   ```bash
   git tag v0.1.0
   git push origin v0.1.0
   ```
3. 构建完成后（约 10~20 分钟，各平台并行），在仓库 **Releases** 页下载：
   - Windows：`Gomoku Calculator_0.1.0_x64-setup.exe`（NSIS 安装包）或 `.msi`
   - macOS：`.dmg` / `.app`；Linux：`.deb` / `.AppImage`

> 手动触发时 tauri-action 会创建名为 `v0.1.0` 的草稿 Release；打标签触发时同名标签已存在，
> 构建产物会直接附加到该 Release。每次构建的原始产物也可在 Actions 运行页的 Artifacts 中下载。

## 本地构建（可选）

需要 Rust 与系统依赖（Ubuntu: `libwebkit2gtk-4.1-dev libappindicator3-dev librsvg2-dev patchelf`）：

```bash
cd src-tauri
cargo install tauri-cli --locked   # 或 npx @tauri-apps/cli
tauri build
```

Windows 上构建即得 exe 安装包。本工程没有前端构建步骤（纯静态站点），
`tauri build` 会直接把仓库根目录资源打进安装包。

## 版本号修改

`src-tauri/Cargo.toml` 与 `src-tauri/tauri.conf.json` 中的 `version` 保持一致（当前 `0.1.0`）。
打新版本标签（如 `v0.2.0`）前先同步修改这两个文件。

## 注意事项

- 打包后的应用仍会尝试加载原站的 Google Analytics / AdSense 脚本（联网时生效，断网时静默失败）。
  若想去掉，可在 `src-tauri/tauri.conf.json` 的 `app.security.csp` 配置严格内容安全策略。
- 窗口标题、尺寸等在 `src-tauri/tauri.conf.json` → `app.windows` 中调整。
