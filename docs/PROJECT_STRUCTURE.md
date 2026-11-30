# Cấu trúc dự án

Website được phục vụ trực tiếp từ các file HTML, CSS và JavaScript trong repository. Python dùng để biên tập và sinh một số trang; không có bước build frontend bắt buộc trước khi mở website. Cách chạy local và kiểm thử nằm trong [README](../README.md).

## Trang và tài nguyên

| Thư mục / file | Vai trò |
| --- | --- |
| `index.html`, các HTML tại root | Trang chủ, tra cứu, các thể động từ, ngữ pháp, Kaiwa và 3D |
| `lessons/` | 18 bài A2.1 và 18 bài A2.2 |
| `tests/` | HTML đề ôn và bài luyện cho người học |
| `assets/nav.js` | Điều hướng chung, được các trang nạp trực tiếp |
| `assets/css/`, `assets/js/` | Giao diện và controller; `pages/` dành cho từng trang, `js/lessons/` dành cho bài học |
| `assets/data/` | Dữ liệu JS để trình duyệt nạp |
| `assets/img/`, `assets/js/vendor/` | Ảnh và thư viện bên thứ ba |
| `qa/regression/`, `qa/browser/` | Kiểm thử tự động bằng Node.js và Python/Playwright |
| `docs/pdf/`, `docs/Ke_Hoach_10_Ngay/`, `docs/reviews/` | Tài liệu học, lộ trình và báo cáo theo thời điểm |

URL các trang và khóa lưu tiến độ được giữ nguyên. `tests/` tiếp tục là thư mục đề ôn, tách khỏi `qa/`. Không đổi đường dẫn HTML chỉ để làm cây thư mục ngắn hơn vì menu, bookmark và checkpoint đang dùng các URL này.

## Dữ liệu JSON

| Thư mục | Các file | Cách dùng |
| --- | --- | --- |
| `data/source/` | `master_vocab_official.json`, `master_vocab_enriched.json`, `kanji_vocab_11_18.json`, `kanji_extracted.json` | Đầu vào của các bộ ôn A2.1. Dù mang tên `extracted`, JSON Kanji đã được biên tập và cần giữ trong Git. |
| `data/reference/` | `kanji_reference_checks.json`, `kanji_vocab_a2_2_official.json` | Chỉnh sửa cách đọc/số nét và danh sách Kanji tham chiếu cho A2.2. |
| `data/generated/` | `kanji_vocab_a2_2.json`, `vocab_a2_2_official.json` | Bản đồng bộ để các bộ ôn nạp. JSON Kanji được build tổng cập nhật; JSON từ vựng được công cụ bảo trì cập nhật riêng. Cả hai được giữ trong Git. |
| `data/extracted/` | Output OCR/trích xuất cục bộ | File tạm, được Git bỏ qua. |

`assets/data/` có cả dữ liệu sinh và dữ liệu sửa trực tiếp. Build tổng không dựng lại toàn bộ `master_vocab_a1_a2.js`, `kaiwa_topics_data.js` hoặc `kanji_a2_data.js` từ đầu. File Kanji còn có mẹo nhớ/ví dụ được giữ lại khi đồng bộ, nên không xóa các file runtime để thử build sạch.

## Python theo vai trò

| Đường dẫn | Nội dung |
| --- | --- |
| `scripts/build_all.py` | Entry point build và QA; danh sách `BUILDERS` quyết định thứ tự chạy. |
| `scripts/build/` | Sinh bài ôn, bộ đề và các bước cập nhật nội dung A2.1. |
| `scripts/content/` | Nguồn ngữ pháp/quiz A2.1, đề gốc 11–18, ngân hàng đề 15–18, câu luyện gõ và bộ từ vựng A2.2. |
| `scripts/a2_2/` | Chủ đề, curriculum, câu luyện và template sinh 18 bài A2.2. |
| `scripts/maintenance/` | Đồng bộ Kanji, cập nhật từ vựng PDF và sinh dữ liệu tự/tha động từ khi cần. Không tự chạy trong build tổng. |
| `scripts/build_a2_2_lessons.py` | Nguồn bài 1–2 mà `topic_01.py` còn import; lệnh cũ này chuyển tiếp sang builder đủ 18 bài. |

Tại root, dùng `python3 scripts/build_all.py` để build toàn bộ, hoặc thêm `--check-only` để chỉ kiểm tra. Generator riêng chạy bằng module, ví dụ `python3 -m scripts.build.build_mini_test_15_18`. Các import Python dùng đầy đủ tên package để không phụ thuộc việc đặt nhiều script trong cùng một thư mục.

## Sửa đúng nguồn

| Nội dung | Nguồn biên tập | Bước sinh / cập nhật |
| --- | --- | --- |
| A2.1 bài 3–18 | `scripts/content/lesson_content_review.py` | `scripts/build/build_lesson_content.py` sửa các HTML/JS bài học hiện có, cùng cách đọc Kanji. |
| A2.2 bài 1–18 | `scripts/a2_2/topic_01.py` … `topic_09.py`, `official_curriculum.py`, `practice_content.py` | `scripts/a2_2/build_all_a2_2.py` sinh HTML/JS bài học, JSON Kanji và đồng bộ menu/Kanji runtime. |
| Từ vựng A2.2 theo PDF | `scripts/content/a2_2_vocab.py` | `scripts/maintenance/update_official_pdf_vocab.py` ghi JSON từ vựng và sửa các module chủ đề 2–9. Chỉ chạy khi muốn đồng bộ bộ từ vựng này. |
| Mini test A2.2 bài 1–4 | `scripts/build/build_mini_test_a2_2_1_4.py`, `scripts/a2_2/kana_review_content.py` | Sinh HTML và `assets/data/mini_a2_2_1_4_data.js`; lý thuyết lấy chung từ curriculum. |
| Mini test A2.1 bài 11–14 | `scripts/build/build_mini_test_11_14.py` | Sinh HTML và dữ liệu mini test. |
| Mini test A2.1 bài 15–18 | `scripts/build/build_mini_test_15_18.py`, `scripts/content/mini_test_15_18_exams.py`, `scripts/content/l15_18_typing_data.py` | Sinh HTML và dữ liệu mini test/luyện gõ. |
| Đề tổng hợp 11–18 | `scripts/content/exam_11_18.py`, `scripts/build/build_full_exam_11_18_system.py` | Sinh dữ liệu đề; `build_tong_hop_11_18_page.py` sinh HTML. |
| Lý thuyết và luyện gõ tổng ôn 11–18 | `scripts/build/build_review_11_18.py` và hai mini test A2.1 | Được builder trang tổng ôn gọi sau khi mini test và dữ liệu kiểm tra Kanji đã được sinh. |
| Kiểm tra Từ vựng/Kanji 11–18 | `scripts/build/build_vocab_kanji_check_11_18.py` | Sinh bộ từ đúng phạm vi bài 11–18. |
| Controller đề tổng hợp | `assets/js/pages/de_thi_tong_hop_11_18.js` | Sửa trực tiếp. `build_tong_hop_11_18_js.py` chỉ kiểm tra cú pháp. |

Build phải giữ thứ tự: bài A2.2 trước mini test A2.2; mini test 11–14/15–18 và dữ liệu kiểm tra Kanji trước trang tổng ôn 11–18. Một số bước sửa file hiện có thay vì tạo từ đầu, nên luôn xem diff sau khi chạy.

## File tạm và tài liệu

PDF nguồn nằm trong `docs/pdf/` và được theo dõi trong Git. Ảnh kiểm thử, log hoặc output thử nghiệm nên để trong `artifacts/`; kết quả OCR để trong `data/extracted/`. Hai thư mục output này được Git bỏ qua.

Các báo cáo trong `docs/reviews/` giữ bối cảnh của lần rà soát, có thể nhắc đường dẫn trước khi sắp xếp lại. Dùng bảng trên để tìm nguồn hiện tại. Khi đổi nội dung bài tập, giữ ID câu hỏi và khóa checkpoint để tiến độ đã lưu vẫn khôi phục được.
