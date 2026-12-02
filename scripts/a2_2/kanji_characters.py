"""Character cards shared by A2.2 lessons and review pages.

Readings and stroke counts: KANJIDIC (EDRDG), via kanjiapi.dev.
The checked-in snapshot makes ordinary builds independent of the network.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from functools import lru_cache
from importlib import import_module
import json
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
CHARACTER = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
SNAPSHOT = "data/reference/kanji_characters_a2_2.json"

# Vietnamese glosses describe the character, not the whole example word.
GLOSSES = """
自|Tự|Tự mình
己|Kỷ|Bản thân
紹|Thiệu|Giới thiệu, nối tiếp
介|Giới|Ở giữa, làm trung gian
名|Danh|Tên, danh tiếng
前|Tiền|Phía trước, trước đây
意|Ý|Ý nghĩ, ý định
味|Vị|Mùi vị
本|Bản|Sách, gốc
屋|Ốc|Nhà, cửa hàng
近|Cận|Gần
住|Trú|Cư trú, sinh sống
働|Động|Làm việc
番|Phiên|Lượt, số thứ tự
目|Mục|Mắt, thứ tự
一|Nhất|Một
兄|Huynh|Anh trai
姉|Tỷ|Chị gái
弟|Đệ|Em trai
妹|Muội|Em gái
家|Gia|Nhà, gia đình
族|Tộc|Gia tộc, nhóm
長|Trường|Dài, trưởng
短|Đoản|Ngắn
低|Đê|Thấp
上|Thượng|Trên, lên
手|Thủ|Tay
歌|Ca|Bài hát, hát
客|Khách|Khách
注|Chú|Rót, chú ý
文|Văn|Văn, câu chữ
洋|Dương|Đại dương, phương Tây
食|Thực|Ăn, thức ăn
服|Phục|Quần áo, phục vụ
和|Hòa|Hòa hợp, Nhật Bản
室|Thất|Phòng
方|Phương|Phương hướng, cách, vị
地|Địa|Đất, vùng đất
法|Pháp|Phương pháp, luật
有|Hữu|Có
料|Liệu|Nguyên liệu, phí
牛|Ngưu|Bò
肉|Nhục|Thịt
乳|Nhũ|Sữa
冷|Lãnh|Lạnh, làm lạnh
飯|Phạn|Cơm, bữa ăn
塩|Diêm|Muối
全|Toàn|Toàn bộ
然|Nhiên|Như vậy, tự nhiên
部|Bộ|Bộ phận
安|An|Yên ổn, rẻ
熱|Nhiệt|Nóng, nhiệt
苦|Khổ|Đắng, khổ sở
木|Mộc|Cây, gỗ
森|Sâm|Rừng
島|Đảo|Đảo
船|Thuyền|Thuyền, tàu
暑|Thử|Nóng bức (thời tiết)
帰|Quy|Trở về
予|Dự|Trước, dự tính
約|Ước|Hẹn, ước chừng
運|Vận|Vận chuyển, vận động
転|Chuyển|Quay, chuyển
中|Trung|Trong, giữa
旅|Lữ|Chuyến đi, du lịch
行|Hành|Đi, thực hiện
観|Quan|Quan sát, ngắm
光|Quang|Ánh sáng
女|Nữ|Nữ, phụ nữ
性|Tính|Giới tính, tính chất
男|Nam|Nam, đàn ông
動|Động|Chuyển động
物|Vật|Đồ vật, sinh vật
空|Không|Bầu trời, trống
気|Khí|Khí, tinh thần
金|Kim|Vàng, tiền
無|Vô|Không có
明|Minh|Sáng, rõ ràng
便|Tiện|Thuận tiện, tin tức
利|Lợi|Lợi ích, thuận lợi
年|Niên|Năm
受|Thụ|Nhận
付|Phó|Gắn, giao
広|Quảng|Rộng
場|Trường|Nơi, địa điểm
問|Vấn|Hỏi, vấn đề
題|Đề|Đề tài, vấn đề
同|Đồng|Giống, cùng
集|Tập|Tập hợp
始|Thủy|Bắt đầu
終|Chung|Kết thúc
止|Chỉ|Dừng
教|Giáo|Dạy
祭|Tế|Lễ hội, cúng tế
日|Nhật|Ngày, mặt trời
会|Hội|Gặp, hội
入|Nhập|Vào
参|Tham|Tham gia, đến
加|Gia|Thêm
者|Giả|Người
急|Cấp|Vội, gấp
決|Quyết|Quyết định
知|Tri|Biết
正|Chính|Đúng, chính
月|Nguyệt|Tháng, mặt trăng
末|Mạt|Cuối, ngọn
親|Thân|Cha mẹ, thân thiết
忙|Mang|Bận rộn
特|Đặc|Đặc biệt
別|Biệt|Khác, chia tay
国|Quốc|Đất nước
喜|Hỷ|Vui mừng
幸|Hạnh|Hạnh phúc, may mắn
成|Thành|Thành, trở nên
生|Sinh|Sống, sinh ra
願|Nguyện|Mong ước
事|Sự|Việc, sự việc
合|Hợp|Hợp, khớp
格|Cách|Tiêu chuẩn, tư cách
試|Thí|Thử
験|Nghiệm|Kiểm nghiệm, kinh nghiệm
大|Đại|Lớn
人|Nhân|Người
式|Thức|Nghi thức, kiểu
市|Thị|Thành phố, chợ
商|Thương|Buôn bán
品|Phẩm|Hàng hóa, phẩm chất
電|Điện|Điện
製|Chế|Chế tạo
子|Tử|Con, trẻ em
機|Cơ|Máy, cơ hội
店|Điếm|Cửa hàng
員|Viên|Thành viên, nhân viên
調|Điều|Điều chỉnh, tình trạng
悪|Ác|Xấu, không tốt
考|Khảo|Suy nghĩ
音|Âm|Âm thanh
出|Xuất|Ra, đưa ra
能|Năng|Khả năng
省|Tỉnh|Tiết kiệm, xem xét
重|Trọng|Nặng, chồng lên
軽|Khinh|Nhẹ
静|Tĩnh|Yên tĩnh
早|Tảo|Sớm, nhanh
洗|Tẩy|Rửa, giặt
満|Mãn|Đầy, thỏa mãn
足|Túc|Chân, đủ
京|Kinh|Kinh đô
都|Đô|Đô thị, kinh đô
神|Thần|Thần
社|Xã|Đền, công ty
寺|Tự|Chùa
仏|Phật|Phật
歴|Lịch|Lịch sử, trải qua
史|Sử|Sử, lịch sử
世|Thế|Thế gian, thế hệ
界|Giới|Thế giới, ranh giới
心|Tâm|Tim, tâm trí
紀|Kỷ|Kỷ nguyên, ghi chép
的|Đích|Đích, mang tính
飲|Ẩm|Uống
禁|Cấm|Cấm
説|Thuyết|Giải thích, học thuyết
道|Đạo|Đường, đạo
具|Cụ|Dụng cụ, đầy đủ
博|Bác|Rộng, uyên bác
館|Quán|Tòa nhà, quán
必|Tất|Nhất định, cần
要|Yếu|Cần, cốt yếu
階|Giai|Tầng, bậc
油|Du|Dầu
紙|Chỉ|Giấy
温|Ôn|Ấm, nhiệt
度|Độ|Độ, lần
活|Hoạt|Sống, hoạt động
議|Nghị|Bàn bạc, thảo luận
寒|Hàn|Lạnh (thời tiết)
点|Điểm|Điểm, chấm
車|Xa|Xe
売|Mại|Bán
貸|Thải|Cho mượn
返|Phản|Trả lại, trở về
変|Biến|Thay đổi, khác thường
用|Dụng|Dùng, công dụng
選|Tuyển|Chọn
画|Họa|Tranh, vẽ
作|Tác|Làm, sáng tác
学|Học|Học
卒|Tốt|Tốt nghiệp, kết thúc
業|Nghiệp|Nghề, nghiệp
病|Bệnh|Bệnh
若|Nhược|Trẻ
思|Tư|Nghĩ
映|Ánh|Chiếu, phản chiếu
夫|Phu|Chồng
妻|Thê|Vợ
両|Lưỡng|Cả hai
不|Bất|Không
寝|Tẩm|Ngủ
水|Thủy|Nước
所|Sở|Nơi, chỗ
最|Tối|Nhất
定|Định|Ấn định, ổn định
束|Thúc|Bó, ràng buộc
告|Cáo|Báo, thông báo
工|Công|Công việc, chế tạo
質|Chất|Tính chất, hỏi
宿|Túc|Chỗ trọ, ở lại
師|Sư|Thầy, chuyên gia
楽|Lạc|Vui, âm nhạc
研|Nghiên|Mài, nghiên cứu
究|Cứu|Tìm hiểu đến cùng
識|Thức|Biết, nhận thức
仕|Sĩ|Làm việc, phục vụ
功|Công|Công lao, thành công
待|Đãi|Chờ, tiếp đãi
経|Kinh|Trải qua, kinh qua
父|Phụ|Cha, bố
母|Mẫu|Mẹ
週|Chu|Tuần
切|Thiết|Cắt, thiết tha
"""


def glossary():
    return {char: {"hv": hv, "meaning": meaning}
            for char, hv, meaning in (line.split("|") for line in GLOSSES.strip().splitlines())}


def study_words(number, root=ROOT):
    root = Path(root)
    official = json.loads((root / "data/reference/kanji_vocab_a2_2_official.json").read_text(encoding="utf-8"))
    supplement = json.loads((root / "data/reference/kanji_vocab_a2_2_supplement.json").read_text(encoding="utf-8"))
    words = {item["word"]: dict(item) for item in official[f"lesson_{number}"]}
    for item in supplement.get(f"lesson_{number}", []):
        words[item["word"]] = dict(item)
    return list(words.values())


@lru_cache(maxsize=1)
def writing_notes():
    notes = {}
    existing = json.loads((ROOT / "data/source/kanji_extracted.json").read_text(encoding="utf-8"))
    for item in existing:
        notes.setdefault(item["char"], {key: item.get(key, "") for key in ("formula", "strokeGuide", "mnemonic")})
    for topic in range(1, 10):
        module = import_module(f"scripts.a2_2.topic_{topic:02}")
        for name in vars(module):
            if name.endswith("_KANJI_CARDS"):
                for item in getattr(module, name):
                    notes.setdefault(item["char"], {key: item.get(key, "") for key in ("formula", "strokeGuide", "mnemonic")})
    return notes


def cards_for_words(words, root=None):
    root = Path(root) if root else ROOT
    snapshot = json.loads((root / SNAPSHOT).read_text(encoding="utf-8"))["characters"]
    glosses = glossary()
    cards = {}
    for word in words:
        for char in dict.fromkeys(CHARACTER.findall(word["word"])):
            if char not in cards:
                if char not in snapshot or char not in glosses:
                    raise ValueError(f"Missing character metadata: {char}")
                reference = snapshot[char]
                cards[char] = {
                    "char": char, **glosses[char],
                    "strokes": reference["stroke_count"],
                    "on": "、".join(reference["on_readings"]) or "—",
                    "kun": "、".join(reference["kun_readings"]) or "—",
                    "examples": [], "formula": "", "strokeGuide": "", "mnemonic": "",
                    **writing_notes().get(char, {}),
                }
            example = {"word": word["word"], "reading": word["kana"], "vi": word["mean"]}
            if word.get("note"):
                example["note"] = word["note"]
            if example not in cards[char]["examples"]:
                cards[char]["examples"].append(example)
    return list(cards.values())


def refresh_snapshot(missing_only=False):
    chars = set("紹介一番目住所姉妹水族館成長近兄弟最近部屋歌手")
    for number in range(1, 19):
        for item in study_words(number):
            chars.update(CHARACTER.findall(item["word"]))
    missing = chars - glossary().keys()
    if missing:
        raise ValueError(f"Missing Vietnamese character glosses: {''.join(sorted(missing))}")

    def fetch(char):
        request = Request("https://kanjiapi.dev/v1/kanji/" + quote(char), headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as response:
            item = json.load(response)
        if item.get("kanji") != char or not isinstance(item.get("stroke_count"), int):
            raise ValueError(f"Invalid dictionary response: {char}")
        return char, {key: item[key] for key in ("stroke_count", "on_readings", "kun_readings")}

    characters = json.loads((ROOT / SNAPSHOT).read_text(encoding="utf-8"))["characters"] if missing_only else {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        characters.update(pool.map(fetch, sorted(chars - characters.keys())))
    characters = {char: characters[char] for char in sorted(chars)}
    result = {
        "source": "KANJIDIC, Electronic Dictionary Research and Development Group, via kanjiapi.dev",
        "sourceUrl": "https://kanjiapi.dev/v1/kanji/{character}",
        "licenseUrl": "https://www.edrdg.org/edrdg/licence.html",
        "license": "CC BY-SA 4.0 (dictionary readings and stroke counts)",
        "checkedAt": date.today().isoformat(), "characters": characters,
    }
    (ROOT / SNAPSHOT).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved dictionary readings and stroke counts for {len(characters)} characters")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", required=True)
    parser.add_argument("--missing-only", action="store_true", help="download only characters missing from the existing snapshot")
    args = parser.parse_args()
    refresh_snapshot(args.missing_only)
