# Truyện AI Audio

## Cài đặt
Yêu cầu Python 3.10+.

```bash
python -m pip install beautifulsoup4
python server.py
```

Mở http://localhost:8765 trong Chrome/Edge.

## Cách dùng
1. Tìm truyện qua Google trong giao diện, sao chép URL chương vào ô URL.
2. Nhấn Mở chương. Nếu trang chặn tải, dán nội dung vào ô văn bản gốc.
3. Nhập API key của Gemini hoặc một dịch vụ tương thích OpenAI, chỉnh model/endpoint phù hợp.
4. Nhấn Dịch thô hoặc Dịch chi tiết. Bản dịch lưu trong cache.sqlite3.
5. Chọn giọng, nhấn Phát, bật tự chuyển chương nếu muốn. Kiểm tra URL chương tiếp theo.

## Giới hạn
- Không thể nhúng Google Search đầy đủ trong iframe; tìm kiếm mở tab Google.
- Không phải website truyện nào cũng cho phép trích xuất; các trang dùng JavaScript, đăng nhập, chống bot có thể thất bại.
- Nhận dạng link chương kế tiếp dựa trên chữ của liên kết, có thể sai. Hãy kiểm tra trước khi tự chạy.
- Tự phát âm thanh liên tục phụ thuộc chính sách trình duyệt; giọng Google chỉ có khi thiết bị cung cấp.
- Bản mẫu chưa có đăng nhập, nhiều người dùng, quản lý thư viện hoặc Google Cloud TTS/MP3.
- API key chỉ gửi trực tiếp từ trình duyệt đến nhà cung cấp AI, không lưu vào server; không dùng trên máy tính công cộng.
- Server chỉ nghe localhost; không công khai Internet khi chưa bổ sung xác thực, giới hạn truy cập và kiểm soát an toàn URL/redirect.
- Chỉ tải và xử lý nội dung mà bạn có quyền sử dụng.

## Trang mẫu ixdzs8
- Chương 1: https://ixdzs8.com/read/552290/p1.html
- Chương 2: https://ixdzs8.com/read/552290/p2.html
- Trang hết chương: https://ixdzs8.com/read/552290/end.html
- Ưu tiên liên kết 下一章 trên trang; nếu không có, thử dự đoán pN+1 (cần kiểm tra).
- end.html được nhận diện là trang kết thúc, không gửi đi dịch.
- Chưa kiểm chứng tải trực tiếp từ môi trường chạy vì website có thể chặn truy cập tự động.

## Đưa lên Render (để mở trên Android)
1. Tạo repository GitHub và tải **các file bên trong thư mục này** lên repository.
2. Trên Render, tạo **Blueprint** từ repository, dùng `render.yaml`. Kiểm tra dịch vụ miễn phí còn được cung cấp trước khi triển khai.
3. Chờ deploy thành công và mở URL HTTPS do Render cấp trên Chrome Android.
4. Không mở file HTML qua SharePoint nữa vì `/api/extract` chỉ hoạt động khi server đang chạy.

**Lưu ý:** Dịch vụ free có thể ngủ khi không sử dụng, giới hạn thời gian chạy và hệ thống file tạm thời. Cache SQLite có thể mất khi redeploy/restart. Không nhập API key nhạy cảm vào một website công khai mà người khác quản lý. Bản demo này chưa có xác thực, hạn mức API hay bảo vệ đầy đủ chống SSRF và không phù hợp để công khai rộng rãi.
