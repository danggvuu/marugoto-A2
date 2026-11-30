# Marugoto A1–A2

Trang ôn tiếng Nhật bằng tiếng Việt, gom bài học, từ vựng, Kanji và bài luyện vào một chỗ. Nội dung đi theo Marugoto A2.1 và A2.2, có thêm bộ từ vựng A1 để ôn lại khi cần.

Website dùng HTML, CSS và JavaScript thuần. Không cần tài khoản, backend hay cài npm để học.

## Mở trên máy

Tại thư mục dự án, chạy:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Mở [http://127.0.0.1:8000](http://127.0.0.1:8000). Các trang đã có sẵn nên không cần build trước. Dùng server như trên để trình duyệt tải dữ liệu đúng cách, thay vì mở thẳng file HTML.

## Có gì để học?

- A2.1 và A2.2, mỗi phần 18 bài: lý thuyết, từ vựng và bài tự luyện.
- Từ vựng, flashcard, tra Kanji, xem thứ tự nét và tập viết.
- Ngữ pháp, các thể động từ, Verb Lab, luyện nhập tiếng Nhật và dịch câu.
- Mini test, đề tổng hợp và luyện hội thoại theo chủ đề. Đây là bài tự ôn, không phải đề thi JLPT chính thức.

| Muốn học gì | Mở trang |
| --- | --- |
| Chọn bài | [Trang chủ](index.html) · [A2.1 bài 1](lessons/Marugoto_A2_Lesson_1.html) · [A2.2 bài 1](lessons/Marugoto_A2_2_Lesson_1.html) |
| Ôn từ vựng và Kanji | [Từ vựng A1/A2.1](Tu_Vung_Marugoto_A1_16_A2_1_10.html) · [Kanji](kanji_a2.html) |
| Ngữ pháp và chia động từ | [Tổng hợp ngữ pháp](Tong_Hop_Ngu_Phap_Marugoto_A1_A2.html) · [Thể ý chí](the_y_chi.html) |
| Ôn theo cụm bài | [A2.1 bài 11–18](tests/De_Thi_Tong_Hop_JLPT_A2_11_18.html) · [A2.2 bài 1–4](tests/On_Tap_Mini_Test_A2_2_1_4.html) |
| Luyện thêm | [Luyện nhập 80 câu A2.2](tests/On_Tap_Mini_Test_A2_2_1_4.html#tab-kana) · [Kaiwa 5 phút](Luyen_Kaiwa_5_Phut.html) |

## File nằm ở đâu?

```text
.
├── index.html                 Trang chủ
├── *.html                     Các trang tra cứu và luyện tập chung
├── lessons/                   Bài học A2.1 và A2.2
├── tests/                     Trang đề ôn dành cho người học
├── assets/                    CSS, JavaScript, ảnh và dữ liệu trình duyệt dùng
├── data/
│   ├── source/                JSON đầu vào đã biên tập
│   ├── reference/             Dữ liệu đối chiếu Kanji
│   └── generated/             JSON được công cụ đồng bộ sinh ra
├── scripts/
│   ├── build_all.py           Lệnh build và kiểm tra chung
│   ├── build/                 Các bước sinh trang và dữ liệu
│   ├── content/               Nội dung Python: đề, từ vựng, câu luyện gõ
│   ├── a2_2/                  Nguồn và bộ sinh 18 bài A2.2
│   └── maintenance/           Công cụ đồng bộ chạy khi cần
├── qa/                        Kiểm thử tự động: regression và browser
└── docs/                      PDF, lộ trình học và tài liệu dự án
```

`tests/` là các trang để làm bài; test tự động nằm trong `qa/`. Các URL trang học được giữ ổn định để bookmark và tiến độ cũ tiếp tục dùng được.

Khi sửa nội dung, bắt đầu từ nguồn của phần đó:

| Phần cần sửa | Nơi sửa |
| --- | --- |
| Lý thuyết và quiz A2.1 bài 3–18 | `scripts/content/lesson_content_review.py` |
| Bài học A2.2 | `scripts/a2_2/topic_*.py` và `official_curriculum.py` |
| Ôn A2.2 bài 1–4 | `scripts/build/build_mini_test_a2_2_1_4.py`; câu luyện nhập ở `scripts/a2_2/kana_review_content.py` |
| Giao diện và thao tác | `assets/css/`, `assets/js/`; nhiều controller từng trang nằm trong `pages/` |
| PDF học và đối chiếu | `docs/pdf/` |

Một số HTML và dữ liệu JS được sinh từ Python. Với các phần này, sửa nguồn rồi build lại để lần build sau không mất thay đổi. Bảng nguồn và đầu ra chi tiết nằm trong [tài liệu cấu trúc](docs/PROJECT_STRUCTURE.md).

## Build và kiểm thử

Cần Python 3 và Node.js. Chạy tại thư mục gốc:

```sh
python3 scripts/build_all.py
```

Lệnh này sinh lại nội dung có generator, rồi kiểm tra liên kết, cú pháp và các bài regression. Nó ghi lại file đầu ra, nên xem `git diff` sau khi chạy. Muốn chỉ kiểm tra bản đang có:

```sh
python3 scripts/build_all.py --check-only
```

Chạy một generator riêng bằng tên module, ví dụ:

```sh
python3 -m scripts.build.build_mini_test_a2_2_1_4
```

Browser tests cần thêm Playwright. Ví dụ tạo môi trường riêng trên macOS/Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r qa/requirements-browser.txt
python -m playwright install chromium
python -m unittest discover -s qa/browser -p 'test_*.py' -v
```

Test tự mở server và trình duyệt riêng, không dùng tiến độ trong profile đang học. Có thể đặt `CHROME_PATH` để chọn Chrome/Chromium khác, hoặc `MARUGOTO_SCREENSHOTS_DIR` để lưu ảnh kiểm tra vào `artifacts/screenshots/`.

## Tiến độ học và bản xuất bản

Tiến độ lưu trong trình duyệt bằng `localStorage`, chưa đồng bộ giữa các thiết bị. `localhost`, `127.0.0.1` và các cổng khác nhau có dữ liệu riêng; xóa dữ liệu website cũng sẽ xóa tiến độ ở đó. Font, một số giọng đọc và dữ liệu nét Kanji có thể cần mạng.

Chạy server hoặc build trên máy chỉ cập nhật **bản local**. Website GitHub Pages chỉ đổi sau khi thay đổi được commit/push lên nhánh xuất bản và lượt triển khai hoàn tất. Khi sửa phần có generator, cần đưa cả nguồn lẫn file đầu ra vào commit.
