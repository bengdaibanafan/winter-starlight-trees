# Merry Christmas · Pygame 粒子树

按 `新建文件夹` 里的抖音截图参数与函数，复刻成可运行的 Pygame / NumPy 3D 粒子树。

![预览](preview.png)

## 运行

需要 Python 3.10+，先安装依赖：

```bat
py -3 -m pip install -r requirements.txt
py -3 tree.py
```

或直接双击 **`启动-粒子树.bat`**（会自动检查并安装 `pygame-ce`、`numpy`）。

如果 `pygame` 安装失败，可换：

```bat
py -3 -m pip install pygame-ce numpy
```

## 操作

| 操作 | 效果 |
| --- | --- |
| 鼠标拖动 | 旋转树 |
| 滚轮 | 拉近 / 拉远 |
| `H` | 显示 / 隐藏树顶爱心 |
| `空格` | 暂停 / 继续自动旋转 |
| `R` | 重置相机 |
| `S` | 保存截图 `particle-tree.png` |
| `Esc` / `Q` | 退出 |

## 参数（按截图）

```text
WIDTH, HEIGHT = 1600, 900
TREE_POINTS   = 50000
GROUND_POINTS = 4000
STAR_POINTS   = 1200
HEART_POINTS  = 1000
SNOW2D_POINTS = 35
CAM_DIST      = 13
CAM_HEIGHT    = 6.0
PITCH         = -0.25
TREE_HEIGHT   = 12.0
```

- `gen_tree_points()`：70% 沿 9 圈螺旋上升，30% 填充树身；`h = u ** 1.6`
- `gen_ground_points()`：4.6–11.4 六圈地面光环
- `gen_star_points()`：1200 个空中 3D 小亮点
- `gen_heart_points()`：心形隐式方程，树顶 3D 爱心
- 35 片前景雪花 + 直接按深度排序绘制的冰蓝粒子
- 渲染在 800×450 内部缓冲后放大到 1600×900，保持 50k 粒子流畅
- 已用 `pygame-ce 2.5.8` 在 1600×900 无头环境跑通，约 53 FPS

> 这是按你提供的代码截图复刻的学习版本，不是原作者的官方源码。抖音号：`43694531521`。

## 文件

- `tree.py`：完整程序
- `启动-粒子树.bat`：双击启动
- `requirements.txt`：依赖
- `preview.png`：使用同一套投影/粒子算法渲染的预览
