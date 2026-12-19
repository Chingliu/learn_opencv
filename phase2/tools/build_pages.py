"""Build phase 2 v2 static pages from compact lesson specs (dev-only)."""
import os, json, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def esc(s):
    return html.escape(str(s), quote=True)


def step(tag, label, img, see, what, why, risk, anno=None):
    return dict(tag=tag, label=label, img=img, see=see, what=what, why=why, risk=risk, anno=anno)


def L(tag, label, img, see, what, why, risk, anno):
    return step(tag, label, img, see, what, why, risk, anno)


LESSONS = []

# ---------------------------------------------------------------- 01
LESSONS.append(dict(
    num="01", file="01-intensity-histogram.html", short="灰度与对比度",
    eyebrow="01 · INTENSITY & CONTRAST",
    title="逆光室内：让暗部细节重新可读",
    intro="这张室内照片里，窗户附近很亮，家具和角落几乎陷进暗部。先别急着套“自动增强”——先判断亮度分布到底出了什么问题，再决定用全局拉伸还是局部增强。",
    taskline="真实任务：逆光室内抓拍，左下家具与地板太暗；目标是在不把窗户拉爆的前提下看清暗部。",
    hero_img="assets/img/tasks/room/00-original.jpg",
    hero_alt="室内照片：左侧窗户明亮，右侧家具和地板处于暗部",
    goal_img="assets/img/tasks/room/05-clahe.jpg",
    goal_text="目标：暗部家具可辨、窗户保留层次；过曝剪裁区域无法恢复。",
    steps=[
        L("① 输入", "原始彩色照片", "assets/img/tasks/room/00-original.jpg",
          "看窗户与左下家具：同一张图里同时存在很亮和很暗的区域。",
          "相机记录的亮度范围有限，暗部像素集中在低灰度。",
          "先观察问题，不要先选算法。",
          "只看平均亮度，会误以为整幅图只是“有点暗”。",
          {"x": 2, "y": 42, "w": 55, "h": 52, "label": "暗部目标"}),
        L("② 灰度", "转成灰度图", "assets/img/tasks/room/01-gray.jpg",
          "颜色消失，只剩下明暗。",
          "B、G、R 按 0.114 / 0.587 / 0.299 合成一个亮度值。",
          "直方图和多数增强方法针对单通道亮度。",
          "颜色差异消失；后续若靠颜色区分目标，不能先转灰度。",
          {"x": 5, "y": 45, "w": 48, "h": 45, "label": "暗部细节"}),
        L("③ 诊断", "直方图：像素挤在低灰度", "assets/img/tasks/room/02-histogram.jpg",
          "左侧直方图：像素在 0–80 堆积；高光端有少量像素顶到 255。",
          "暗部像素数量多，但并非全部压成 0；高光已有轻微剪裁。",
          "直方图告诉你该拉伸还是局部增强。",
          "直方图不记录位置：不知道暗的是左下还是右上。",
          {"x": 62, "y": 8, "w": 36, "h": 76, "label": "灰度直方图"}),
        L("④ 全局拉伸", "线性拉伸：整体变亮", "assets/img/tasks/room/03-stretch.jpg",
          "暗部变亮了，但窗户更亮、噪点也更明显。",
          "把 [p2, p98] 映射到 [0, 255]，整幅图共用一条映射。",
          "全局亮度范围偏窄时，最快看到改善。",
          "局部阴影仍偏暗，高光可能进一步剪裁；噪声被一起放大。",
          {"x": 4, "y": 44, "w": 48, "h": 46, "label": "暗部改善但有限"}),
        L("⑤ 全局均衡", "直方图均衡：对比度更强", "assets/img/tasks/room/04-equalize.jpg",
          "整幅图对比度被拉满，暗部出现，但窗边发灰、噪声更显眼。",
          "按累计分布重新分配灰度，让直方图更均匀。",
          "想快速看全局对比度上限时，可作对照。",
          "不区分局部光照，可能过增强噪声、层次不自然。",
          {"x": 2, "y": 30, "w": 60, "h": 60, "label": "过增强与噪声"}),
        L("⑥ 局部增强", "CLAHE：分块局部均衡", "assets/img/tasks/room/05-clahe.jpg",
          "左下家具和地板细节出现，窗户仍保留层次。",
          "把图分成 8×8 小块分别均衡，并限制对比度增强幅度（clipLimit=2.5）。",
          "不同区域光照差异大时，局部映射比全局映射更合适。",
          "块太小/增强太强会块状化并放大暗部噪声；过曝区域仍无法恢复。",
          {"x": 2, "y": 42, "w": 55, "h": 52, "label": "暗部细节恢复"}),
    ],
    decision_q="同样想让人看清暗部，三种方法怎么选？",
    options=[
        dict(name="线性拉伸", badge="先试", img="assets/img/tasks/room/03-stretch.jpg",
             verdict="整体亮度范围窄、想快速改善：参数少、可预测；但照顾不到局部阴影，高光可能继续剪裁。"),
        dict(name="全局均衡", badge="对照", img="assets/img/tasks/room/04-equalize.jpg",
             verdict="整幅图对比度同时拉满：暗部会亮，但噪声和窗边也可能过增强，通常不如 CLAHE 可控。"),
        dict(name="CLAHE", badge="局部首选", img="assets/img/tasks/room/05-clahe.jpg", default=1,
             verdict="局部光照差异大时的首选：分块均衡 + 限制增强幅度；代价是可能放大局部噪声、产生块状感。"),
    ],
    lab="hist", lab_title="原理放大镜：拖动上下界，看直方图与图像如何同步变化",
    lab_desc="下方用同一张灰度图的低分辨率副本做实时映射：横轴是输入灰度，纵轴是像素数量。改变 a、b 只改变映射，不会凭空恢复已经剪裁的像素。",
    lab_html='''
<div class="p2-lab-grid" data-lab="hist">
  <div class="p2-lab-canvas"><canvas id="labHistImage" width="480" height="250"></canvas></div>
  <div class="p2-lab-panel">
    <div class="p2-field"><label for="labHistLow">输入下界 a <output id="labHistLowOut">8</output></label><input id="labHistLow" type="range" min="0" max="120" value="8"></div>
    <div class="p2-field"><label for="labHistHigh">输入上界 b <output id="labHistHighOut">160</output></label><input id="labHistHigh" type="range" min="100" max="255" value="160"></div>
    <div class="p2-lab-status" id="labHistStatus">正在加载图像…</div>
    <p class="p2-lab-note">这是教学用线性映射实现；OpenCV 中用 <code>convertTo()</code> 或 <code>LUT()</code>，8-bit 结果会饱和截断。</p>
  </div>
</div>''',
    boundary=[
        ("过曝剪裁不可恢复", "高光已经变成 255 的像素，任何拉伸/均衡都不能变回细节；欠曝压成 0 同理。先看直方图两端是否堆积。"),
        ("增强会放大噪声", "暗部提亮前先看噪点；如果主要问题是颗粒噪声，先评估 02 的滤波，再决定是否增强。"),
        ("CLAHE 不是万能", "clipLimit 太大或 tile 太小会块状化；参数要结合目标尺度和噪声水平调整。"),
    ],
    transfer="手机拍合同一半在阴影里：先看直方图是否双峰重叠，再比较 CLAHE 与 04 的自适应阈值。",
    chain=["原图", "灰度化", "直方图诊断", "线性拉伸", "全局均衡", "CLAHE"],
    code=[
        ("all", "#include <opencv2/opencv.hpp>"),
        ("all", "int main() {"),
        ("all", '    cv::Mat src = cv::imread("room.jpg");'),
        ("all", "    if (src.empty()) return 1;"),
        ("1", "    cv::Mat gray, stretched, equalized, claheOut;"),
        ("1", "    cv::cvtColor(src, gray, cv::COLOR_BGR2GRAY);"),
        ("2", "    // 直方图：统计 256 档，hist 为 CV_32F"),
        ("2", "    int ch[] = {0}, sz[] = {256}; float rng[] = {0, 256}; const float* ranges[] = {rng};"),
        ("2", "    cv::Mat hist; cv::calcHist(&gray, 1, ch, cv::Mat(), hist, 1, sz, ranges);"),
        ("3", "    // 线性拉伸：把 [a, b] 映射到 [0, 255]"),
        ("3", "    double a = 20.0, b = 180.0;"),
        ("3", "    gray.convertTo(stretched, CV_8U, 255.0 / (b - a), -a * 255.0 / (b - a));"),
        ("4", "    cv::equalizeHist(gray, equalized);"),
        ("5", "    cv::Ptr<cv::CLAHE> clahe = cv::createCLAHE(2.5, cv::Size(8, 8));"),
        ("5", "    clahe->apply(gray, claheOut);"),
        ("all", '    cv::imwrite("gray.png", gray); cv::imwrite("stretched.png", stretched);'),
        ("all", '    cv::imwrite("equalized.png", equalized); cv::imwrite("clahe.png", claheOut);'),
        ("all", "    return 0;"),
        ("all", "}"),
    ],
    quiz=("夜间道路：路灯附近很亮、远处很暗，想看清远处行人的局部细节。应该优先比较全局均衡还是 CLAHE？",
          "优先比较 CLAHE：不同区域光照差异明显，全局均衡对整幅图用同一映射，远处暗区未必改善；但 CLAHE 也可能放大暗部噪声，要同时检查行人区域与背景副作用。若远处像素已经压成 0，则任何增强都无法恢复。"),
    cw='''
<h2>配套课件（dip19）</h2>
<p>本页讲灰度化、直方图与对比度增强，可对照南京大学《数字图像处理》课件的以下内容（PDF，点击在新标签页打开）：</p>
<ul>
<li><a href="../dip19/Ch02.pdf#page=28" target="_blank" rel="noopener">第 2 讲 · 空间域图像增强（I）：基本灰度变换与直方图处理<span class="cw-meta">从第 28 页开始：基本灰度变换、对比度拉伸；第 54 页起：灰度直方图与双峰直方图选阈值</span></a></li>
<li><a href="../dip19/Ch03.pdf#page=4" target="_blank" rel="noopener">第 3 讲 · 空间域图像增强（II）：直方图均衡、匹配与局部增强<span class="cw-meta">第 4 页起：直方图均衡化；第 43 页起：局部直方图处理；第 46 页起：直方图统计量与局部增强</span></a></li>
</ul>
<p class="cw-note">课件提供公式推导与更多例子；本页的交互实验用于观察参数变化对直方图和图像的影响。</p>''',
))

# ---------------------------------------------------------------- 02
LESSONS.append(dict(
    num="02", file="02-filtering.html", short="滤波与降噪",
    eyebrow="02 · DENOISING",
    title="夜间零件图：去噪，但别抹掉孔口和边缘",
    intro="相机在低光下拍到的零件同时有细碎颗粒噪声和传输坏点。降噪的目标不是“最平滑”，而是让孔径、边缘和后续测量仍然可靠。",
    taskline="真实任务：低光工位照片混有高斯颗粒 + 椒盐坏点；目标是在保留孔口、棱边的同时把噪声压下去。",
    hero_img="assets/img/tasks/part/01-noisy.jpg",
    hero_alt="带高斯颗粒与椒盐噪声的机械零件灰度图",
    goal_img="assets/img/tasks/part/04-median.jpg",
    goal_text="目标：脉冲坏点消失，孔口与棱边仍清晰；核越大不一定越好。",
    steps=[
        L("① 输入", "带噪零件图", "assets/img/tasks/part/01-noisy.jpg",
          "颗粒状灰雾 + 零星纯黑/纯白点。",
          "高斯噪声叠加脉冲（椒盐）噪声。",
          "先识别噪声形态，再选滤波器。",
          "只看“脏”就上大核，会把孔口边缘一起抹掉。",
          {"x": 20, "y": 18, "w": 55, "h": 60, "label": "噪声与边缘"}),
        L("② 诊断", "放大看：颗粒 vs 脉冲", "assets/img/tasks/part/01b-zoom.jpg",
          "连续分布的灰度颗粒，和孤立的极黑/极白点。",
          "高斯噪声服从连续分布；椒盐噪声是极值脉冲。",
          "高斯滤波适合连续噪声；中值滤波对脉冲不敏感。",
          "表面纹理也是“灰度波动”，不能全当噪声。",
          {"x": 22, "y": 12, "w": 56, "h": 72, "label": "局部 3× 放大"}),
        L("③ 均值", "均值 5×5：一起平均", "assets/img/tasks/part/02-mean.jpg",
          "颗粒变软，但孔口和棱边也变糊；黑白点变成灰斑。",
          "5×5 邻域取平均，脉冲被摊到周围。",
          "最简单、可解释的平滑。",
          "不区分噪声与边缘；对椒盐只是稀释，没有真正去除。",
          {"x": 35, "y": 25, "w": 40, "h": 50, "label": "边缘变糊"}),
        L("④ 高斯", "高斯 5×5：中心权重更大", "assets/img/tasks/part/03-gaussian.jpg",
          "比均值自然一些，但黑白点仍在。",
          "按距离加权平均，离中心越近权重越大。",
          "高斯噪声下比均值更好保留结构。",
          "仍是线性平均，脉冲噪声会被保留成灰斑。",
          {"x": 35, "y": 25, "w": 40, "h": 50, "label": "脉冲仍在"}),
        L("⑤ 中值", "中值 5×5：排序取中间", "assets/img/tasks/part/04-median.jpg",
          "黑白点消失，孔口和棱边仍然清晰。",
          "邻域 25 个值排序后取第 13 个，极端值被直接丢弃。",
          "椒盐/脉冲噪声的首选；保边性优于线性平均。",
          "核太大也会吃掉小孔、细纹；高密度椒盐可能残留。",
          {"x": 35, "y": 25, "w": 40, "h": 50, "label": "脉冲被去除"}),
        L("⑥ 双边", "双边：保边但更慢", "assets/img/tasks/part/05-bilateral.jpg",
          "边缘保持不错，但细颗粒仍在，计算更慢。",
          "同时按空间距离和灰度差加权：差太多的邻居不参与平均。",
          "需要保边且噪声以高斯为主时可考虑。",
          "参数敏感、耗时长；灰度差小的噪声与纹理难区分。",
          {"x": 30, "y": 25, "w": 45, "h": 50, "label": "保边代价"}),
        L("⑦ 结果", "结果：中值 5×5 胜出", "assets/img/tasks/part/06-result.jpg",
          "孔口、圆孔和边缘可辨，脉冲点已去除。",
          "针对“脉冲 + 颗粒混合”选择中值，并保留 5×5 核。",
          "用下游任务（孔径/边缘）验收，而不是只看干净。",
          "如果噪声以高斯为主，中值可能不如高斯/双边自然。",
          {"x": 35, "y": 25, "w": 40, "h": 50, "label": "可交付结果"}),
    ],
    decision_q="同一张含噪图，三种线性/非线性滤波怎么选？",
    options=[
        dict(name="均值滤波", badge="慎用", img="assets/img/tasks/part/02-mean.jpg",
             verdict="对椒盐只是稀释，且边缘明显变糊；只适合快速平滑连续噪声，不能作为保边去噪方案。"),
        dict(name="高斯滤波", badge="连续噪声", img="assets/img/tasks/part/03-gaussian.jpg",
             verdict="适合高斯颗粒噪声；对脉冲无效，会留下灰斑。核越大越平滑，也越糊。"),
        dict(name="中值滤波", badge="脉冲首选", img="assets/img/tasks/part/04-median.jpg", default=1,
             verdict="椒盐/脉冲噪声首选；核越大去噪越强，但小孔和细纹也会被吃掉。本例 5×5 在去脉冲与保边之间较平衡。"),
    ],
    lab="kernel", lab_title="原理放大镜：3×3 窗口滑过像素格，中心值怎么算出来",
    lab_desc="切换均值 / 高斯 / 中值，点击播放核滑动：窗口每移动一次，9 个邻域值按对应规则算出中心像素的新值。",
    lab_html='''
<div class="p2-lab-grid" data-lab="kernel">
  <div class="p2-lab-canvas"><canvas id="labKernel" width="730" height="330"></canvas></div>
  <div class="p2-lab-panel">
    <div class="p2-field"><label for="labKernelMethod">滤波方法</label><select id="labKernelMethod"><option value="mean">均值（9 个值求平均）</option><option value="gauss">高斯（1-2-1 / 2-4-2 / 1-2-1）</option><option value="median">中值（排序取第 5 个）</option></select></div>
    <button class="p2-btn primary" id="labKernelPlay" type="button">▶ 播放核滑动</button>
    <div class="p2-lab-status" id="labKernelStatus">正在准备像素网格…</div>
    <p class="p2-lab-note">OpenCV 中对应 <code>blur()</code>、<code>GaussianBlur()</code>、<code>medianBlur()</code>；边界像素按复制边界处理。</p>
  </div>
</div>''',
    boundary=[
        ("噪声形态决定工具", "椒盐/脉冲 → 中值；高斯颗粒 → 高斯/双边；必须保边且噪声不强 → 双边。噪声与目标纹理同尺度时，局部滤波无解，需要换思路。"),
        ("核大小是取舍", "3×3 保细节、5×5 去噪更强；大核会抹掉小孔、细纹和字符笔画。"),
        ("用下游任务验收", "如果后面要测孔径或找边缘，评价滤波结果时检查边缘位置有没有偏移、小孔有没有被吃掉。"),
    ],
    transfer="夜间道路图去噪后送边缘检测（03）与霍夫车道线（07）：先降噪，再谈边缘连续性。",
    chain=["带噪原图", "噪声诊断", "均值 5×5", "高斯 5×5", "中值 5×5", "双边", "中值结果"],
    code=[
        ("all", "#include <opencv2/opencv.hpp>"),
        ("all", "int main() {"),
        ("all", '    cv::Mat src = cv::imread("part.png", cv::IMREAD_GRAYSCALE);'),
        ("all", "    if (src.empty()) return 1;"),
        ("2", "    cv::Mat mean, gauss, median, bilateral;"),
        ("2", "    cv::blur(src, mean, cv::Size(5, 5));"),
        ("3", "    cv::GaussianBlur(src, gauss, cv::Size(5, 5), 1.4);"),
        ("4", "    cv::medianBlur(src, median, 5);          // 核必须是大于 1 的奇数"),
        ("5", "    cv::bilateralFilter(src, bilateral, 7, 55, 55);"),
        ("all", '    cv::imwrite("mean.png", mean); cv::imwrite("gauss.png", gauss);'),
        ("all", '    cv::imwrite("median.png", median); cv::imwrite("bilateral.png", bilateral);'),
        ("all", "    return 0;"),
        ("all", "}"),
    ],
    quiz=("一张扫描文档上有少量黑白随机点，同时有很细的文字笔画。你会优先测试哪种滤波？为什么还不能直接定案？",
          "优先测试中值滤波：它对孤立极值脉冲不敏感，比均值/高斯更可能保留笔画边缘。但不能直接定案，因为细笔画本身也是局部极端像素，较大的中值核可能把笔画一起抹掉；应比较 3×3/5×5，并用 OCR 或笔画连续性验证。"),
    cw='''
<h2>配套课件（dip19）</h2>
<p>本页讲滤波与降噪，可对照南京大学《数字图像处理》课件的以下内容（PDF，点击在新标签页打开）：</p>
<ul>
<li><a href="../dip19/Ch04.pdf#page=14" target="_blank" rel="noopener">第 4 讲 · 空间域图像增强（III）：空间滤波、平滑滤波与统计排序滤波<span class="cw-meta">第 14 页起：平滑空间滤波器；第 19 页起：统计排序滤波器与中值滤波；第 21 页起：锐化与梯度</span></a></li>
<li><a href="../dip19/Ch10.pdf#page=8" target="_blank" rel="noopener">第 10 讲 · 图像复原：噪声模型与去噪滤波<span class="cw-meta">第 8 页起：高斯噪声、脉冲（椒盐）噪声等模型；第 24 页起：均值滤波；第 34 页起：统计排序滤波；第 47 页起：自适应局部降噪</span></a></li>
</ul>
<p class="cw-note">课件中的噪声模型与滤波公式可作为延伸阅读；本页实验侧重同一张图上不同滤波器的效果对比。</p>''',
))

# ---------------------------------------------------------------- 03
LESSONS.append(dict(
    num="03", file="03-edge-detection.html", short="边缘检测",
    eyebrow="03 · EDGE DETECTION",
    title="手机斜拍合同：找到四个角并摆正",
    intro="纸张斜放在木桌上，边缘和木纹都会产生“变化”。真实任务不是找所有边缘，而是从边缘和轮廓里确认纸张的四条边、四个角，再把它拉正。",
    taskline="真实任务：把斜拍的合同/票据变成正面扫描件；关键不是“找出所有边缘”，而是找对纸张四条边。",
    hero_img="assets/img/tasks/doc/00-original.jpg",
    hero_alt="一张写有 CAP 4453 的白纸斜放在深色木桌上",
    goal_img="assets/img/tasks/doc/06-warped.jpg",
    goal_text="目标：四角定位 → 透视矫正为正面矩形；本页四角由 OpenCV 轮廓 + 多边形逼近自动检出。",
    steps=[
        L("① 输入", "斜拍合同", "assets/img/tasks/doc/00-original.jpg",
          "纸张是梯形，四条边都可见；桌面木纹也有明暗变化。",
          "透视导致矩形在图像中变成四边形。",
          "先明确要找的是“纸张四边”，不是所有边缘。",
          "桌沿、阴影、木纹都可能产生干扰边缘。",
          {"x": 5, "y": 7, "w": 88, "h": 86, "label": "纸张四边形"}),
        L("② 预处理", "灰度化 + 高斯平滑", "assets/img/tasks/doc/01-gray-blur.jpg",
          "颜色消失，细碎木纹被压平，纸边的大变化保留。",
          "先转灰度，再用 5×5 高斯降低噪声与纹理。",
          "边缘检测对噪声和细纹敏感，先平滑能减少假边缘。",
          "核太大会把纸边也模糊，Canny 反而漏检。",
          {"x": 5, "y": 7, "w": 88, "h": 86, "label": "纸边保留"}),
        L("③ 梯度", "Sobel 梯度幅值", "assets/img/tasks/doc/02-gradient.jpg",
          "纸边、文字、木纹都变亮；纸边是一条连续亮带。",
          "Sobel 横向/纵向差分合成梯度幅值，亮 = 变化强。",
          "边缘就是亮度变化快的地方，梯度给出候选。",
          "梯度图很粗、很脏，不能直接当最终边缘。",
          {"x": 5, "y": 7, "w": 88, "h": 86, "label": "纸边响应"}),
        L("④ Canny", "Canny：细线 + 双阈值", "assets/img/tasks/doc/03-canny.jpg",
          "边缘变细，桌面木纹只剩零散短线，纸边基本连续。",
          "NMS 只保留梯度方向局部最大；双阈值 + 滞后连接保留强边及与强边相连的弱边。",
          "Canny 输出更干净的单像素边缘，适合后续找轮廓。",
          "低阈值过高纸边会断，过低则满屏纹理；阈值需按图调。",
          {"x": 5, "y": 7, "w": 88, "h": 86, "label": "纸边轮廓"}),
        L("⑤ 筛选", "轮廓 + 四边形筛选", "assets/img/tasks/doc/04-contours.jpg",
          "灰色是候选轮廓；青色是面积最大、近似四边形的纸张轮廓。",
          "findContours 找外轮廓 → approxPolyDP 多边形逼近 → 按面积/凸性/4 个顶点筛选。",
          "Canny 不知道哪条边属于纸；几何约束把“像纸的轮廓”挑出来。",
          "背景有书/桌沿也可能围成四边形；需要面积、长宽比、角度等约束。",
          {"x": 5, "y": 7, "w": 88, "h": 86, "label": "选中纸张轮廓"}),
        L("⑥ 角点", "四个角点按顺序编号", "assets/img/tasks/doc/05-corners.jpg",
          "P1 左上、P2 右上、P3 右下、P4 左下。",
          "按坐标和与差排序，保证透视变换的源点与目标点一一对应。",
          "角点顺序错了，矫正结果会翻转或扭曲。",
          "角点偏移几个像素，矫正后文字就会歪斜/模糊。",
          {"x": 5, "y": 7, "w": 88, "h": 86, "label": "四角顺序"}),
        L("⑦ 结果", "透视变换：梯形 → 矩形", "assets/img/tasks/doc/06-warped.jpg",
          "纸张被拉正，文字行水平，桌面被裁掉。",
          "getPerspectiveTransform 求 3×3 单应矩阵，warpPerspective 重采样。",
          "后续 OCR/阅读需要正视、无透视的页面。",
          "分辨率、光照、模糊仍在；此步只解决几何。",
          {"x": 8, "y": 6, "w": 84, "h": 84, "label": "正视结果"}),
    ],
    decision_q="同样是“找边缘”，Sobel、Scharr、Canny 输出有什么不同？",
    options=[
        dict(name="Sobel 梯度", badge="粗候选", img="assets/img/tasks/doc/02-gradient.jpg",
             verdict="一阶梯度，给出粗边缘和方向；适合做候选或方向分析，不适合直接交付细边。"),
        dict(name="Scharr 梯度", badge="方向更稳", img="assets/img/tasks/doc/02b-scharr.jpg",
             verdict="重新设计 3×3 权重，旋转对称性/方向精度更好；噪声大时比 Sobel 稳，但仍是粗梯度。"),
        dict(name="Canny", badge="细边首选", img="assets/img/tasks/doc/03-canny.jpg", default=1,
             verdict="平滑 + 梯度 + NMS + 双阈值 + 滞后连接，输出细而连续的边缘；参数多，需要按图调阈值。"),
    ],
    lab="profile", lab_title="原理放大镜：边缘在一维剖面上是什么样",
    lab_desc="拖动模糊程度与噪声强度：灰度剖面越模糊，一阶导数峰越矮越宽；噪声越强，二阶导数越先被淹没。",
    lab_html='''
<div class="p2-lab-grid" data-lab="profile">
  <div class="p2-lab-canvas"><canvas id="labProfile" width="640" height="300"></canvas></div>
  <div class="p2-lab-panel">
    <div class="p2-field"><label for="labProfileBlur">边缘模糊程度 <output id="labProfileBlurOut">1</output></label><input id="labProfileBlur" type="range" min="1" max="6" step="0.5" value="1"></div>
    <div class="p2-field"><label for="labProfileNoise">噪声强度 <output id="labProfileNoiseOut">0</output></label><input id="labProfileNoise" type="range" min="0" max="40" value="0"></div>
    <div class="p2-lab-status" id="labProfileStatus">正在生成灰度剖面…</div>
    <p class="p2-lab-note">教学用一维模型；真实图像是二维梯度 + NMS + 滞后阈值，但“求导放大噪声”的直觉相同。</p>
  </div>
</div>''',
    boundary=[
        ("Canny 不知道语义", "它只找亮度变化；桌沿、阴影、文字都可能成边。找纸张需要轮廓 + 几何筛选，找车道线需要 ROI + 方向约束。"),
        ("参数与平滑的取舍", "低/高阈值过低→满屏纹理边；过高→纸边断开。先平滑可压噪声，但核太大也会糊掉弱边。"),
        ("像素坐标不是毫米", "机械零件测量还需要标定板、镜头畸变控制与亚像素定位；边缘图只是中间结果。"),
    ],
    transfer="机械零件：ROI 裁切 → 灰度 + 平滑 → Canny → 轮廓/测量；道路车道线：ROI → Canny → 霍夫（07）。",
    chain=["原图", "灰度 + 高斯", "Sobel 梯度", "Canny", "轮廓/四边形筛选", "四角排序", "透视校正"],
    code=[
        ("all", "#include <opencv2/opencv.hpp>"),
        ("all", "int main() {"),
        ("all", '    cv::Mat src = cv::imread("doc.jpg");'),
        ("all", "    if (src.empty()) return 1;"),
        ("1", "    cv::Mat gray, blur, edges;"),
        ("1", "    cv::cvtColor(src, gray, cv::COLOR_BGR2GRAY);"),
        ("1", "    cv::GaussianBlur(gray, blur, cv::Size(5, 5), 1.2);"),
        ("2", "    cv::Mat gx, gy, mag;"),
        ("2", "    cv::Sobel(blur, gx, CV_32F, 1, 0, 3);"),
        ("2", "    cv::Sobel(blur, gy, CV_32F, 0, 1, 3);"),
        ("2", "    cv::magnitude(gx, gy, mag);"),
        ("3", "    cv::Canny(blur, edges, 45, 130);"),
        ("4", "    std::vector<std::vector<cv::Point>> contours;"),
        ("4", "    cv::findContours(edges, contours, cv::RETR_EXTERNAL, cv::CHAIN_APPROX_SIMPLE);"),
        ("4", "    // 选面积最大且 approxPolyDP 后为 4 个顶点的轮廓（示意，需加面积/凸性筛选）"),
        ("4", "    auto c = *std::max_element(contours.begin(), contours.end(),"),
        ("4", "        [](auto& a, auto& b){ return cv::contourArea(a) < cv::contourArea(b); });"),
        ("4", "    std::vector<cv::Point> quad; cv::approxPolyDP(c, quad, 0.02 * cv::arcLength(c, true), true);"),
        ("5", "    // 将 quad 4 点按 左上/右上/右下/左下 排序后，构造透视变换"),
        ("6", "    cv::Point2f dst[4] = {{0,0},{560,0},{560,720},{0,720}};"),
        ("6", "    cv::Mat M = cv::getPerspectiveTransform(srcPts, dst);"),
        ("6", "    cv::Mat warped; cv::warpPerspective(src, warped, M, cv::Size(560, 720));"),
        ("all", '    cv::imwrite("edges.png", edges); cv::imwrite("warped.png", warped);'),
        ("all", "    return 0;"),
        ("all", "}"),
    ],
    quiz=("Canny 输出中有一段弱边缘紧挨着强边缘，另一段同样强度的弱边缘孤立存在。双阈值和滞后连接后，哪一段更可能保留？",
          "与强边缘连通的弱边缘更可能保留；孤立弱边缘通常被抑制。这里的“连通”是边缘邻接关系，不是语义上判断它们属于同一物体。"),
    cw='''
<h2>配套课件（dip19）</h2>
<p>本页讲 Sobel、Scharr 与 Canny 边缘检测，可对照南京大学《数字图像处理》课件的以下内容（PDF，点击在新标签页打开）：</p>
<ul>
<li><a href="../dip19/Ch13.pdf#page=39" target="_blank" rel="noopener">第 13 讲 · 图像分割：边缘模型、梯度、Sobel 与 Canny<span class="cw-meta">第 40 页起：边缘模型与一阶/二阶导数；第 52 页起：图像梯度；第 61 页：Sobel 算子；第 75 页起：高级边缘检测；第 91 页起：Canny；第 98 页起：滞后阈值</span></a></li>
<li><a href="../dip19/Ch04.pdf#page=34" target="_blank" rel="noopener">第 4 讲 · 空间域图像增强（III）：一阶导数锐化与 Sobel 梯度<span class="cw-meta">第 34 页起：利用梯度的大小锐化；第 36 页起：Sobel 梯度模板</span></a></li>
<li><a href="../dip19/Ch14.pdf#page=28" target="_blank" rel="noopener">第 14 讲 · 图像分割：边缘连接与边界检测<span class="cw-meta">第 29 页起：利用全局性质连接边缘；第 30 页起：霍夫变换</span></a></li>
</ul>
<p class="cw-note">课件按“边缘模型 → 梯度算子 → Canny 五步”展开，与本页的观察实验和真实任务步骤可以互相对照。</p>''',
))

# ---------------------------------------------------------------- 04
LESSONS.append(dict(
    num="04", file="04-thresholding.html", short="阈值分割",
    eyebrow="04 · THRESHOLDING",
    title="手机拍合同：一边亮一边暗，怎么把字分出来",
    intro="同一张合同，左边光线足、右边落在阴影里。固定阈值把右边整片判成文字或背景，字直接消失。任务：把文字从纸面分出来，给 OCR 做前处理。",
    taskline="真实任务：光照左亮右暗的合同页，需要得到可读的二值文字掩膜；固定阈值和 Otsu 都会失败。",
    hero_img="assets/img/tasks/text/00-original.jpg",
    hero_alt="模拟手机拍摄的合同页：左侧明亮、右侧明显偏暗",
    goal_img="assets/img/tasks/text/06-clean.png",
    goal_text="目标：右侧文字完整保留、背景干净；输出黑底白字掩膜（THRESH_BINARY_INV）。",
    steps=[
        L("① 输入", "手机拍合同（模拟光照不均）", "assets/img/tasks/text/00-original.jpg",
          "左边亮、右边暗，中间还有一道阴影。",
          "同一张白纸在画面中亮度差很大。",
          "先观察光照分布，不要直接套固定阈值。",
          "这是合成教学图（模拟拍摄光照），不是实拍。",
          {"x": 55, "y": 8, "w": 40, "h": 84, "label": "暗部文字"}),
        L("② 诊断", "灰度化 + 列平均亮度", "assets/img/tasks/text/02-profile.jpg",
          "左图灰度；右侧曲线从左到右明显下降。",
          "列平均亮度量化了“左亮右暗”。",
          "全局直方图会把两段亮度混在一起，局部差异要看位置。",
          "只看一个全局阈值会忽略位置。",
          {"x": 62, "y": 8, "w": 36, "h": 76, "label": "亮度剖面"}),
        L("③ 失败", "固定阈值 T=128：右侧整片变白", "assets/img/tasks/text/03-fixed.png",
          "左侧文字正常；右侧几乎整块白色，文字被背景吞没。",
          "右侧背景灰度约 90 < 128，被当成前景；文字与背景分不开。",
          "固定阈值假设全图光照一致。",
          "阈值调高/调低都救不了：全局一个 T 无法同时适配左右。",
          {"x": 48, "y": 8, "w": 48, "h": 84, "label": "右侧文字丢失"}),
        L("④ Otsu", "Otsu 自动阈值 T=168：仍然失败", "assets/img/tasks/text/04-otsu.png",
          "Otsu 找到 168，右侧依然整片白/大面积误检。",
          "Otsu 只最大化全局类间方差；光照不均时直方图双峰重叠。",
          "自动选 T 不等于能处理光照不均。",
          "Otsu 适合干净的双峰直方图，不是所有图的万能钥匙。",
          {"x": 48, "y": 8, "w": 48, "h": 84, "label": "仍失败"}),
        L("⑤ 局部阈值", "自适应阈值：每个位置一个 T(x,y)", "assets/img/tasks/text/05-adaptive.png",
          "右侧文字回来了，笔画完整；背景基本干净。",
          "对每个像素取邻域均值（blockSize=41）再减常数 C=14 作为局部阈值。",
          "光照缓慢变化时，局部均值能近似背景亮度。",
          "blockSize 太小会把笔画内部也当背景；C 太大/太小会断笔或留噪。",
          {"x": 48, "y": 8, "w": 48, "h": 84, "label": "文字恢复"}),
        L("⑥ 结果", "形态学闭运算补小断裂", "assets/img/tasks/text/06-clean.png",
          "细笔画更连续，孤立小白点减少。",
          "2×2 闭运算填补 1 像素级小缝；输出为黑底白字掩膜。",
          "OCR 前处理需要连续笔画；注意前景极性（THRESH_BINARY_INV）。",
          "核过大把相邻笔画粘在一起；闭运算不能修复大面积缺失。",
          {"x": 8, "y": 8, "w": 84, "h": 84, "label": "OCR-ready 掩膜"}),
    ],
    decision_q="同一张光照不均的合同，三种阈值策略怎么选？",
    options=[
        dict(name="固定阈值", badge="均匀光照", img="assets/img/tasks/text/03-fixed.png",
             verdict="光照均匀、背景干净时最快最稳；光照一变就整片失败。工业固定光源工位仍常用。"),
        dict(name="Otsu", badge="双峰直方图", img="assets/img/tasks/text/04-otsu.png",
             verdict="直方图明显双峰时能自动选 T；光照不均时双峰重叠，仍会失败。"),
        dict(name="自适应阈值", badge="光照不均首选", img="assets/img/tasks/text/05-adaptive.png", default=1,
             verdict="局部光照不均时首选；blockSize 要大于笔画宽度，C 控制灵敏度；代价是参数更多、可能放大噪声。"),
    ],
    lab="threshold", lab_title="原理放大镜：固定 / Otsu / 自适应阈值同图对比",
    lab_desc="在 320×240 的合同灰度图上实时切换三种策略；固定阈值可拖动 T，观察右侧何时整片变成白色。",
    lab_html='''
<div class="p2-lab-grid" data-lab="threshold">
  <div class="p2-lab-canvas"><canvas id="labThreshold" width="664" height="290"></canvas></div>
  <div class="p2-lab-panel">
    <div class="p2-field"><label for="labThresholdMethod">阈值方法</label><select id="labThresholdMethod"><option value="fixed">固定阈值（可调 T）</option><option value="otsu">Otsu 自动阈值</option><option value="adaptive">自适应阈值（局部均值）</option></select></div>
    <div class="p2-field"><label for="labThresholdValue">固定阈值 T <output id="labThresholdOut">128</output></label><input id="labThresholdValue" type="range" min="20" max="240" value="128"></div>
    <div class="p2-lab-status" id="labThresholdStatus">正在加载灰度图…</div>
    <p class="p2-lab-note">教学用局部均值阈值；OpenCV 的 <code>adaptiveThreshold</code> 常用 <code>ADAPTIVE_THRESH_GAUSSIAN_C</code>，blockSize 必须是大于 1 的奇数。</p>
  </div>
</div>''',
    boundary=[
        ("固定阈值不是落后", "工业固定工位光照稳定、背景干净时，固定阈值/Otsu 更快、更易解释和调试；不要为了复杂而复杂。"),
        ("Otsu 的前提", "直方图应明显双峰、目标与背景灰度可分；光照不均、双峰重叠时 Otsu 也会失败。"),
        ("阈值不是分割的全部", "灰度高度重叠时，应转向颜色、纹理、区域生长或学习型分割；阈值化也不会自动矫正透视，需要先做 03 的摆正。"),
    ],
    transfer="固定光源零件分拣：灰度化 → 固定阈值/Otsu → 连通域统计（06）→ 按面积/位置筛选。",
    chain=["原图", "灰度 + 亮度剖面", "固定阈值（失败）", "Otsu（仍失败）", "自适应阈值", "形态学清理"],
    code=[
        ("all", "#include <opencv2/opencv.hpp>"),
        ("all", "int main() {"),
        ("all", '    cv::Mat src = cv::imread("contract.jpg", cv::IMREAD_GRAYSCALE);'),
        ("all", "    if (src.empty()) return 1;"),
        ("2", "    cv::Mat fixedMask, otsuMask, adaptiveMask;"),
        ("2", "    cv::threshold(src, fixedMask, 128, 255, cv::THRESH_BINARY_INV);"),
        ("3", "    double t = cv::threshold(src, otsuMask, 0, 255, cv::THRESH_BINARY_INV | cv::THRESH_OTSU);"),
        ("4", "    // blockSize 必须是大于 1 的奇数；C 从局部均值中减去"),
        ("4", "    cv::adaptiveThreshold(src, adaptiveMask, 255, cv::ADAPTIVE_THRESH_GAUSSIAN_C,"),
        ("4", "                          cv::THRESH_BINARY_INV, 41, 14);"),
        ("5", "    cv::Mat clean;"),
        ("5", "    cv::morphologyEx(adaptiveMask, clean, cv::MORPH_CLOSE, cv::getStructuringElement(cv::MORPH_RECT, cv::Size(2, 2)));"),
        ("all", '    cv::imwrite("fixed.png", fixedMask); cv::imwrite("otsu.png", otsuMask);'),
        ("all", '    cv::imwrite("adaptive.png", adaptiveMask); cv::imwrite("clean.png", clean);'),
        ("all", "    return 0;"),
        ("all", "}"),
    ],
    quiz=("若后续 findContours 需要白色目标、黑色背景，而阈值结果恰好相反，应优先检查什么？",
          "检查使用的是 THRESH_BINARY 还是 THRESH_BINARY_INV，确认前景极性。不要先用形态学参数去补救一个极性相反的掩膜。"),
    cw='''
<h2>配套课件（dip19）</h2>
<p>本页讲固定阈值、Otsu 与自适应阈值，可对照南京大学《数字图像处理》课件的以下内容（PDF，点击在新标签页打开）：</p>
<ul>
<li><a href="../dip19/Ch02.pdf#page=62" target="_blank" rel="noopener">第 2 讲 · 空间域图像增强（I）：双峰直方图选阈值<span class="cw-meta">第 62 页起：用直方图两峰之间的谷地作为阈值分割前景与背景</span></a></li>
<li><a href="../dip19/Ch13.pdf#page=72" target="_blank" rel="noopener">第 13 讲 · 图像分割：阈值化与边缘阈值示例<span class="cw-meta">第 72–73 页：梯度幅值阈值化；第 98–99 页：Canny 双阈值与滞后连接</span></a></li>
</ul>
<p class="cw-note">课件没有展开 Otsu 与自适应阈值（局部阈值）的具体算法，这两部分以本页实验和 OpenCV 实践为准。</p>''',
))

# ---------------------------------------------------------------- 05
LESSONS.append(dict(
    num="05", file="05-morphology.html", short="形态学",
    eyebrow="05 · MORPHOLOGY",
    title="零件掩膜太脏：开运算去噪点，闭运算补孔洞",
    intro="阈值之后，掩膜里总有孤立小白点、小孔、窄缝断裂和细线。形态学用一个小“模具”在图上滑动，按形状清理——但核的大小必须和目标尺度匹配。",
    taskline="真实任务：清理二值掩膜，让后续连通域计数稳定；去噪点、填小孔、接窄缝，同时保留细线、不把相邻对象粘在一起。",
    hero_img="assets/img/tasks/mask/00-mask.png",
    hero_alt="含小白点、小孔、断缝和细线的合成二值掩膜",
    goal_img="assets/img/tasks/mask/04-result.png",
    goal_text="目标：噪点消失、小孔填上、细线保留；粘连分离要靠距离变换/分水岭，不是加大闭运算核。",
    steps=[
        L("① 输入", "含噪点/孔洞/断缝的二值掩膜", "assets/img/tasks/mask/00-mask.png",
          "小白点、圆孔、断开的横线、两块几乎相接的矩形。",
          "二值掩膜：白 = 前景，黑 = 背景。",
          "先诊断形状问题类型，再选开/闭/腐蚀/膨胀。",
          "这是合成教学掩膜；真实掩膜还要先做好阈值分割。",
          {"x": 55, "y": 20, "w": 35, "h": 60, "label": "噪点/断缝/细线"}),
        L("② 开运算", "开运算（7×7）：去掉小白点", "assets/img/tasks/mask/01-open.png",
          "孤立小白点消失，大块形状基本保持，细线变细。",
          "先腐蚀（小白点被吃掉）再膨胀（大块恢复）。",
          "开运算适合去小白点、毛刺、细连接。",
          "核大于细线宽度时，细线会被直接删除。",
          {"x": 55, "y": 20, "w": 35, "h": 60, "label": "小白点被清除"}),
        L("③ 闭运算", "闭运算（5×5）：填小孔、接窄缝", "assets/img/tasks/mask/02-close.png",
          "小孔被填上，断开的横线接上；但两块相邻矩形也被连成一块。",
          "先膨胀（缝隙/孔洞被填）再腐蚀（外轮廓恢复）。",
          "闭运算适合填小孔、接小断裂。",
          "也会把相邻对象粘在一起，计数/分割任务要特别小心。",
          {"x": 8, "y": 45, "w": 40, "h": 45, "label": "相邻对象被粘连"}),
        L("④ 反例", "核过大（13×13）：细线被吃掉", "assets/img/tasks/mask/03-too-big.png",
          "细横线消失，断缝变大，形状细节丢失。",
          "结构元素尺度超过目标尺度，腐蚀阶段直接把细结构删掉。",
          "核大小不是越大越干净。",
          "形态学不理解“零件”，只看结构元素覆盖范围内的前景。",
          {"x": 60, "y": 35, "w": 32, "h": 18, "label": "细线被删"}),
        L("⑤ 结果", "先开后闭：去噪 + 补孔，保留细线", "assets/img/tasks/mask/04-result.png",
          "小白点没了，小孔填上，细线保留，两块相邻矩形仍分开。",
          "小核开运算去噪 → 小核闭运算补孔/接缝。",
          "按问题组合操作，用最小必要核。",
          "若两个零件真的粘连，闭运算不是分离工具，应考虑距离变换/分水岭。",
          {"x": 55, "y": 20, "w": 35, "h": 60, "label": "清理后掩膜"}),
    ],
    decision_q="面对不同形状问题，开运算、闭运算、腐蚀怎么选？",
    options=[
        dict(name="开运算", badge="去噪点", img="assets/img/tasks/mask/01-open.png", default=1,
             verdict="去小白点、毛刺、细连接；先腐蚀后膨胀，大块基本保持。核不能大于要保留的细结构。"),
        dict(name="闭运算", badge="补孔/接缝", img="assets/img/tasks/mask/02-close.png",
             verdict="填小黑孔、接窄缝；先膨胀后腐蚀，但可能把相邻对象粘连，计数前要检查连通域数量。"),
        dict(name="腐蚀", badge="整体变细", img="assets/img/tasks/mask/03-too-big.png",
             verdict="让前景整体变细/缩小；可去掉小连通域，但会让目标变小甚至消失，不能自动恢复。"),
    ],
    lab="morph", lab_title="原理放大镜：切换操作与核大小，观察掩膜怎么变",
    lab_desc="在 320×200 的二值掩膜上实时执行腐蚀/膨胀/开/闭，同时显示连通域数量变化。",
    lab_html='''
<div class="p2-lab-grid" data-lab="morph">
  <div class="p2-lab-canvas"><canvas id="labMorph" width="664" height="246"></canvas></div>
  <div class="p2-lab-panel">
    <div class="p2-field"><label for="labMorphOp">形态学操作</label><select id="labMorphOp"><option value="erode">腐蚀 Erode</option><option value="dilate">膨胀 Dilate</option><option value="open" selected>开运算 Open</option><option value="close">闭运算 Close</option></select></div>
    <div class="p2-field"><label for="labMorphKernel">结构元素（椭圆）</label><select id="labMorphKernel"><option value="3">3 × 3</option><option value="5" selected>5 × 5</option><option value="7">7 × 7</option><option value="11">11 × 11</option></select></div>
    <div class="p2-lab-status" id="labMorphStatus">正在加载二值掩膜…</div>
    <p class="p2-lab-note">OpenCV 对应 <code>getStructuringElement()</code> + <code>erode()/dilate()/morphologyEx()</code>。</p>
  </div>
</div>''',
    boundary=[
        ("先确认前景极性", "OpenCV 形态学默认对高值（白色）操作。黑字白底时，腐蚀会让黑字变粗——因为黑色区域是低值，腐蚀取邻域最小值反而向外扩张。"),
        ("核的形状与尺寸", "矩形/十字/椭圆对细线、角点的效果不同；尺寸要以噪点尺度和目标最小结构为依据，而不是凭视觉随意选。"),
        ("粘连不是闭运算的活", "两个对象已经粘在一起时，继续加闭运算核只会更粘；应先做实例分离（距离变换/分水岭）或改善分割。"),
    ],
    transfer="文档 OCR：二值化 → 小核开运算去孤立噪点 → 闭运算补断裂笔画 → 连通域/版面分析；核太大可能破坏细字体。",
    chain=["二值掩膜", "开运算 7×7", "闭运算 5×5", "核过大 13×13（反例）", "先开后闭结果"],
    code=[
        ("all", "#include <opencv2/opencv.hpp>"),
        ("all", "int main() {"),
        ("all", '    cv::Mat mask = cv::imread("mask.png", cv::IMREAD_GRAYSCALE);'),
        ("all", "    if (mask.empty()) return 1;"),
        ("2", "    cv::Mat kOpen = cv::getStructuringElement(cv::MORPH_ELLIPSE, cv::Size(7, 7));"),
        ("2", "    cv::Mat opened; cv::morphologyEx(mask, opened, cv::MORPH_OPEN, kOpen);"),
        ("3", "    cv::Mat kClose = cv::getStructuringElement(cv::MORPH_ELLIPSE, cv::Size(5, 5));"),
        ("3", "    cv::Mat closed; cv::morphologyEx(opened, closed, cv::MORPH_CLOSE, kClose);"),
        ("4", "    cv::Mat tooBig; cv::morphologyEx(mask, tooBig, cv::MORPH_OPEN,"),
        ("4", "        cv::getStructuringElement(cv::MORPH_ELLIPSE, cv::Size(13, 13)));"),
        ("all", '    cv::imwrite("opened.png", opened); cv::imwrite("closed.png", closed);'),
        ("all", '    cv::imwrite("too_big.png", tooBig);'),
        ("all", "    return 0;"),
        ("all", "}"),
    ],
    quiz=("对黑字白底的二值图执行腐蚀，为什么你看到的黑色文字可能反而变粗？",
          "灰度腐蚀取邻域最小值。黑字是低值、白底是高值时，黑色区域会向外扩展。常见“腐蚀使目标变小”的说法默认白色是前景，因此必须先明确前景极性。"),
    cw='''
<h2>配套课件（dip19）</h2>
<p>本页讲腐蚀、膨胀、开运算与闭运算，可对照南京大学《数字图像处理》第 16 讲“形态学处理”的以下内容（PDF，点击在新标签页打开）：</p>
<ul>
<li><a href="../dip19/Ch16.pdf#page=12" target="_blank" rel="noopener">第 16 讲 · 形态学处理：腐蚀与膨胀<span class="cw-meta">第 13 页起：腐蚀；第 17 页起：膨胀；第 15–16 页：不同尺寸结构元素的去连接线例子</span></a></li>
<li><a href="../dip19/Ch16.pdf#page=22" target="_blank" rel="noopener">第 16 讲 · 形态学处理：开操作与闭操作<span class="cw-meta">第 22 页起：开/闭操作定义；第 29 页：开闭对比；第 31–33 页：指纹去噪例子</span></a></li>
<li><a href="../dip19/Ch16.pdf#page=40" target="_blank" rel="noopener">第 16 讲 · 形态学处理：基本形态学算法<span class="cw-meta">第 43 页：边界提取；第 45 页起：孔洞填充；第 51 页起：连通分量提取；第 57 页起：凸包</span></a></li>
</ul>
<p class="cw-note">课件中的指纹去噪、边界提取等例子，可以帮助理解本页“结构元素尺度与目标尺度匹配”的问题。</p>''',
))

# ---------------------------------------------------------------- 06
LESSONS.append(dict(
    num="06", file="06-components-contours.html", short="连通域与轮廓",
    eyebrow="06 · SHAPE ANALYSIS",
    title="传送带零件计数：从掩膜到对象、面积与轮廓",
    intro="二值掩膜只是一堆白色像素。要回答“有几个、各在哪里、面积多大、哪个不合格”，需要把像素变成对象：连通域负责统计区域，轮廓负责描述边界。",
    taskline="真实任务：对零件二值掩膜计数、按面积筛掉噪点、测量外接框；同时识别“粘连导致漏计”。",
    hero_img="assets/img/tasks/parts/00-mask.png",
    hero_alt="含多个零件形状、一个粘连对和几个小噪点的合成二值掩膜",
    goal_img="assets/img/tasks/parts/05-measure.png",
    goal_text="目标：7 个连通域 → 面积筛选后保留 7 个 → 编号/外接框/最小面积矩形；注意左下两个圆粘成一个区域。",
    steps=[
        L("① 输入", "二值掩膜（含噪点与粘连）", "assets/img/tasks/parts/00-mask.png",
          "几块白色区域 + 几个小白点；左下两个圆粘在一起。",
          "阈值后的前景掩膜。",
          "先确认掩膜质量，再谈统计。",
          "粘连/断裂会让对象数不等于真实零件数。",
          {"x": 18, "y": 52, "w": 25, "h": 30, "label": "粘连的两个圆"}),
        L("② 标记", "连通域标记：每个区域一个编号", "assets/img/tasks/parts/01-labels.png",
          "每个相连白色区域被染成不同颜色并编号。",
          "从种子点向外扩展（BFS/DFS），8 连通把斜对角也算相连。",
          "连通域把像素区域变成可统计的对象。",
          "两个零件粘在一起会共用一个编号；噪点也会占一个编号。",
          {"x": 18, "y": 52, "w": 25, "h": 30, "label": "一个编号 = 一个连通域"}),
        L("③ 统计", "connectedComponentsWithStats：面积/外接框/质心", "assets/img/tasks/parts/02-stats.png",
          "每个编号出现外接框和面积 A；小噪点面积只有 29。",
          "stats 返回 [x, y, w, h, area]，centroids 返回质心坐标。",
          "面积、位置、宽高比都是后续筛选和计数的依据。",
          "面积是像素数，不是毫米；测量需要标定。",
          {"x": 55, "y": 8, "w": 38, "h": 30, "label": "面积/外接框"}),
        L("④ 筛选", "按面积过滤噪点", "assets/img/tasks/parts/03-filtered.png",
          "面积 < 400 的小噪点被置灰，保留 7 个区域。",
          "按 stats.area 过滤；噪点不再参与计数。",
          "形态学去不掉的残留噪点可用面积筛选。",
          "面积阈值也可能误删小零件；需按实际尺寸设定。",
          {"x": 55, "y": 8, "w": 38, "h": 30, "label": "保留 7 个区域"}),
        L("⑤ 轮廓", "findContours：沿边界走一圈", "assets/img/tasks/parts/04-contours.png",
          "绿色线条沿每个区域边界闭合，孔洞边界也被保留。",
          "轮廓是一串有顺序的边界点；RETR_TREE 同时给出外轮廓和孔洞。",
          "要周长、形状、圆度、多边形逼近时用轮廓。",
          "轮廓来自掩膜，掩膜断裂/粘连会直接传给轮廓。",
          {"x": 55, "y": 25, "w": 30, "h": 30, "label": "边界与孔洞"}),
        L("⑥ 结果", "计数 + 外接框 + 最小面积矩形", "assets/img/tasks/parts/05-measure.png",
          "7 个框与编号；左下两个圆被框成一个大框。",
          "轮廓 + minAreaRect/面积/周长；计数 = 7 个连通域。",
          "把统计结果转成可交付的计数与尺寸。",
          "实际是 8 个零件却只数到 7：粘连导致漏计，应先做实例分离。",
          {"x": 18, "y": 52, "w": 25, "h": 30, "label": "粘连漏计"}),
    ],
    decision_q="要“数一数/量一量”时，连通域和轮廓怎么分工？",
    options=[
        dict(name="连通域统计", badge="数量/面积", img="assets/img/tasks/parts/02-stats.png",
             verdict="要数量、面积、位置、质心：直接 connectedComponentsWithStats；输出是每个区域的统计表。"),
        dict(name="轮廓分析", badge="边界/形状", img="assets/img/tasks/parts/04-contours.png",
             verdict="要边界长度、凹凸、孔洞层级、形状像不像：findContours + 面积/周长/圆度/多边形逼近。"),
        dict(name="先连通域再轮廓", badge="推荐组合", img="assets/img/tasks/parts/05-measure.png", default=1,
             verdict="先连通域计数筛选，再对保留区域提取轮廓测量；注意粘连对象先分离，否则一个连通域会被当成一个零件。"),
    ],
    lab="cc", lab_title="原理放大镜：连通域标签如何从种子点扩散",
    lab_desc="点击播放标记，观察 BFS 如何给每个连通区域编号；切换 4/8 连通，看斜对角接触是否被合并。",
    lab_html='''
<div class="p2-lab-grid" data-lab="cc">
  <div class="p2-lab-canvas"><canvas id="labCC" width="664" height="246"></canvas></div>
  <div class="p2-lab-panel">
    <div class="p2-field"><label for="labCCConn">邻接规则</label><select id="labCCConn"><option value="8" selected>8 连通（含对角）</option><option value="4">4 连通（上下左右）</option></select></div>
    <button class="p2-btn primary" id="labCCPlay" type="button">▶ 播放标记</button>
    <div class="p2-lab-status" id="labCCStatus">正在加载掩膜…</div>
    <p class="p2-lab-note">OpenCV 对应 <code>connectedComponentsWithStats()</code> 与 <code>findContours()</code>。</p>
  </div>
</div>''',
    boundary=[
        ("一个连通域 ≠ 一个零件", "两个零件接触/粘连时会被标成同一个 label；面积阈值只能筛选区域，不能把区域拆开。需要先改善分割或做距离变换/分水岭。"),
        ("4 连通 vs 8 连通", "斜对角接触的两个像素：4 连通算两组，8 连通算一组。选择要符合目标对象的实际连接方式。"),
        ("像素面积不是物理尺寸", "stats.area 是像素数；换算成毫米需要相机标定/已知尺寸参照，还要控制镜头畸变与拍摄姿态。"),
    ],
    transfer="文档版面：连通域筛小噪点与字符候选，按位置/尺寸组织文本块；笔画粘连会合并字符，需要谨慎选邻接与尺度。",
    chain=["二值掩膜", "连通域标记", "stats 统计", "面积筛选", "findContours", "minAreaRect 测量"],
    code=[
        ("all", "#include <opencv2/opencv.hpp>"),
        ("all", "int main() {"),
        ("all", '    cv::Mat mask = cv::imread("mask.png", cv::IMREAD_GRAYSCALE);'),
        ("all", "    if (mask.empty()) return 1;"),
        ("2", "    cv::Mat labels, stats, centroids;"),
        ("2", "    int n = cv::connectedComponentsWithStats(mask, labels, stats, centroids, 8, CV_32S);"),
        ("3", "    for (int i = 1; i < n; ++i) {"),
        ("3", "        int area = stats.at<int>(i, cv::CC_STAT_AREA);"),
        ("3", "        if (area < 400) continue;              // 面积筛选"),
        ("4", "        cv::Mat comp = (labels == i);           // 取出单个区域"),
        ("5", "        std::vector<std::vector<cv::Point>> contours;"),
        ("5", "        cv::findContours(comp, contours, cv::RETR_EXTERNAL, cv::CHAIN_APPROX_SIMPLE);"),
        ("6", "        cv::RotatedRect box = cv::minAreaRect(contours[0]);"),
        ("6", "        double perimeter = cv::arcLength(contours[0], true);"),
        ("6", "        double area2 = cv::contourArea(contours[0]);"),
        ("all", "        // 输出 i, area, box, perimeter, area2 ..."),
        ("3", "    }"),
        ("all", "    return 0;"),
        ("all", "}"),
    ],
    quiz=("两个零件在二值掩膜中已经粘成一片，连通域结果只有一个 label。继续修改 stats 的面积阈值能把它们分开吗？",
          "不能。面积阈值只能筛选已经得到的区域，无法把一个连通区域自动拆成两个对象。需要先改善分割或做实例分离（如距离变换结合分水岭），再重新做连通域分析。"),
    cw='''
<h2>配套课件（dip19）</h2>
<p>本页讲连通域、轮廓与形状分析，可对照南京大学《数字图像处理》课件的以下内容（PDF，点击在新标签页打开）：</p>
<ul>
<li><a href="../dip19/Ch16.pdf#page=40" target="_blank" rel="noopener">第 16 讲 · 形态学处理：连通分量提取、边界与凸包<span class="cw-meta">第 51 页起：连通分量提取算法（4/8 邻接）；第 43 页：边界提取；第 57 页起：凸包</span></a></li>
<li><a href="../dip19/Ch14.pdf#page=10" target="_blank" rel="noopener">第 14 讲 · 图像分割：区域处理与边界多边形近似<span class="cw-meta">第 11 页起：已知起点与终点的边界曲线拟合、多边形近似（第 11–27 页）</span></a></li>
<li><a href="../dip19/Ch17.pdf#page=4" target="_blank" rel="noopener">第 17 讲 · 目标识别：模式、决策论方法与形状描述<span class="cw-meta">第 4 页起：模式与模式类、定量描述符（长度、面积、纹理等）与匹配</span></a></li>
</ul>
<p class="cw-note">课件偏重形态学视角的连通分量与边界；OpenCV 的 connectedComponentsWithStats、findContours、approxPolyDP 等 API 用法以本页实践为准。</p>''',
))

# ---------------------------------------------------------------- 07
LESSONS.append(dict(
    num="07", file="07-hough.html", short="霍夫变换",
    eyebrow="07 · HOUGH TRANSFORM",
    title="车载前视：从边缘点里找出左右车道线候选",
    intro="路面、树木、建筑都在产生边缘。霍夫变换不要求车道线连续，而是让边缘点“投票”：同一条直线上的点会在参数空间相交。",
    taskline="真实任务：车载前视图里找左右车道线候选；输出只是几何候选，不等于车道语义理解。",
    hero_img="assets/img/tasks/road/00-original.jpg",
    hero_alt="前视道路照片：天空、树木、房屋与带车道线的路面",
    goal_img="assets/img/tasks/road/05-lanes.jpg",
    goal_text="目标：ROI 内 Canny 边缘 → Hough 投票 → 按斜率/位置筛选左右车道候选（绿色/橙色）。",
    steps=[
        L("① 输入", "道路原图", "assets/img/tasks/road/00-original.jpg",
          "天空、树、房屋、车辆和路面都在；车道线只是其中一小部分。",
          "全图边缘很多，直接找线会满屏误检。",
          "先限定任务区域，再提取几何。",
          "霍夫找到的是“像直线的像素集合”，不是车道语义。",
          {"x": 20, "y": 45, "w": 60, "h": 50, "label": "车道线区域"}),
        L("② ROI", "梯形 ROI：只看前方路面", "assets/img/tasks/road/01-roi.jpg",
          "ROI 外被压暗，只保留前方路面。",
          "用梯形多边形 mask 限制后续处理范围。",
          "排除天空/树木/建筑，减少误检与计算量。",
          "ROI 太窄会裁掉近处车道线，太宽又放进干扰。",
          {"x": 10, "y": 52, "w": 80, "h": 46, "label": "ROI 梯形"}),
        L("③ 预处理", "灰度 + 高斯平滑", "assets/img/tasks/road/02-gray-blur.jpg",
          "ROI 内灰度图，路面颗粒被压平。",
          "灰度化后用 5×5 高斯降噪。",
          "Canny 对噪声敏感，先平滑。",
          "平滑太强会让远处虚线消失。",
          {"x": 10, "y": 52, "w": 80, "h": 46, "label": "路面灰度"}),
        L("④ 边缘", "Canny：路面标记变边缘点", "assets/img/tasks/road/03-canny.jpg",
          "白色虚线、路缘、接缝都变成边缘点。",
          "Canny 在 ROI 内提取单像素边缘。",
          "霍夫需要的是边缘点集合。",
          "阈值过高虚线断裂，过低接缝/纹理全进来。",
          {"x": 10, "y": 52, "w": 80, "h": 46, "label": "边缘点"}),
        L("⑤ 霍夫", "HoughLinesP：所有候选线段", "assets/img/tasks/road/04-hough.jpg",
          "很多黄色线段：有些沿车道，有些来自路缘/接缝/阴影。",
          "边缘点对 (ρ, θ) 累加器投票，峰值反投影为线段。",
          "即使虚线断开，同一方向的点仍能共同投票。",
          "阈值低→候选爆炸；阈值高→弱车道线漏检。",
          {"x": 10, "y": 45, "w": 80, "h": 52, "label": "候选线段"}),
        L("⑥ 结果", "按斜率/位置筛选左右车道候选", "assets/img/tasks/road/05-lanes.jpg",
          "绿色 = 左车道候选，橙色 = 右车道候选。",
          "按斜率范围与线段中点位置分左右，再按长度排序。",
          "几何约束把“像直线”变成“像车道”。",
          "弯道、护栏、阴影仍可能误检；真实系统还需多帧跟踪与语义。",
          {"x": 10, "y": 45, "w": 80, "h": 52, "label": "左右车道候选"}),
    ],
    decision_q="同样从边缘里找几何，输出该选哪一种？",
    options=[
        dict(name="HoughLines 标准直线", badge="整条直线", img="assets/img/tasks/road/04-hough.jpg",
             verdict="输出 (ρ, θ) 无限直线，适合需要全局直线模型/方向的场景；不能直接给出线段端点。"),
        dict(name="HoughLinesP 概率线段", badge="车道首选", img="assets/img/tasks/road/05-lanes.jpg", default=1,
             verdict="输出有限线段端点，可按长度/斜率/位置筛选，适合车道线、矩形边等任务。"),
        dict(name="只交付 Canny 边缘", badge="不完整", img="assets/img/tasks/road/03-canny.jpg",
             verdict="只有边缘点，没有几何模型；无法直接判断“哪条是左车道、哪条是右车道”，还需要后续拟合或投票。"),
    ],
    lab="hough", lab_title="原理放大镜：每个边缘点如何在参数空间画正弦并投票",
    lab_desc="点击开始投票：左侧边缘点逐个加入，右侧 (θ, ρ) 累加器逐渐变亮；拖动阈值看峰值如何变成直线。",
    lab_html='''
<div class="p2-lab-grid" data-lab="hough">
  <div class="p2-lab-canvas"><canvas id="labHough" width="680" height="284"></canvas></div>
  <div class="p2-lab-panel">
    <div class="p2-field"><label for="labHoughThreshold">投票阈值 <output id="labHoughThresholdOut">20</output></label><input id="labHoughThreshold" type="range" min="8" max="40" value="20"></div>
    <button class="p2-btn primary" id="labHoughPlay" type="button">▶ 开始投票</button>
    <div class="p2-lab-status" id="labHoughStatus">正在准备边缘点…</div>
    <p class="p2-lab-note">教学用简化累加器（θ 1°、ρ 1px）；OpenCV 用 <code>HoughLines()</code>/<code>HoughLinesP()</code>，分辨率与阈值参数含义相同。</p>
  </div>
</div>''',
    boundary=[
        ("阈值与分辨率的权衡", "累加器阈值低→假直线多；高→弱证据真实直线漏检。θ/ρ 分辨率越细，精度越高但累加器更大、更慢。"),
        ("候选 ≠ 语义", "霍夫只保证“很多边缘点落在同一条直线上”；道路接缝、护栏、阴影都能满足。车道线还需要 ROI、方向/位置约束、多帧跟踪。"),
        ("圆检测是三维投票", "HoughCircles 的圆心 (a,b) 与半径 r 都是未知量；固定 r 时是二维圆心投票。弧太短、干扰边缘多时仍会失效；圆孔呈椭圆时应先做透视矫正或改椭圆拟合。"),
    ],
    transfer="工件圆孔检测：灰度 + 降噪 → HoughCircles → 按半径/圆心距/ROI 筛选 → 标定换算尺寸；若目标轮廓清晰闭合，也可直接用轮廓/多边形逼近，不必为用霍夫而用霍夫。",
    chain=["原图", "ROI 梯形", "灰度 + 高斯", "Canny", "HoughLinesP 候选", "斜率/位置筛选"],
    code=[
        ("all", "#include <opencv2/opencv.hpp>"),
        ("all", "int main() {"),
        ("all", '    cv::Mat src = cv::imread("road.jpg");'),
        ("all", "    if (src.empty()) return 1;"),
        ("2", "    cv::Mat gray, blur, edges;"),
        ("2", "    cv::cvtColor(src, gray, cv::COLOR_BGR2GRAY);"),
        ("2", "    cv::GaussianBlur(gray, blur, cv::Size(5, 5), 1.2);"),
        ("3", "    cv::Canny(blur, edges, 50, 140);"),
        ("2", "    // ROI：只保留梯形路面区域（示意：用 fillPoly 构造 mask 后 bitwise_and）"),
        ("4", "    std::vector<cv::Vec4i> lines;"),
        ("4", "    cv::HoughLinesP(edges, lines, 1, CV_PI / 180, 30, 35, 12);"),
        ("5", "    for (auto& l : lines) {"),
        ("5", "        double slope = double(l[3] - l[1]) / (l[2] - l[0] + 1e-6);"),
        ("5", "        if (slope < -0.55 && slope > -2.4) { /* 左车道候选 */ }"),
        ("5", "        if (slope > 0.50 && slope < 1.7)  { /* 右车道候选 */ }"),
        ("5", "    }"),
        ("all", '    cv::imwrite("edges.png", edges);'),
        ("all", "    return 0;"),
        ("all", "}"),
    ],
    quiz=("一个圆孔在相机画面中呈现明显椭圆。继续扩大 HoughCircles 的半径范围，能从根本上解决吗？",
          "不能。半径范围只改变圆模型的搜索范围，无法让圆模型表达椭圆。需要先做平面透视矫正，或改用椭圆拟合等模型。"),
    cw='''
<h2>配套课件（dip19）</h2>
<p>本页讲霍夫直线与圆检测，可对照南京大学《数字图像处理》课件的以下内容（PDF，点击在新标签页打开）：</p>
<ul>
<li><a href="../dip19/Ch14.pdf#page=28" target="_blank" rel="noopener">第 14 讲 · 图像分割：全局处理与霍夫变换<span class="cw-meta">第 29 页起：利用全局性质连接边缘；第 30 页起：从 (a,b) 到 (ρ,θ) 参数空间、累加器与投票；第 35 页起：霍夫变换用于边缘连接；第 36–40 页：机场跑道检测实例</span></a></li>
<li><a href="../dip19/Ch13.pdf#page=91" target="_blank" rel="noopener">第 13 讲 · 图像分割：Canny 边缘检测<span class="cw-meta">第 91 页起：Canny 准则与五步流程，作为霍夫变换前的边缘提取</span></a></li>
</ul>
<p class="cw-note">课件用 (ρ,θ) 参数空间和机场跑道例子讲直线霍夫；本页实验补充了 HoughLinesP、HoughCircles 以及 OpenCV 参数的影响。</p>''',
))

# ---------------------------------------------------------------- 08
LESSONS.append(dict(
    num="08", file="08-template-matching.html", short="模板匹配",
    eyebrow="08 · TEMPLATE MATCHING",
    title="固定工位：拿一块模板，在截图里找目标",
    intro="已知目标长什么样、尺度和方向都稳定时，模板匹配是最直接的工具：把模板在图上逐格放一遍，算相似度。它很快，但只怕尺度、旋转、遮挡和光照变化。",
    taskline="真实任务：在固定工位界面截图里找重复出现的“橙色准星”图标；需要处理响应图峰值与重复框（NMS）。",
    hero_img="assets/img/tasks/ui/00-screen.jpg",
    hero_alt="合成工位界面截图：多个卡片图标，其中橙色圆形准星图标重复出现",
    goal_img="assets/img/tasks/ui/05-result.jpg",
    goal_text="目标：CCOEFF_NORMED 响应图 → 阈值 0.80 → 峰值提取 + NMS，保留 5 个目标框。",
    steps=[
        L("① 输入", "工位界面截图", "assets/img/tasks/ui/00-screen.jpg",
          "多个卡片图标；目标图标是橙色圆形准星，重复出现 5 次。",
          "搜索图 960×600；模板 56×56。",
          "外观固定、无旋转时，模板匹配很合适。",
          "这是合成界面示意图；真实截图可能有缩放/主题变化。",
          {"x": 22, "y": 14, "w": 62, "h": 72, "label": "待搜索界面"}),
        L("② 模板", "裁出 56×56 模板", "assets/img/tasks/ui/01-template.png",
          "模板只包含目标图标本身，避开文字与背景。",
          "从搜索图裁出固定尺寸的小图作为模板。",
          "模板要选“稳定外观”，不要把动态文字/阴影裁进去。",
          "模板越大越慢，且对局部变化越敏感；太小则区分度不足。",
          {"x": 10, "y": 12, "w": 78, "h": 76, "label": "模板（放大 4×）"}),
        L("③ 滑窗", "滑窗打分：响应图逐格填充", "assets/img/tasks/ui/02-response.jpg",
          "每个位置一个分数，亮区 = 更像模板；5 个图标附近都亮。",
          "matchTemplate(CCOEFF_NORMED) 在 (W-w+1)×(H-h+1) 个位置算归一化相关。",
          "把“找目标”变成“找响应图峰值”。",
          "响应图尺寸比原图小；坐标要加模板偏移换算回原图。",
          {"x": 22, "y": 12, "w": 66, "h": 76, "label": "响应热区"}),
        L("④ 峰值", "最大值位置 = 最佳匹配", "assets/img/tasks/ui/03-peak.jpg",
          "最高分 1.000 落在第一个目标图标上。",
          "minMaxLoc 找全局最大（SQDIFF 则找最小）。",
          "单目标定位只需一个全局极值。",
          "一次 minMaxLoc 只能给一个位置；多目标会漏。",
          {"x": 22, "y": 14, "w": 22, "h": 26, "label": "最佳位置"}),
        L("⑤ 候选", "阈值 0.80：大量相邻高分像素", "assets/img/tasks/ui/04-candidates.jpg",
          "同一图标周围出现一圈高分框，共 60 个候选像素。",
          "每个超过阈值的像素都产生一个候选框。",
          "响应图在峰值附近是一片高台，不是单点。",
          "不去重会重复计数；阈值过低误检、过高漏检。",
          {"x": 22, "y": 14, "w": 62, "h": 72, "label": "重复候选框"}),
        L("⑥ 结果", "非极大抑制：保留 5 个最终框", "assets/img/tasks/ui/05-result.jpg",
          "5 个目标图标各保留一个框，重复框被抑制。",
          "按分数排序，抑制与已选框重叠过大的候选（或取局部极大）。",
          "多目标检测需要峰值提取 + NMS。",
          "尺度缩小 20% / 旋转 15° / 遮挡会显著降分；此时要改多尺度或特征匹配。",
          {"x": 22, "y": 14, "w": 62, "h": 72, "label": "5 个匹配"}),
    ],
    decision_q="matchTemplate 的三种常用归一化方法怎么选？",
    options=[
        dict(name="SQDIFF_NORMED", badge="越小越好", img="assets/img/tasks/ui/03-peak.jpg",
             verdict="平方差归一化，越小越相似；对整体亮度/对比度变化敏感，适合模板与图像亮度一致时。"),
        dict(name="CCORR_NORMED", badge="怕亮度偏移", img="assets/img/tasks/ui/02-response.jpg",
             verdict="相关归一化，越大越好；对整体亮度偏移敏感，亮一点的区域分数容易偏高。"),
        dict(name="CCOEFF_NORMED", badge="默认首选", img="assets/img/tasks/ui/05-result.jpg", default=1,
             verdict="去均值相关归一化，越大越好；先减均值再算相关，能抵消统一亮度偏移，最常用。"),
    ],
    lab="match", lab_title="原理放大镜：模板滑窗、响应图与亮度偏移",
    lab_desc="点击播放滑窗，观察响应图逐行填充；切换方法、拖动整体亮度偏移，看 CCORR 与 CCOEFF 的差别。",
    lab_html='''
<div class="p2-lab-grid" data-lab="match">
  <div class="p2-lab-canvas"><canvas id="labMatch" width="620" height="236"></canvas></div>
  <div class="p2-lab-panel">
    <div class="p2-field"><label for="labMatchMethod">匹配方法</label><select id="labMatchMethod"><option value="ccoeff" selected>TM_CCOEFF_NORMED（越高越好）</option><option value="ccorr">TM_CCORR_NORMED（越高越好）</option><option value="sqdiff">TM_SQDIFF_NORMED（越低越好）</option></select></div>
    <div class="p2-field"><label for="labMatchOffset">整体亮度偏移 <output id="labMatchOffsetOut">0</output></label><input id="labMatchOffset" type="range" min="-40" max="40" value="0"></div>
    <button class="p2-btn primary" id="labMatchPlay" type="button">▶ 播放滑窗</button>
    <div class="p2-lab-status" id="labMatchStatus">正在准备小尺寸搜索图…</div>
    <p class="p2-lab-note">教学用小图实时计算；OpenCV 对应 <code>matchTemplate()</code> + <code>minMaxLoc()</code>，响应图尺寸为 (W-w+1)×(H-h+1)。</p>
  </div>
</div>''',
    boundary=[
        ("模板匹配的前提", "外观、尺度、方向稳定。尺度变化要加多尺度金字塔；旋转/透视/遮挡明显时，优先考虑特征匹配或检测模型。"),
        ("响应图不是原图", "响应图尺寸 (W-w+1)×(H-h+1)；峰值坐标要加模板偏移才能换回原图框。多目标要反复提取局部峰值并做 NMS。"),
        ("阈值要看数据分布", "同一阈值换一批光照/批次就可能误检或漏检；用不同批次、光照和背景的样本统计误检与漏检，不能凭一张演示图定阈值。"),
    ],
    transfer="截图找固定图标/Logo：估计尺度范围 → 多尺度匹配 → 候选坐标换算 → 合并重复框 → 结合周围文字/布局复核；任意旋转或遮挡时改用特征匹配。",
    chain=["搜索截图", "裁 56×56 模板", "CCOEFF 滑窗响应图", "峰值", "阈值 0.80 候选", "NMS 去重"],
    code=[
        ("all", "#include <opencv2/opencv.hpp>"),
        ("all", "int main() {"),
        ("all", '    cv::Mat screen = cv::imread("screen.png", cv::IMREAD_GRAYSCALE);'),
        ("all", '    cv::Mat tpl = cv::imread("template.png", cv::IMREAD_GRAYSCALE);'),
        ("all", "    if (screen.empty() || tpl.empty()) return 1;"),
        ("2", "    cv::Mat resp;"),
        ("2", "    cv::matchTemplate(screen, tpl, resp, cv::TM_CCOEFF_NORMED);"),
        ("3", "    double maxVal; cv::Point maxLoc;"),
        ("3", "    cv::minMaxLoc(resp, nullptr, &maxVal, nullptr, &maxLoc);"),
        ("4", "    // 多目标：阈值 + 局部极大 + NMS"),
        ("4", "    std::vector<cv::Rect> boxes;"),
        ("4", "    for (int y = 0; y < resp.rows; ++y) for (int x = 0; x < resp.cols; ++x)"),
        ("4", "        if (resp.at<float>(y, x) >= 0.80f)"),
        ("4", "            boxes.emplace_back(x, y, tpl.cols, tpl.rows);"),
        ("5", "    // 按响应分数排序后做贪心 NMS：保留高分框，抑制 IoU 过大的重复框"),
        ("5", "    // 最终每个目标保留一个框，坐标即 (x, y, tpl.cols, tpl.rows)"),
        ("all", "    return 0;"),
        ("all", "}"),
    ],
    quiz=("图中有 5 个相同图标，响应图却在每个图标周围产生许多相邻高分点。一次 minMaxLoc() 能找到 5 个吗？",
          "不能，一次只给出全局一个极值。要反复提取超过阈值的局部峰值，并抑制已选峰值周围响应；也可对候选框做 IoU-NMS。"),
    cw='''
<h2>配套课件（dip19）</h2>
<p>本页讲模板匹配，可对照南京大学《数字图像处理》第 17 讲“目标识别”的以下内容（PDF，点击在新标签页打开）：</p>
<ul>
<li><a href="../dip19/Ch17.pdf#page=13" target="_blank" rel="noopener">第 17 讲 · 目标识别：匹配与基于相关的匹配<span class="cw-meta">第 13 页起：匹配；第 29 页起：基于相关的匹配——模板中心遍历图像、计算归一化相关系数、寻找最大相关</span></a></li>
<li><a href="../dip19/Ch17.pdf#page=4" target="_blank" rel="noopener">第 17 讲 · 目标识别：模式、模式类与决策论方法<span class="cw-meta">第 4 页起：模式与模式类、定量描述符、最小距离分类器等背景</span></a></li>
</ul>
<p class="cw-note">课件从“相关匹配”的角度讲模板搜索；OpenCV 的六种 matchTemplate 方法、响应图坐标与 NMS 以本页实践为准。</p>''',
))


def render_step_buttons(steps):
    out = []
    for i, s in enumerate(steps):
        anno = json.dumps(s["anno"], ensure_ascii=False) if s["anno"] else ""
        out.append(
            f'<button class="p2-step" type="button" role="tab" data-step="{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" '
            f'data-img="{esc(s["img"])}" data-tag="{esc(s["tag"])}" data-label="{esc(s["label"])}" '
            f'data-see="{esc(s["see"])}" data-what="{esc(s["what"])}" data-why="{esc(s["why"])}" data-risk="{esc(s["risk"])}" data-anno="{esc(anno)}">'
            f'<img src="{esc(s["img"])}" alt="" loading="lazy"><span><b>{esc(s["label"])}</b><small>{esc(s["tag"])}</small></span></button>')
    return "\n      ".join(out)


def render_code(code):
    lines = []
    for st, text in code:
        lines.append(f'<span class="p2-code-line" data-step="{esc(st)}">{esc(text)}</span>')
    return "\n".join(lines)


def render_options(options):
    cards, js = [], []
    for i, o in enumerate(options):
        badge_cls = "p2-badge" if not o.get("bad") else "p2-badge bad"
        cards.append(
            f'<button class="p2-opt" type="button" data-default="{o.get("default", 0)}" data-img="{esc(o["img"])}" data-title="{esc(o["name"])}" data-alt="{esc(o["name"])} 结果" data-verdict="{esc(o["verdict"])}">'
            f'<img src="{esc(o["img"])}" alt="{esc(o["name"])} 输出" loading="lazy">'
            f'<span><b>{esc(o["name"])}<span class="{badge_cls}">{esc(o.get("badge", ""))}</span></b><small>{esc(o["verdict"])}</small></span></button>')
    return "\n      ".join(cards)


def render_page(ls, prev_l, next_l):
    num = ls["num"]
    steps_html = render_step_buttons(ls["steps"])
    first = ls["steps"][0]
    last = ls["steps"][-1]
    nav_prev = f'<a href="./{prev_l["file"]}">← {prev_l["num"]} {prev_l["short"]}</a>' if prev_l else ''
    nav_next = f'<a href="./{next_l["file"]}">{next_l["num"]} {next_l["short"]} →</a>' if next_l else '<a href="./09-capstone.html">09 综合任务 →</a>'
    chain = '<i>→</i>'.join(f'<span>{esc(c)}</span>' for c in ls["chain"])
    boundary = "\n".join(f'<div class="p2-mini"><h3>{esc(t)}</h3><p>{esc(p)}</p></div>' for t, p in ls["boundary"])
    q, a = ls["quiz"]
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0b1220">
<title>{esc(ls["title"])} · OpenCV 第二阶段</title>
<meta name="description" content="{esc(ls["taskline"])}">
<link rel="stylesheet" href="assets/css/phase2.css">
</head>
<body>
<header class="p2-top"><div class="p2-wrap">
  <div class="p2-crumb"><a href="./index.html">← 第二阶段目录</a><a href="../index.html">课程首页 ↑</a><a href="#courseware">配套课件 ↓</a></div>
  <div class="p2-crumb"><span class="p2-chip">{esc(ls["eyebrow"])}</span>{nav_prev}{nav_next}</div>
</div></header>
<main class="p2-wrap">
<section class="p2-hero">
  <div>
    <div class="p2-eyebrow">{esc(ls["eyebrow"])}</div>
    <h1>{esc(ls["title"])}</h1>
    <p>{esc(ls["intro"])}</p>
    <div class="p2-taskline"><strong>任务：</strong>{esc(ls["taskline"])}</div>
    <div class="p2-actions">
      <button class="p2-btn primary" type="button" data-play-task>▶ 播放整个处理过程</button>
      <a class="p2-btn ghost" href="#decision">先看工具怎么选</a>
      <a class="p2-btn ghost" href="#lab">看原理实验</a>
    </div>
    <div class="p2-goal"><img src="{esc(ls["goal_img"])}" alt="目标结果缩略图"><span>{esc(ls["goal_text"])}</span></div>
  </div>
  <div class="p2-hero-media"><span class="p2-tag">真实任务 · 第 {num} 课</span><img src="{esc(ls["hero_img"])}" alt="{esc(ls["hero_alt"])}"></div>
</section>

<section class="p2-section p2-theater" data-theater>
  <div class="p2-sec-head"><div><div class="p2-kicker">TASK THEATER · 一步一步看图</div><h2>任务剧场：从原图到结果</h2></div><p>点步骤可跳转；自动播放每步停留约 3.8 秒，随时暂停。开启“卷帘对比”后拖动舞台，可直接比较上一步与当前步。</p></div>
  <div class="p2-stepper" role="tablist" aria-label="处理步骤">
      {steps_html}
  </div>
  <div class="p2-theater-grid">
    <div>
      <div class="p2-stage" data-stage>
        <img class="p2-frame" data-frame src="{esc(first["img"])}" alt="{esc(first["label"])}">
        <img class="p2-frame p2-frame-before" data-before src="{esc(first["img"])}" alt="" aria-hidden="true">
        <div class="p2-anno" data-anno></div>
        <div class="p2-wipe-line"></div><div class="p2-wipe-knob">⇄</div>
      </div>
      <div class="p2-controls">
        <button class="p2-btn" type="button" data-prev>◀ 上一步</button>
        <button class="p2-btn primary" type="button" data-play aria-pressed="false">▶ 播放</button>
        <button class="p2-btn" type="button" data-next>下一步 ▶</button>
        <button class="p2-btn ghost" type="button" data-wipe>卷帘对比</button>
        <div class="p2-progress"><i data-progress></i></div>
        <span class="p2-count" data-count>1 / {len(ls["steps"])}</span>
      </div>
      <p class="p2-status" data-status aria-live="polite"></p>
    </div>
    <aside class="p2-caption" data-caption aria-live="polite">
      <span class="p2-step-tag" data-c-tag></span>
      <h3 data-c-title></h3>
      <dl>
        <div><dt>看什么</dt><dd data-c-see></dd></div>
        <div><dt>发生了什么</dt><dd data-c-what></dd></div>
        <div><dt>为什么用这个工具</dt><dd data-c-why></dd></div>
        <div><dt>边界 / 代价</dt><dd class="risk" data-c-risk></dd></div>
      </dl>
    </aside>
  </div>
  <details style="margin-top:12px"><summary style="cursor:pointer;color:var(--cyan);font-size:13px;font-weight:600">查看与当前步骤同步的 C++ / OpenCV 代码</summary>
  <pre class="p2-code" data-code><code>{render_code(ls["code"])}</code></pre></details>
  <noscript><p class="p2-lab-note">当前浏览器禁用了脚本：可逐个查看步骤帧文件，或使用支持 JavaScript 的浏览器播放任务剧场。</p></noscript>
</section>

<section class="p2-section" id="decision" data-decision>
  <div class="p2-sec-head"><div><div class="p2-kicker">DECISION POINT · 工具选择</div><h2>{esc(ls["decision_q"])}</h2></div><p>点卡片切换下方结果与判词：先看同一张输入在不同工具下的差别，再记“为什么不是它”。</p></div>
  <div class="p2-decision-grid">
      {render_options(ls["options"])}
  </div>
  <div class="p2-verdict">
    <img data-verdict-img src="{esc(ls["options"][0]["img"])}" alt="">
    <div><h3 data-verdict-title></h3><p data-verdict-text></p></div>
  </div>
</section>

<section class="p2-section" id="lab">
  <div class="p2-sec-head"><div><div class="p2-kicker">MECHANISM LAB · 原理放大镜</div><h2>{esc(ls["lab_title"])}</h2></div><p>{esc(ls["lab_desc"])}</p></div>
  {ls["lab_html"]}
</section>

<section class="p2-section">
  <div class="p2-sec-head"><div><div class="p2-kicker">BOUNDARIES & TRANSFER · 边界与迁移</div><h2>什么时候会失败？换一个场景还能用吗？</h2></div></div>
  <div class="p2-two-col">
    {boundary}
  </div>
  <p class="p2-lab-note"><strong>迁移任务：</strong>{esc(ls["transfer"])}</p>
</section>

<section class="p2-section">
  <div class="p2-sec-head"><div><div class="p2-kicker">RECAP & CHECK · 复盘与理解检查</div><h2>把这条流水线收进脑子</h2></div></div>
  <div class="p2-chain">{chain}</div>
  <div class="p2-quiz">
    <h3>理解检查</h3>
    <p>{esc(q)}</p>
    <details><summary>查看参考思路</summary><p>{esc(a)}</p></details>
  </div>
</section>

<section class="p2-section courseware-links" id="courseware">
{ls["cw"]}
</section>
</main>
<footer class="p2-footer"><div class="p2-wrap"><span>learn_opencv · 第二阶段 · 看图说话 + 一步一步处理完整</span><span>步骤帧由 OpenCV 生成；页面交互为教学简化实现，已标注差异。</span></div></footer>
<script src="assets/js/cv-core.js"></script>
<script src="assets/js/p2-theater.js"></script>
<script src="assets/js/p2-lab-data.js"></script>
<script src="assets/js/p2-labs.js"></script>
</body>
</html>
'''


def build():
    for i, ls in enumerate(LESSONS):
        prev_l = LESSONS[i - 1] if i > 0 else None
        next_l = LESSONS[i + 1] if i + 1 < len(LESSONS) else None
        html_out = render_page(ls, prev_l, next_l)
        with open(os.path.join(ROOT, ls["file"]), "w", encoding="utf-8", newline="\n") as f:
            f.write(html_out)
        print("wrote", ls["file"], len(html_out) // 1024, "KB")


if __name__ == "__main__":
    build()
