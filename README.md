# 冬日星穹集 · 十件圣诞树作品

> 雪原上七棵树，加上三件存档，一共十件圣诞树作品。
> 全部纯前端，双击 `start.bat` 就能看。

**在线预览**：<https://bengdaibanafan.github.io/winter-starlight-trees/works.html>

![作品集](docs/preview.png)

## 作品清单

| # | 作品 | 文件 | 说明 |
| --- | --- | --- | --- |
| 00 | 最初 · 粒子树 | `original/index.html` | 青绿粒子树 + 3D 爱心 + 圣诞祝福，可写回忆 |
| 01 | 星空序曲 | `starry.html` | 整片星空为你闪烁，诗句逐句浮现 |
| 02 | 冬夜星穹 | `winter-tree.html` | 粒子树、拆礼物、挂心愿 |
| 03 | 冬至 · 冰霜 | `winter-solstice.html` | 雪夜冰霜，可改字、导出 PNG、录 5s |
| 04 | 金色 · 圣诞树 | `luxury-tree.html` | 金色粒子、照片、书信、可导出单页 |
| 05 | 七景 · 飞行 | `seven-scenes.html` | 风过原野，七段场景自由飞行 |
| 06 | 蓝调 · 星轨 | `blue-startrack.html` | 蓝色粒子树 + 原片运镜 |
| 07 | 拾光 · 回忆 | `shiguang/index.html` | 照片球 + 手势互动 + 星光粒子 |
| 08 | 极光 · 白树 | `white-christmas.html` | 极光白树单文件，可直接发给别人 |
| 09 | 冰蓝 · 粒子树 | `particle-tree.html` | 50k 粒子，从星云聚拢成树 |

另外两个入口：

- `index.html` — 主场景「七景雪原」，含开场、锚点地图与七棵树入口
- `works.html` — 兼容作品集，不依赖主场景 3D，十件作品直链

## 快速开始

ES module 和部分资源不能用 `file://` 打开，需要本地服务器：

```bash
# 最省事
start.bat            # Windows：双击即可，自动起服务并打开浏览器
./start.sh           # macOS / Linux

# 或者手动
npm start            # → http://localhost:5174
python -m http.server 5174
```

打开 <http://localhost:5174/works.html> 直接挑作品，或 <http://localhost:5174/> 看主场景。

## 目录结构

```
.
├── index.html              主场景：开场 + 七景雪原 + 锚点地图
├── works.html              兼容作品集（十件作品直链）
├── original/               最初 · 粒子树（含 assets/ref 参考图）
├── shiguang/               拾光 · 回忆（独立子项目，有自己的 README）
├── starry.html
├── winter-tree.html
├── winter-solstice.html
├── luxury-tree.html
├── seven-scenes.html
├── blue-startrack.html
├── white-christmas.html
├── particle-tree.html
├── python-pygame-tree/     Pygame 版粒子树（独立程序）
├── previews/               作品集海报（见下方说明）
├── favicon.ico
└── scripts/serve.mjs       零依赖静态服务器
```

## 缺失资源与处理

源码包里没有附带这些文件，仓库里做了如下处理：

| 资源 | 处理方式 |
| --- | --- |
| `禾欢笔韵.woff2` 标题字体 | 未包含（商用字体，不便分发）。已移除 `@font-face` 与 preload，标题回落到宋体/楷体。想还原：把字体放进 `fonts/` 或装进系统，`winter-solstice.html` 会自动命中 |
| `previews/*.webp` 海报 | 未包含。用同色调渐变 + 星点生成了占位图，换成真海报直接覆盖同名文件即可 |
| `audio/christmas-by-ikson.mp3` | 未包含。音乐按钮点了不会响，放一首同名文件进 `audio/` 即可恢复 |
| `video/original-tree.webm` | 未包含。已移除页面上的「17s 录屏」死链 |
| `original/assets/ref/*.png` | 源码包漏了，但**缺了树就生成不出来**。已从线上站取回并补进仓库 |

## 相对原版的改动

- 移除各页面里嵌入合集时打的补丁（清空作者署名、返回七景、Python 启动器检测、HTTPS 跳转），其中一段把 CSS 写进了 `<script>`，会触发 `SyntaxError`
- `shiguang/index.html` 恢复作者署名
- 移除指向缺失字体、缺失录屏的引用
- 补上 `original/assets/ref/` 两张必需参考图
- 新增 `favicon.ico`、启动脚本、零依赖服务器、README

场景代码与视觉未作改动。

## 已知现象

`original/index.html` 在**无头浏览器 / 软件渲染**下只显示背景和底部一片绿雾，树不出现；
同一页面在线上站用同样方式截图也是这个结果，属于该页对渲染环境的要求，不是打包问题。
真实浏览器里请直接打开确认。

## 来源与版权

- 作者署名（页面左下角）：**抖音汽车二班喵酱**
- 作者声明：**免费分享，禁止贩卖**
- 拾光 · 回忆 另有上游仓库：[Iris-change/shiguang-christmas-tree](https://github.com/Iris-change/shiguang-christmas-tree)

本仓库仅做独立化整理，**不改变原作者的版权与使用条款**。转载、分发请保留署名，不要用于售卖。
要改成 MIT 之类的开源许可证，需要由作者本人决定。

第三方依赖：

- [three.js](https://threejs.org/) — MIT（仅 `shiguang/` 使用）
- [MediaPipe Tasks Vision](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) — Apache-2.0（仅手势识别）
- Pygame — LGPL（仅 `python-pygame-tree/`）
