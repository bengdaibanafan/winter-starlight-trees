# 拾光圣诞 · 手势粒子树

> 把回忆，藏进一树星光。
> 张开手让星光散落，轻轻一捏，把珍藏的瞬间带到眼前。

![拾光圣诞](docs/preview.png)

一棵可以用手势互动的 3D 圣诞树：树由粒子堆成，照片做成金色圆框挂在枝头，
摄像头识别手掌动作——不用碰鼠标也能把树散成星云、捏成花环、拼成爱心。
照片只留在浏览器内存里，不上传任何服务器。

## 快速开始

ES module 不能用 `file://` 打开（双击 `index.html` 会停在加载中），必须走本地服务器。

**最省事**：双击 `start.bat`（Windows）或运行 `./start.sh`（macOS / Linux），
脚本会起服务并自动打开浏览器。

**手动**：

```bash
npm start                  # 自带的零依赖服务器 → http://localhost:5173
python -m http.server 5173 # 或者用 Python
npx serve .                # 或者任意静态服务器
```

打开 <http://localhost:5173> 即可。

> `vendor/three/` 已经内置，渲染不依赖外网。
> 只有「开启手势」需要联网下载 MediaPipe 的手势模型（约 8MB），首次使用请保持网络通畅。

## 玩法

**鼠标 / 键盘**

| 操作 | 效果 |
| --- | --- |
| 拖动 | 旋转视角 |
| 滚轮 | 缩放 |
| 点击照片球或左侧缩略图 | 查看大图 |
| `←` `→` | 上一张 / 下一张 |
| `Esc` | 关闭大图 |
| 底部形态栏 | 圣诞树 / 星光云 / 圣诞花环 / 爱心 |
| 右下角 | 暂停自转、切换画质 |

**手势**（点「开启手势」并允许摄像头）

| 手势 | 效果 |
| --- | --- |
| 张开五指并移动 | 星光散成云，云跟着手走 |
| 双掌向两侧拉开 | 星云铺得更开 |
| 双手合十 | 星尘聚回圣诞树 |
| 拇指与食指相捏 | 展示下一张照片 |
| 伸出 1 / 2 / 3 / 4 根手指 | 圣诞树 / 星光云 / 圣诞花环 / 爱心 |
| 握拳 | 收起照片，回到圣诞树 |

手机上要用手势必须走 `https://`（浏览器安全限制），普通局域网 `http://` 只能看不能用摄像头。

## 目录结构

```
.
├── index.html              页面结构 + importmap
├── christmas.css           全部样式
├── app.bundle.js           场景主程序（打包后的发布版，见下方说明）
├── hand-worker.bundle.js   手势识别的 Web Worker
├── custom-config.json      默认配置（形态、照片数量等）
├── favicon.svg
├── vendor/three/           three.js r187 本体与用到的 addons
├── scripts/serve.mjs       零依赖静态服务器
├── start.bat / start.sh    双击启动
└── docs/preview.png        README 配图
```

## 关于代码

`app.bundle.js` 与 `hand-worker.bundle.js` 是**经过混淆的发布版本**，不是可读源码。
它们能正常运行、可以按需改动配置，但不适合作为学习或二次开发的起点。
如果需要一份可读的等价实现，可以看同一工作区里的 `shiguang-rewrite/`（独立重写，未使用本仓库代码）。

`custom-config.json` 可以直接改：

```json
{
  "theme": "classic",
  "defaultShape": "tree",
  "lighting": { "photoCount": 7 },
  "photos": []
}
```

## 相对原版的改动

这个仓库是把「拾光圣诞」从《冬日星穹集》里**独立出来**的版本，做了这些清理：

- 移除合集嵌入时加的「← 返回七景」按钮与相关样式
- 移除清空作者署名的脚本，**恢复原作者署名**
- 移除指向 `启动-Python版.bat` 的启动器检测，换成面向本仓库的 `file://` 提示
- 移除指向 `:8443` 的 HTTPS 跳转提示
- 补上原版缺失的 `vendor/three/`，使其可以独立运行
- 新增启动脚本、静态服务器、README

场景本身的代码与视觉未作改动。

## 来源与版权

- 原作者仓库：[Iris-change/shiguang-christmas-tree](https://github.com/Iris-change/shiguang-christmas-tree)
- 作者署名（页面左下角）：**抖音汽车二班喵酱**
- 作者声明：**免费分享，禁止贩卖**

本仓库仅做独立化整理，**不改变原作者的版权与使用条款**。转载、分发请保留署名，
不要用于售卖。如果你要把它改成 MIT 之类的开源许可证，需要由作者本人决定。

第三方依赖：

- [three.js](https://threejs.org/) r187 — MIT
- [MediaPipe Tasks Vision](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) — Apache-2.0
