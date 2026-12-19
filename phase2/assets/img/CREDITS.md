# Phase 2 素材来源与许可

`phase2/assets/img/tasks/` 下的步骤帧由 `phase2/tools/build_assets.py` 基于 `phase2/assets/img/src/` 的源图生成；页面只引用 `tasks/` 下的本地帧，不热链外部图片。

## 外部照片

| 源文件 | 用于 | 作者 / 来源 | 许可 | 修改说明 |
|---|---|---|---|---|
| `src/dim_room.jpg` | 01 逆光室内（`tasks/room/`） | Michael Gaylard / Wikimedia Commons，[原图](https://commons.wikimedia.org/wiki/File:Dimly_lit_historic_room_interior_with_a_large_window_and_antique_furniture._(55253988970).jpg) | CC BY 4.0 | 裁切为 4:3、缩放；生成灰度、直方图、线性拉伸、均衡、CLAHE 对照帧 |
| `src/doc_paper.jpg` | 03 文档摆正（`tasks/doc/`） | Alan McCleary / Wikimedia Commons，[原图](https://commons.wikimedia.org/wiki/File:Photograph_of_a_sheet_of_paper_from_an_oblique_angle_for_the_demonstration_of_image_processing_techniques.jpg) | CC BY-SA 4.0 | 裁切为 4:3、缩放；生成灰度/梯度/Canny/轮廓/四角/透视校正帧 |
| `src/part_cad.jpg` | 02 零件去噪（`tasks/part/`） | Mike1024 / Wikimedia Commons，[原图](https://commons.wikimedia.org/wiki/File:CAD_model_and_CNC_machined_part.PNG) | Public Domain | 取下半部分实物区域并缩放；叠加合成高斯/椒盐噪声，生成均值/高斯/中值/双边滤波帧 |
| `src/road.jpg` | 07 霍夫车道线（`tasks/road/`） | Vidyakv / Wikimedia Commons，[原图](https://commons.wikimedia.org/wiki/File:Road_with_Lane_Lines.jpeg) | CC BY-SA 4.0（另提供 GFDL） | 旋转 90°、裁切为 4:3、缩放；生成 ROI/灰度/Canny/HoughLinesP/车道候选帧 |

## 合成教学图（由本仓库脚本生成）

- `tasks/text/`：模拟手机拍合同的文字页与左亮右暗光照（PIL 绘制 + 光照梯度 + 噪声），用于演示固定阈值/Otsu 失败与自适应阈值成功。
- `tasks/mask/`：含小白点、孔洞、断缝、细线与相邻矩形的合成二值掩膜，用于形态学开/闭/核过大对照。
- `tasks/parts/`：含多个零件形状、一个粘连对和若干小噪点的合成二值掩膜，用于连通域计数/筛选/轮廓测量。
- `tasks/ui/`：合成工位界面截图与 56×56 模板图标，用于模板匹配响应图、峰值与 NMS 演示。

合成图在页面中均明确标注为教学示意，不冒充实拍数据。

## 课件

`dip19/` 为南京大学《数字图像处理》（2019 年秋）课堂课件，仅作为章节延伸阅读链接；本阶段页面未复制课件插图。
