#include <opencv2/opencv.hpp>
#include <iostream>
#include <string>

static void report(const std::string& label, const cv::Mat& m)
{
    std::cout << label << ": data=" << static_cast<const void*>(m.data)
              << " rows=" << m.rows << " cols=" << m.cols
              << " step=" << m.step << " elemSize=" << m.elemSize()
              << " continuous=" << (m.isContinuous() ? "true" : "false") << '\n';
}

int main(int argc, char** argv)
{
    cv::Mat a;
    if (argc > 1) {
        a = cv::imread(argv[1], cv::IMREAD_COLOR);
        if (a.empty()) { std::cerr << "Cannot read image: " << argv[1] << '\n'; return 1; }
    } else {
        a = cv::Mat(240, 320, CV_8UC3, cv::Scalar(90, 120, 150));
        cv::circle(a, cv::Point(160, 120), 60, cv::Scalar(40, 80, 220), cv::FILLED);
    }

    std::cout << "=== 1. assignment vs clone ===\n";
    cv::Mat b = a;          // shallow copy: shares pixel buffer
    cv::Mat c = a.clone();  // deep copy: independent buffer
    report("a", a); report("b = a", b); report("c = a.clone()", c);
    std::cout << "b.data == a.data ? " << (b.data == a.data ? "true" : "false") << '\n';
    std::cout << "c.data == a.data ? " << (c.data == a.data ? "true" : "false") << '\n';

    const cv::Vec3b before = a.at<cv::Vec3b>(10, 10);
    b.at<cv::Vec3b>(10, 10) = cv::Vec3b(0, 0, 255);
    std::cout << "after b(10,10)=red, a(10,10) BGR = ("
              << static_cast<int>(a.at<cv::Vec3b>(10, 10)[0]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(10, 10)[1]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(10, 10)[2]) << ") (was "
              << static_cast<int>(before[0]) << ", " << static_cast<int>(before[1]) << ", "
              << static_cast<int>(before[2]) << ")\n";

    c.at<cv::Vec3b>(10, 10) = cv::Vec3b(0, 255, 0);
    std::cout << "after c(10,10)=green, a(10,10) BGR = ("
              << static_cast<int>(a.at<cv::Vec3b>(10, 10)[0]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(10, 10)[1]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(10, 10)[2]) << ")\n";

    std::cout << "\n=== 2. ROI view vs ROI clone ===\n";
    cv::Rect rect(40, 30, std::max(1, a.cols / 2), std::max(1, a.rows / 2));
    cv::Mat roi = a(rect);
    cv::Mat roiCopy = roi.clone();
    report("a", a); report("roi = a(rect)", roi); report("roiCopy = roi.clone()", roiCopy);
    std::cout << "roi.data - a.data = " << (roi.data - a.data) << " bytes\n";
    std::cout << "roi.step == a.step ? " << (static_cast<size_t>(roi.step) == static_cast<size_t>(a.step) ? "true" : "false") << '\n';
    std::cout << "roi.step == roi.cols * roi.elemSize() ? "
              << (static_cast<size_t>(roi.step) == static_cast<size_t>(roi.cols * roi.elemSize()) ? "true" : "false") << '\n';

    const cv::Vec3b oldRoi = roi.at<cv::Vec3b>(5, 5);
    roi.at<cv::Vec3b>(5, 5) = cv::Vec3b(255, 0, 0);
    std::cout << "after roi(5,5)=blue, a(rect.y+5, rect.x+5) BGR = ("
              << static_cast<int>(a.at<cv::Vec3b>(rect.y + 5, rect.x + 5)[0]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(rect.y + 5, rect.x + 5)[1]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(rect.y + 5, rect.x + 5)[2]) << ") (was "
              << static_cast<int>(oldRoi[0]) << ", " << static_cast<int>(oldRoi[1]) << ", "
              << static_cast<int>(oldRoi[2]) << ")\n";

    roiCopy.at<cv::Vec3b>(5, 5) = cv::Vec3b(0, 255, 255);
    std::cout << "after roiCopy(5,5)=yellow, a(rect.y+5, rect.x+5) BGR = ("
              << static_cast<int>(a.at<cv::Vec3b>(rect.y + 5, rect.x + 5)[0]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(rect.y + 5, rect.x + 5)[1]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(rect.y + 5, rect.x + 5)[2]) << ") (unchanged)\n";

    std::cout << "\n=== 3. copyTo into ROI vs clone ===\n";
    cv::Mat patch(20, 20, CV_8UC3, cv::Scalar(255, 255, 255));
    cv::Mat target = a.clone();
    patch.copyTo(target(cv::Rect(0, 0, 20, 20)));
    std::cout << "copyTo(target ROI): target(0,0) BGR = ("
              << static_cast<int>(target.at<cv::Vec3b>(0, 0)[0]) << ", "
              << static_cast<int>(target.at<cv::Vec3b>(0, 0)[1]) << ", "
              << static_cast<int>(target.at<cv::Vec3b>(0, 0)[2]) << "), a(0,0) BGR = ("
              << static_cast<int>(a.at<cv::Vec3b>(0, 0)[0]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(0, 0)[1]) << ", "
              << static_cast<int>(a.at<cv::Vec3b>(0, 0)[2]) << ")\n";
    return 0;
}
