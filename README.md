# gomocalc-multiplatform

五子棋计算器 · 多平台版（Gomoku Calculator, multi-platform）

基于 [Gomoku Calculator](https://gomocalc.com) 网页版封装的桌面 / 移动端应用，前端资源全部内嵌，无需联网即可运行。

## 支持平台

| 平台 | 产物 |
| --- | --- |
| Windows | `_x64-setup.exe`（安装版）/ `_x64_en-US.msi` / `_portable-x64.zip`（免安装，解压即用） |
| macOS | `_x64.dmg`（Intel）/ `_aarch64.dmg`（Apple Silicon） |
| Linux | `_amd64.deb` / `_amd64.AppImage` / `_x86_64.rpm` |
| Android | `_arm64.apk`（arm64，已签名） |
| iOS | `_ios-unsigned.ipa`（真机 arm64，未签名，需自行重签）/ `_ios-simulator.app.zip`（模拟器） |

所有安装包由 GitHub Actions 五平台流水线统一构建，发布在 [Releases](../../releases)。

## 上游与相关链接

- 上游网页版：<https://gomocalc.com>
- 上游镜像站：<https://lfz084.github.io/gomocalcoffline/>

## 技术栈

Tauri v2 + Rust，前端沿用上游 Vue 静态站点；Android/iOS 图标与 Android 安全区适配在 CI 中自动生成/打补丁。
