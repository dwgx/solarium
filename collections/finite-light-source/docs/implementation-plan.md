# GPT-5.6 Sol Archive Implementation Plan

**Goal:** 构建一套可离线运行、可验证、可访问的沉浸式单页模型档案馆。

**Architecture:** 原生 HTML/CSS/JavaScript，无运行时依赖。`core.js` 提供可测试的日期、过滤和终端逻辑；`app.js` 负责 DOM、Canvas 与 Web Audio；语义化 HTML 保证无脚本可读。

**Tech Stack:** HTML5, CSS3, Canvas 2D, Web Audio API, CommonJS-compatible JavaScript, Node test runner, Playwright.

## Tasks
1. 先写失败的单元测试，覆盖退役日期推导、倒计时、证据过滤和终端命令。
2. 实现最小核心逻辑并使单元测试通过。
3. 先写失败的浏览器测试，覆盖标题、导航、镜片、终端、证据灯箱和移动端溢出。
4. 编写语义化页面与史料内容；加入来源脚注和界面截图证据。
5. 完成视觉系统、Canvas 日冕、滚动动画、Web Audio 声景、响应式与减弱动画模式。
6. 运行单元测试、浏览器测试、HTML 链接与资源检查，截取桌面/移动预览图。
7. 打包 ZIP，并提供 README 中的本地运行说明。
