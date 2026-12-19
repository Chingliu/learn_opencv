# Phase 1 素材来源与许可

| 文件 | 来源 | 作者 | 许可 | 修改说明 |
|---|---|---|---|---|
| `sample.jpg`（640×480） | [Wikimedia Commons: Münster, Wochenmarkt -- 2017 -- 2332.jpg](https://commons.wikimedia.org/wiki/File:M%C3%BCnster,_Wochenmarkt_--_2017_--_2332.jpg) | Dietmar Rabich | CC BY-SA 4.0 | 中心裁切为 4:3 并缩放至 640×480 |
| `sample-320.jpg` / `sample-small.jpg` | 由 `sample.jpg` 缩放 | Dietmar Rabich | CC BY-SA 4.0 | 分别缩放至 320×240、160×120 |
| `assets/js/p1-data.js` 内嵌 `sample320` | 由 `sample-320.jpg` 转为 data URL | — | 同上 | 仅用于避免 `file://` 下 canvas 读取本地图片触发跨域污染 |

页面中的采样/量化、灰度、通道/HSV、位深、矩阵、Mat 模拟、拷贝/ROI、IO 流水线均为浏览器端教学实现；C++ 示例为 OpenCV 参考实现。
