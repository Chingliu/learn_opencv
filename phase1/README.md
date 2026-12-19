# Phase 1：图像数据基础（v2 样例图贯穿版）

本阶段从零建立数字图像、颜色和 OpenCV 数据结构的知识基础。课程入口是 [交互式教材](./index.html)。

## 学习方式

一张真实样例图 A（640×480 彩色蔬果摊照片）贯穿全页：采样/量化 → 像素坐标 → 灰度 → 通道/BGR/HSV → 位深/类型/归一化 → 8×8 矩阵 → `cv::Mat` 头信息 → 内存/拷贝/ROI → 文件↔内存流水线 → 图像身份证。每章按“问题 → 白话 → 实验 → 定义与数值 → C++ → 误区 → 即时检查”组织，页面内所有交互在浏览器本地运行。

本阶段教材按仓库根目录的 [AGENTS.md](../AGENTS.md) 编写，采用七步教学法与 ELI5 原则。页面不依赖 CDN、ES Module 或构建步骤，可直接通过 `file://` 打开，也可在 GitHub Pages 访问。

## 内容范围

1. 数字图像：采样、量化、像素、坐标、分辨率。
2. 像素与颜色：灰度、RGB/BGR、通道、HSV。
3. 数值表示：位深、数据类型、动态范围、归一化。
4. 图像矩阵：行列、通道、步长、内存布局。
5. OpenCV `cv::Mat`：类型、创建、访问、浅拷贝与深拷贝、ROI。
6. 文件读写：`imread`、`imwrite`、`cvtColor`、`resize`、`rotate`。
7. 综合实验与理解检查：预测结果、观察数据、解释内存关系。

## 页面与资产

- `index.html`：单页教材，保留原有锚点（`#light` `#pixel` `#gray` `#rgb` `#depth` `#matrix` `#mat` `#memory` `#io` `#lab` `#check`）。
- `assets/css/phase1.css`：共享样式（浅色阅读主题）。
- `assets/js/p1-core.js`：样例图加载、小测、目录高亮；`p1-labs.js`：采样、像素检查器、灰度、通道/HSV、位深/类型/归一化、矩阵、Mat 模拟、拷贝/ROI、IO 流水线、身份证核对；`p1-rgb3d.js`：自包含 Canvas 2D 投影的 RGB 立方体（无外部依赖）；`p1-data.js`：内嵌样例小图，避免 `file://` 下 canvas 读取本地图片的跨域污染。
- `assets/img/`：`sample.jpg`（640×480）、`sample-320.jpg`、`sample-small.jpg` 与 `CREDITS.md`。
- 页面交互是浏览器端教学实现；C++ 示例才是 OpenCV 参考实现，页面已注明差异。

## C++ 示例

依赖 OpenCV 4.x 和 CMake 3.16+。三个示例都不强制需要外部图片：不传路径时会自动生成确定性测试图。

```bash
cd examples
cmake -S . -B build
cmake --build build --config Release
./build/Release/phase1_image_basics ../assets/img/sample.jpg
./build/Release/phase1_mat_memory ../assets/img/sample.jpg
./build/Release/phase1_io_pipeline ../assets/img/sample.jpg
```

Windows（Visual Studio 生成器）可执行文件在 `build/Release/` 下；Linux/macOS 通常在 `build/` 下。各程序用途：

- `01_image_basics.cpp`：打印 Mat 字段、中心像素、灰度、resize、浅/深拷贝、ROI 修改影响、rotate，并保存输出图。
- `02_mat_memory.cpp`：验证赋值 vs `clone()`、ROI 视图 vs ROI `clone()`、`step`/`isContinuous`、`copyTo` 到 ROI。
- `03_io_pipeline.cpp`：`imread` 不同 flags、`cvtColor`、`resize`、`rotate`、`imwrite`（PNG/JPEG 文件大小对比）。

传入图片时请使用真实路径；相对路径相对于程序启动时的当前工作目录，而不一定是源代码目录。

## 完成本阶段的标准

学习者应能独立解释图像的宽高、像素、通道顺序、数据类型、数值范围、每像素字节数、行步长和 Mat 内存关系；能够用 C++ 读取、检查、访问、复制、裁剪、转换和保存图像，并能解释常见错误为什么发生。
