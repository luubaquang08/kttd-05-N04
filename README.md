Automation Test E2E — Website Nhà thuốc FPT Long Châu (longchau_autotest)Bộ kiểm thử tự động đầu-cuối (End-to-End / E2E) sử dụng Python, Pytest và Selenium WebDriver (Firefox) để kiểm thử luồng mua hàng từ bước tìm kiếm sản phẩm đến bước xác thực thanh toán (M1 -> M5) trên website nhathuoclongchau.com.vn.1. Cấu trúc thư mục dự ánlongchau_autotest/
├── screenshots/                # Tự động lưu ảnh bằng chứng (PASS_M1..M5 và FAIL_...)
├── tests/
│   └── test_longchau_e2e.py    # Kịch bản kiểm thử E2E xuyên suốt 5 giai đoạn (M1 -> M5)
├── venv/                       # Môi trường ảo Python (Pytest, Selenium, pytest-html)
├── junit.xml                   # Báo cáo chuẩn JUnit XML để import kết quả lên Jira AIO Tests
├── pytest.ini                  # Cấu hình mặc định của Pytest
├── report.html                 # Báo cáo trực quan dạng HTML độc lập (Self-contained)
└── README.md                   # Tài liệu hướng dẫn cài đặt và thực thi
2. Yêu cầu hệ thốngHệ điều hành: Ubuntu Linux (đã kiểm thử trên Ubuntu 24.04 LTS).Trình duyệt: Mozilla Firefox (hỗ trợ cả bản cài đặt qua apt lẫn /snap/firefox/current/usr/lib/firefox/firefox).Python: Phiên bản 3.12+ cùng môi trường ảo venv.3. Hướng dẫn cài đặt môi trường (Lần đầu)Nếu bạn clone dự án sang máy mới và chưa có thư mục venv, chạy các lệnh sau tại thư mục gốc longchau_autotest:# 1. Di chuyển vào thư mục dự án
cd ~/Downloads/kiemthu/longchau_autotest

# 2. Tạo và kích hoạt môi trường ảo Python
python3 -m venv venv
source venv/bin/activate

# 3. Cài đặt các thư viện kiểm thử cần thiết
pip install --upgrade pip
pip install pytest pytest-html selenium
4. Hướng dẫn chạy kiểm thửBước 1: Kích hoạt môi trường ảo venvMỗi khi mở cửa sổ Terminal mới, hãy đảm bảo bạn đã kích hoạt đúng môi trường ảo của dự án:cd ~/Downloads/kiemthu/longchau_autotest
source venv/bin/activate
(Khi kích hoạt thành công, đầu dòng lệnh sẽ hiển thị tiền tố (venv)).Bước 2: Chạy kịch bản E2E và xuất báo cáoSử dụng lệnh sau (kèm biến TMPDIR=~/tmp để tránh lỗi phân quyền thư mục tạm /tmp của Firefox Snap trên Ubuntu):mkdir -p ~/tmp
TMPDIR=~/tmp pytest tests/test_longchau_e2e.py -v -s --html=report.html --self-contained-html --junitxml=junit.xml
Ý nghĩa các tham số:-v: Hiển thị chi tiết tên từng hàm test đang chạy.-s: In trực tiếp nhật ký [DEBUG] và [EVIDENCE] ra màn hình Terminal theo thời gian thực.--html=report.html --self-contained-html: Xuất báo cáo kết quả dạng web gộp chung CSS/JS vào một file duy nhất.--junitxml=junit.xml: Xuất file kết quả chuẩn XML để import trực tiếp trạng thái Passed / Failed vào Test Cycle trên Jira AIO Tests.5. Luồng nghiệp vụ & Cơ chế thu thập bằng chứng (M1 -> M5)Kịch bản được thiết kế chạy ở chế độ DRY_RUN = True (dừng an toàn trước khi gửi OTP thật hoặc tạo đơn hàng ảo lên hệ thống) và tự động chụp màn hình tại từng cột mốc:Giai đoạnTên chặng kiểm thửNội dung xác minhẢnh bằng chứng (screenshots/)M1Tìm kiếm gợi ý tức thìMở trang chủ, nhập từ khóa từng ký tự kích hoạt Autocomplete và chọn sản phẩm.PASS_M1_Tim_kiem_goi_y_*.pngM2Chi tiết SP & Thêm giỏVào chi tiết SP (có cơ chế tự phục hồi Quick-Add nếu gặp WAF), bấm Chọn mua.PASS_M2_Them_vao_gio_hang_*.pngM3Cập nhật Giỏ hàngMở Giỏ hàng, bấm + tăng số lượng và kiểm tra tổng tiền cộng dồn chính xác.PASS_M3_Cap_nhat_gio_hang_*.pngM4Kiểm tra Ưu đãi / VoucherMở ngăn Ưu đãi, kiểm tra phản hồi & xác minh tổng tiền đơn hàng không bị sai lệch.PASS_M4_Kiem_tra_Voucher_*.pngM5Chốt chặn Thanh toán OTPBấm Mua hàng, xác minh hộp thoại nhập SĐT/OTP hoặc trang Thanh toán sẵn sàng.PASS_M5_Modal_Xac_thuc_OTP_*.pngLưu ý: Nếu kịch bản gặp lỗi ở bất kỳ bước nào, hệ thống sẽ tự động chụp ảnh màn hình tại thời điểm dừng với tiền tố FAIL_<Tên_chặng>_<Thời_gian>.png để phục vụ việc gắn bằng chứng khi tạo Bug trên Jira.6. Xem báo cáo & Import lên Jira AIO TestsXem báo cáo HTML: Mở trực tiếp file report.html bằng trình duyệt:xdg-open report.html
Cập nhật kết quả lên Jira AIO Tests:Vào Jira $\rightarrow$ AIO Tests $\rightarrow$ Cycles $\rightarrow$ chọn Cycle cần cập nhật.Bấm Import Results $\rightarrow$ chọn framework JUnit $\rightarrow$ tải lên file junit.xml.Đính kèm các ảnh trong thư mục screenshots/ vào phần Attachments / Evidence của lượt chạy tương ứng.