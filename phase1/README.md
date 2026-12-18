# Phase 1：图像数据基础

本阶段从零建立数字图像、颜色和 OpenCV 数据结构的知识基础。课程入口是 [交互式教材](./index.html)。

## 学习方式

不要把本阶段当成 API 速查表。每个重要概念先从现实问题和直觉模型出发，再通过图解/交互观察现象，随后学习正式定义、数值关系和 C++ 实现，最后用预测题或动手任务检查理解。

本阶段教材按仓库根目录的 [AGENTS.md](../AGENTS.md) 编写，采用七步教学法与 ELI5 原则。适合的主题会提供 Canvas 或 Three.js 可视化；3D/CDN 不可用时，基础文字解释和二维实验仍应可读。

## 内容范围

1. 数字图像：连续/离散、采样、量化、像素、坐标、分辨率。
2. 像素与颜色：灰度、RGB/BGR、通道、HSV。
3. 数值表示：位深、数据类型、动态范围、归一化。
4. 图像矩阵：行列、通道、步长、内存布局。
5. OpenCV `cv::Mat`：类型、创建、访问、浅拷贝与深拷贝、ROI。
6. 文件读写：`imread`、`imwrite`、`cvtColor`、`resize`。
7. 综合实验与理解检查：预测结果、观察数据、解释内存关系。

## 浏览器学习

直接打开 [第一阶段交互式教材](./index.html)。建议使用较新的桌面浏览器；移动端也可以阅读，三维实验在窄屏上会自动适配。

教材中的 RGB 立方体依赖 jsDelivr 上的 Three.js 模块和浏览器 WebGL。若网络或 WebGL 不可用，仍可继续学习 RGB/BGR 章节的文字与二维实验。

## C++ 示例

依赖 OpenCV 4.x 和 CMake 3.16+。示例在未传入图片路径时会自动生成一张测试图，因此第一次运行不需要准备图片素材：

```bash
cmake -S examples -B build
cmake --build build --config Release
./build/phase1_image_basics
```

如果要检查自己的图片，可以传入真实存在的图片路径：

```bash
./build/phase1_image_basics /path/to/your-image.jpg
```

Windows（Visual Studio 生成器）：

```powershell
cmake -S examples -B build
cmake --build build --config Release
.\build\Release\phase1_image_basics.exe
```

传入图片时，请使用真实路径；相对路径相对于程序启动时的当前工作目录，而不一定是源代码目录。

## 完成本阶段的标准

学习者应能独立解释图像的宽高、像素、通道顺序、数据类型、数值范围、每像素字节数、行步长和 Mat 内存关系；能够用 C++ 读取、检查、访问、复制、裁剪、转换和保存图像，并能解释常见错误为什么发生。
