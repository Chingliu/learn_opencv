# Phase 1：图像数据基础

本阶段从零建立数字图像、颜色和 OpenCV 数据结构的知识基础。

## 学习入口

打开 [第一阶段交互式教材](./index.html)。建议使用桌面浏览器，按章节顺序学习，先看图解，再运行配套 C++ 实验。

## 内容范围

1. 数字图像：连续/离散、像素、坐标、分辨率、宽高比。
2. 像素与颜色：灰度、RGB/BGR、通道、颜色表示。
3. 数值表示：位深、数据类型、动态范围、归一化。
4. 图像矩阵：行列、通道、步长、内存布局。
5. OpenCV `cv::Mat`：类型、创建、访问、浅拷贝与深拷贝、ROI。
6. 文件读写：`imread`、`imwrite`、`cvtColor`、`resize`。
7. 实验与自测：运行示例、观察输出、完成练习。

## C++ 示例

依赖 OpenCV 4.x 和 CMake 3.16+：

```bash
cmake -S examples -B build
cmake --build build --config Release
./build/phase1_image_basics ./assets/sample.jpg
```

Windows 可运行：

```powershell
.\build\Release\phase1_image_basics.exe .\assets\sample.jpg
```

如果没有传入图片路径，程序会自动生成一张示例图，因此不需要先准备素材。

## 学习原则

- 不要只记 API：每个概念都要能解释“它表示什么、为什么这样设计、容易在哪里出错”。
- 先观察数据，再写处理代码：打印尺寸、类型、通道、步长和像素值。
- 每个实验都尝试改变输入，观察结果是否符合预期。
- 本阶段暂不深入滤波、边缘检测、轮廓等算法；这些属于后续阶段。
