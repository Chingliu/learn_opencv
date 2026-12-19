#include <opencv2/opencv.hpp>
#include <iostream>
#include <fstream>
#include <string>

static void printInfo(const std::string& label, const cv::Mat& m)
{
    if (m.empty()) { std::cout << label << ": empty\n"; return; }
    std::cout << label << ": " << m.cols << "x" << m.rows
              << " ch=" << m.channels() << " type=" << m.type()
              << " elemSize=" << m.elemSize() << " step=" << m.step
              << " bytes=" << m.total() * m.elemSize() << '\n';
}

static long long fileSize(const std::string& path)
{
    std::ifstream f(path.c_str(), std::ios::binary | std::ios::ate);
    return f ? static_cast<long long>(f.tellg()) : -1;
}

int main(int argc, char** argv)
{
    std::string path = (argc > 1) ? argv[1] : "sample.jpg";
    cv::Mat img = cv::imread(path, cv::IMREAD_COLOR);
    if (img.empty()) {
        std::cout << "Cannot read " << path << "; generating a 320x240 test image instead.\n";
        img = cv::Mat(240, 320, CV_8UC3, cv::Scalar(40, 120, 220));
        cv::circle(img, cv::Point(160, 120), 60, cv::Scalar(30, 220, 80), cv::FILLED);
        cv::imwrite("input_test.jpg", img);
        path = "input_test.jpg";
    }

    std::cout << "file: " << path << " (" << fileSize(path) << " bytes)\n";
    printInfo("imread COLOR (BGR)", img);

    cv::Mat grayByFlag = cv::imread(path, cv::IMREAD_GRAYSCALE);
    printInfo("imread GRAYSCALE", grayByFlag);
    cv::Mat unchanged = cv::imread(path, cv::IMREAD_UNCHANGED);
    printInfo("imread UNCHANGED", unchanged);

    cv::Mat gray;
    cv::cvtColor(img, gray, cv::COLOR_BGR2GRAY);
    printInfo("cvtColor BGR2GRAY", gray);

    cv::Mat small;
    cv::resize(gray, small, cv::Size(320, 240));
    printInfo("resize 320x240", small);

    cv::Mat rotated;
    cv::rotate(img, rotated, cv::ROTATE_90_CLOCKWISE);
    printInfo("rotate 90 clockwise", rotated);

    const bool okPng = cv::imwrite("phase1_gray.png", gray);
    const bool okJpg = cv::imwrite("phase1_gray.jpg", gray, std::vector<int>{cv::IMWRITE_JPEG_QUALITY, 85});
    const bool okSmall = cv::imwrite("phase1_small.png", small);
    const bool okRot = cv::imwrite("phase1_rotated.jpg", rotated);
    std::cout << "imwrite: png=" << okPng << " jpg=" << okJpg
              << " small=" << okSmall << " rotated=" << okRot << '\n';
    std::cout << "phase1_gray.png = " << fileSize("phase1_gray.png") << " bytes\n";
    std::cout << "phase1_gray.jpg = " << fileSize("phase1_gray.jpg") << " bytes\n";
    std::cout << "phase1_small.png = " << fileSize("phase1_small.png") << " bytes\n";
    std::cout << "phase1_rotated.jpg = " << fileSize("phase1_rotated.jpg") << " bytes\n";
    return 0;
}
