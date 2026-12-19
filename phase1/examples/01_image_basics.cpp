#include <algorithm>
#include <opencv2/opencv.hpp>
#include <iostream>
#include <iomanip>
#include <string>

static void printMatInfo(const std::string& name, const cv::Mat& m)
{
    std::cout << "\n[" << name << "]\n";
    if (m.empty()) {
        std::cout << "empty\n";
        return;
    }
    std::cout << "rows(height) = " << m.rows << '\n'
              << "cols(width)  = " << m.cols << '\n'
              << "channels     = " << m.channels() << '\n'
              << "depth        = " << m.depth() << '\n'
              << "type         = " << m.type() << '\n'
              << "elemSize     = " << m.elemSize() << " bytes\n"
              << "elemSize1    = " << m.elemSize1() << " bytes/channel\n"
              << "step         = " << m.step << " bytes/row\n"
              << "total        = " << m.total() << " pixels\n"
              << "data bytes   = " << m.total() * m.elemSize() << '\n'
              << "continuous   = " << (m.isContinuous() ? "true" : "false") << '\n';
}

int main(int argc, char** argv)
{
    cv::Mat image;
    if (argc > 1) {
        image = cv::imread(argv[1], cv::IMREAD_COLOR);
        if (image.empty()) {
            std::cerr << "Cannot read image: " << argv[1] << '\n';
            return 1;
        }
    } else {
        // 生成无需外部素材的 320x240 BGR 测试图。
        image = cv::Mat(240, 320, CV_8UC3, cv::Scalar(40, 120, 220));
        cv::rectangle(image, cv::Rect(40, 35, 100, 80),
                      cv::Scalar(220, 80, 30), cv::FILLED);
        cv::circle(image, cv::Point(220, 120), 48,
                   cv::Scalar(30, 220, 80), cv::FILLED);
        std::cout << "No input image: generated a test image.\n";
    }

    printMatInfo("original BGR image", image);

    const int x = image.cols / 2;
    const int y = image.rows / 2;
    const cv::Vec3b pixel = image.at<cv::Vec3b>(y, x);
    std::cout << "pixel at (x=" << x << ", y=" << y << ") BGR = ("
              << static_cast<int>(pixel[0]) << ", "
              << static_cast<int>(pixel[1]) << ", "
              << static_cast<int>(pixel[2]) << ")\n";

    cv::Mat gray;
    cv::cvtColor(image, gray, cv::COLOR_BGR2GRAY);
    printMatInfo("grayscale image", gray);
    std::cout << "gray pixel = "
              << static_cast<int>(gray.at<uchar>(y, x)) << '\n';

    cv::Mat resized;
    cv::resize(image, resized, cv::Size(image.cols / 2, image.rows / 2));
    printMatInfo("resized image", resized);

    // 浅拷贝：shared 与 image 指向同一底层像素数据。
    cv::Mat shared = image;
    // 深拷贝：independent 拥有独立像素数据。
    cv::Mat independent = image.clone();

    std::cout << "\nMemory relationship:\n"
              << "image.data       = " << static_cast<const void*>(image.data) << '\n'
              << "shared.data      = " << static_cast<const void*>(shared.data) << '\n'
              << "independent.data = " << static_cast<const void*>(independent.data) << '\n';

    // ROI 通常是共享原图数据的视图。clone 后才是独立副本。
    const int roiWidth = std::max(1, image.cols / 3);
    const int roiHeight = std::max(1, image.rows / 3);
    cv::Rect roiRect(0, 0, roiWidth, roiHeight);
    cv::Mat roiView = image(roiRect);
    cv::Mat roiCopy = roiView.clone();
    printMatInfo("ROI view", roiView);
    printMatInfo("ROI clone", roiCopy);

    // 修改 ROI 视图会改变原图；修改 clone 不会。
    const cv::Vec3b marker(0, 0, 255);
    roiView.at<cv::Vec3b>(0, 0) = marker;
    std::cout << "\nafter roiView(0,0) = red: image(0,0) BGR = ("
              << static_cast<int>(image.at<cv::Vec3b>(0, 0)[0]) << ", "
              << static_cast<int>(image.at<cv::Vec3b>(0, 0)[1]) << ", "
              << static_cast<int>(image.at<cv::Vec3b>(0, 0)[2]) << ")\n";
    roiCopy.at<cv::Vec3b>(0, 0) = cv::Vec3b(0, 255, 0);
    std::cout << "after roiCopy(0,0) = green: image(0,0) BGR = ("
              << static_cast<int>(image.at<cv::Vec3b>(0, 0)[0]) << ", "
              << static_cast<int>(image.at<cv::Vec3b>(0, 0)[1]) << ", "
              << static_cast<int>(image.at<cv::Vec3b>(0, 0)[2]) << ")\n";

    cv::Mat rotated;
    cv::rotate(image, rotated, cv::ROTATE_90_CLOCKWISE);
    printMatInfo("rotated 90 clockwise", rotated);

    if (!cv::imwrite("phase1_gray.png", gray) ||
        !cv::imwrite("phase1_resized.png", resized) ||
        !cv::imwrite("phase1_roi.png", roiCopy) ||
        !cv::imwrite("phase1_rotated.png", rotated)) {
        std::cerr << "Failed to write one or more output images.\n";
        return 2;
    }
    std::cout << "\nWrote phase1_gray.png, phase1_resized.png, phase1_roi.png, phase1_rotated.png\n";
    return 0;
}
