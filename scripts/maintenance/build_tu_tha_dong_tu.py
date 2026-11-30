import json
import os

WORKSPACE = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

pairs_data = [
    {
        "id": 1,
        "cat": "appliance",
        "catName": "Thiết bị & Đồ vật",
        "pattern": "-u / -eru",
        "meaning": "Mở (cửa, sách, cửa hàng)",
        "ji": {
            "kanji": "開く",
            "kana": "あく",
            "masu": "あきます",
            "te": "あいて",
            "particle": "が",
            "example": "ドアが 開きます。",
            "exVi": "Cửa tự mở ra."
        },
        "ta": {
            "kanji": "開ける",
            "kana": "あける",
            "masu": "あけます",
            "te": "あけて",
            "particle": "を",
            "example": "[人が] ドアを 開けます。",
            "exVi": "[Ai đó] mở cửa ra."
        },
        "note": "Cặp -u/-eru kinh điển: あく (Tự) vs あける (Tha)"
    },
    {
        "id": 2,
        "cat": "appliance",
        "catName": "Thiết bị & Đồ vật",
        "pattern": "-aru / -eru",
        "meaning": "Đóng (cửa, mắt, sổ sách)",
        "ji": {
            "kanji": "閉まる",
            "kana": "しまる",
            "masu": "しまります",
            "te": "しまって",
            "particle": "が",
            "example": "ドアが 閉まります。",
            "exVi": "Cửa tự đóng lại."
        },
        "ta": {
            "kanji": "閉める",
            "kana": "しめる",
            "masu": "しめます",
            "te": "しめて",
            "particle": "を",
            "example": "[人が] ドアを 閉めます。",
            "exVi": "[Ai đó] đóng cửa lại."
        },
        "note": "Thần chú -aru/-eru: -aru đuôi A là Tự, -eru đuôi E là Tha"
    },
    {
        "id": 3,
        "cat": "appliance",
        "catName": "Thiết bị & Đồ vật",
        "pattern": "-u / -eru",
        "meaning": "Bật / Sáng (đèn, điện, TV)",
        "ji": {
            "kanji": "つく",
            "kana": "つく",
            "masu": "つきます",
            "te": "ついて",
            "particle": "が",
            "example": "電気が つきます。",
            "exVi": "Đèn bật sáng (tự nhiên)."
        },
        "ta": {
            "kanji": "つける",
            "kana": "つける",
            "masu": "つけます",
            "te": "つけて",
            "particle": "を",
            "example": "[人が] 電気を つけます。",
            "exVi": "[Người] bật đèn lên."
        },
        "note": "つきます (Tự) vs つけます (Tha)"
    },
    {
        "id": 4,
        "cat": "appliance",
        "catName": "Thiết bị & Đồ vật",
        "pattern": "-eru / -su",
        "meaning": "Tắt (đèn, máy tính, lửa)",
        "ji": {
            "kanji": "消える",
            "kana": "きえる",
            "masu": "きえます",
            "te": "きえて",
            "particle": "が",
            "example": "電気が 消えます。",
            "exVi": "Đèn tự tắt."
        },
        "ta": {
            "kanji": "消す",
            "kana": "けす",
            "masu": "けします",
            "te": "けして",
            "particle": "を",
            "example": "[人が] 電気を 消します。",
            "exVi": "[Người] tắt đèn."
        },
        "note": "Thần chú đuôi -su: Đuôi -su luôn là Tha động từ (けす)"
    },
    {
        "id": 5,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -su",
        "meaning": "Hỏng / Làm hỏng (máy móc, xe cộ)",
        "ji": {
            "kanji": "壊れる",
            "kana": "こわれる",
            "masu": "こわれます",
            "te": "こわれて",
            "particle": "が",
            "example": "時計が 壊れました。",
            "exVi": "Đồng hồ tự hỏng mất."
        },
        "ta": {
            "kanji": "壊す",
            "kana": "こわす",
            "masu": "こわします",
            "te": "こわして",
            "particle": "を",
            "example": "弟が 時計を 壊しました。",
            "exVi": "Em trai làm hỏng đồng hồ."
        },
        "note": "こわれる (Tự) vs こわす (Tha đuôi -su)"
    },
    {
        "id": 6,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -u",
        "meaning": "Vỡ / Làm vỡ (đĩa, kính, cốc)",
        "ji": {
            "kanji": "割れる",
            "kana": "われる",
            "masu": "われます",
            "te": "われて",
            "particle": "が",
            "example": "皿が 割れました。",
            "exVi": "Cái đĩa bị vỡ."
        },
        "ta": {
            "kanji": "割る",
            "kana": "わる",
            "masu": "わります",
            "te": "わって",
            "particle": "を",
            "example": "猫が 皿を 割りました。",
            "exVi": "Con mèo làm vỡ cái đĩa."
        },
        "note": "われる (Tự) vs わる (Tha)"
    },
    {
        "id": 7,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -u",
        "meaning": "Gãy / Bẻ gãy (cành cây, bút chì)",
        "ji": {
            "kanji": "折れる",
            "kana": "おれる",
            "masu": "おれます",
            "te": "おれて",
            "particle": "が",
            "example": "木の枝が 折れました。",
            "exVi": "Cành cây bị gãy."
        },
        "ta": {
            "kanji": "折る",
            "kana": "おる",
            "masu": "おります",
            "te": "おって",
            "particle": "を",
            "example": "風が 木の枝を 折りました。",
            "exVi": "Gió bẻ gãy cành cây."
        },
        "note": "おれる (Tự) vs おる (Tha)"
    },
    {
        "id": 8,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -u",
        "meaning": "Rách / Xé rách (giấy, túi, quần áo)",
        "ji": {
            "kanji": "破れる",
            "kana": "やぶれる",
            "masu": "やぶれます",
            "te": "やぶれて",
            "particle": "が",
            "example": "紙が 破れました。",
            "exVi": "Tờ giấy bị rách."
        },
        "ta": {
            "kanji": "破る",
            "kana": "やぶる",
            "masu": "やぶります",
            "te": "やぶって",
            "particle": "を",
            "example": "手紙を 破りました。",
            "exVi": "Xé rách lá thư."
        },
        "note": "やぶれる (Tự) vs やぶる (Tha)"
    },
    {
        "id": 9,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -su",
        "meaning": "Bẩn / Làm bẩn (quần áo, tay)",
        "ji": {
            "kanji": "汚れる",
            "kana": "よごれる",
            "masu": "よごれます",
            "te": "よごれて",
            "particle": "が",
            "example": "服が 汚れました。",
            "exVi": "Áo bị lấm bẩn."
        },
        "ta": {
            "kanji": "汚す",
            "kana": "よごす",
            "masu": "よごします",
            "te": "よごして",
            "particle": "を",
            "example": "服を 汚しました。",
            "exVi": "Làm bẩn chiếc áo."
        },
        "note": "よごれる (Tự) vs よごす (Tha đuôi -su)"
    },
    {
        "id": 10,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-iru / -su",
        "meaning": "Rơi / Đánh rơi (tiền, ví, lá cây)",
        "ji": {
            "kanji": "落ちる",
            "kana": "おちる",
            "masu": "おちます",
            "te": "おちて",
            "particle": "が",
            "example": "財布が 落ちました。",
            "exVi": "Chiếc ví bị rơi xuống."
        },
        "ta": {
            "kanji": "落とす",
            "kana": "おとす",
            "masu": "おとします",
            "te": "おとして",
            "particle": "を",
            "example": "道を歩いて 財布を 落としました。",
            "exVi": "Đi bộ trên đường đánh rơi ví."
        },
        "note": "おちる (Tự) vs おとす (Tha đuôi -su)"
    },
    {
        "id": 11,
        "cat": "appliance",
        "catName": "Thiết bị & Đồ vật",
        "pattern": "-aru / -eru",
        "meaning": "Dừng lại / Đỗ xe (xe bus, tàu)",
        "ji": {
            "kanji": "止まる",
            "kana": "とまる",
            "masu": "とまります",
            "te": "とまって",
            "particle": "が",
            "example": "車が 止まりました。",
            "exVi": "Chiếc xe tự dừng lại."
        },
        "ta": {
            "kanji": "止める",
            "kana": "とめる",
            "masu": "とめます",
            "te": "とめて",
            "particle": "を",
            "example": "ここに 車を 止めてください。",
            "exVi": "Xin hãy dừng/đỗ xe ở đây."
        },
        "note": "とまる (Tự) vs とめる (Tha)"
    },
    {
        "id": 12,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-iru / -eru",
        "meaning": "Vào / Cho vào (phòng, túi)",
        "ji": {
            "kanji": "入る",
            "kana": "はいる",
            "masu": "はいります",
            "te": "はいって",
            "particle": "が",
            "example": "カバンに 本が 入っています。",
            "exVi": "Sách nằm gọn trong cặp."
        },
        "ta": {
            "kanji": "入れる",
            "kana": "いれる",
            "masu": "いれます",
            "te": "いれて",
            "particle": "を",
            "example": "カバンに 本を 入れます。",
            "exVi": "Cho quyển sách vào cặp."
        },
        "note": "はいる (Tự - Nhóm 1 bẫy) vs いれる (Tha - Nhóm 2)"
    },
    {
        "id": 13,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-eru / -su",
        "meaning": "Ra ngoài / Lấy ra, nộp (tiền, bài tập)",
        "ji": {
            "kanji": "出る",
            "kana": "でる",
            "masu": "でます",
            "te": "でて",
            "particle": "が",
            "example": "おつりが 出ます。",
            "exVi": "Tiền thừa chạy ra ngoài."
        },
        "ta": {
            "kanji": "出す",
            "kana": "だす",
            "masu": "だします",
            "te": "だして",
            "particle": "を",
            "example": "宿題を 出してください。",
            "exVi": "Hãy nộp/lấy bài tập ra."
        },
        "note": "でる (Tự) vs だす (Tha đuôi -su)"
    },
    {
        "id": 14,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-aru / -eru",
        "meaning": "Bắt đầu (giờ học, trận đấu)",
        "ji": {
            "kanji": "始まる",
            "kana": "はじまる",
            "masu": "はじまります",
            "te": "はじまって",
            "particle": "が",
            "example": "授業が 始まります。",
            "exVi": "Tiết học bắt đầu."
        },
        "ta": {
            "kanji": "始める",
            "kana": "はじめる",
            "masu": "はじめます",
            "te": "はじめて",
            "particle": "を",
            "example": "先生が 授業を 始めます。",
            "exVi": "Thầy giáo bắt đầu tiết học."
        },
        "note": "はじまる (Tự) vs はじめる (Tha)"
    },
    {
        "id": 15,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-u / -eru",
        "meaning": "Kết thúc (công việc, kỳ thi)",
        "ji": {
            "kanji": "終わる",
            "kana": "おわる",
            "masu": "おわります",
            "te": "おわって",
            "particle": "が",
            "example": "仕事が 終わりました。",
            "exVi": "Công việc đã xong xuôi."
        },
        "ta": {
            "kanji": "終える",
            "kana": "おえる",
            "masu": "おえます",
            "te": "おえて",
            "particle": "を",
            "example": "仕事を 終えました。",
            "exVi": "Tôi đã hoàn thành xong công việc."
        },
        "note": "おわる (Tự) vs おえる (Tha)"
    },
    {
        "id": 16,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-aru / -eru",
        "meaning": "Tìm thấy / Nhìn ra (chìa khóa, đồ vật)",
        "ji": {
            "kanji": "見つかる",
            "kana": "みつかる",
            "masu": "みつかります",
            "te": "みつかって",
            "particle": "が",
            "example": "鍵が 見つかりました。",
            "exVi": "Chìa khóa được tìm thấy rồi."
        },
        "ta": {
            "kanji": "見つける",
            "kana": "みつける",
            "masu": "みつけます",
            "te": "みつけて",
            "particle": "を",
            "example": "私が 鍵を 見つけました。",
            "exVi": "Tôi đã tìm ra chìa khóa."
        },
        "note": "みつかる (Tự) vs みつける (Tha)"
    },
    {
        "id": 17,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-u / -su",
        "meaning": "Mất / Làm mất (tiền, tự tin)",
        "ji": {
            "kanji": "無くなる",
            "kana": "なくなる",
            "masu": "なくなります",
            "te": "なくなって",
            "particle": "が",
            "example": "自信が なくなりました。",
            "exVi": "Sự tự tin bị biến mất."
        },
        "ta": {
            "kanji": "無くす",
            "kana": "なくす",
            "masu": "なくします",
            "te": "なくして",
            "particle": "を",
            "example": "パスポートを 無くしました。",
            "exVi": "Tôi làm mất hộ chiếu."
        },
        "note": "なくなる (Tự) vs なくす (Tha đuôi -su)"
    },
    {
        "id": 18,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-aru / -eru",
        "meaning": "Thay đổi / Đổi (màu sắc, lịch trình)",
        "ji": {
            "kanji": "変わる",
            "kana": "かわる",
            "masu": "かわります",
            "te": "かわって",
            "particle": "が",
            "example": "季節が 変わりま​​す。",
            "exVi": "Mùa thay đổi."
        },
        "ta": {
            "kanji": "変える",
            "kana": "かえる",
            "masu": "かえます",
            "te": "かえて",
            "particle": "を",
            "example": "予定を 変えます。",
            "exVi": "Đổi lại lịch trình."
        },
        "note": "かわる (Tự) vs かえる (Tha)"
    },
    {
        "id": 19,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-u / -su",
        "meaning": "Khỏi bệnh (cảm cúm, đau đầu)",
        "ji": {
            "kanji": "治る",
            "kana": "なおる",
            "masu": "なおります",
            "te": "なおって",
            "particle": "が",
            "example": "風邪が 治りました。",
            "exVi": "Bệnh cảm đã khỏi."
        },
        "ta": {
            "kanji": "治す",
            "kana": "なおす",
            "masu": "なおします",
            "te": "なおして",
            "particle": "を",
            "example": "医者が 病気を 治します。",
            "exVi": "Bác sĩ chữa khỏi bệnh."
        },
        "note": "なおる (Tự) vs なおす (Tha - Trị liệu)"
    },
    {
        "id": 20,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-u / -su",
        "meaning": "Sửa chữa (máy móc, lỗi sai)",
        "ji": {
            "kanji": "直る",
            "kana": "なおる",
            "masu": "なおります",
            "te": "なおって",
            "particle": "が",
            "example": "パソコンが 直りました。",
            "exVi": "Máy tính đã được sửa xong."
        },
        "ta": {
            "kanji": "直す",
            "kana": "なおす",
            "masu": "なおします",
            "te": "なおして",
            "particle": "を",
            "example": "技術者が パソコンを 直します。",
            "exVi": "Kỹ thuật viên sửa máy tính."
        },
        "note": "なおる (Tự) vs なおす (Tha - Sửa chữa đồ đạc)"
    },
    {
        "id": 21,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-eru / -asu",
        "meaning": "Tăng lên (dân số, tiền bạc, cân nặng)",
        "ji": {
            "kanji": "増える",
            "kana": "ふえる",
            "masu": "ふえます",
            "te": "ふえて",
            "particle": "が",
            "example": "人口が 増えます。",
            "exVi": "Dân số tăng lên."
        },
        "ta": {
            "kanji": "増やす",
            "kana": "ふやす",
            "masu": "ふやします",
            "te": "ふやして",
            "particle": "を",
            "example": "貯金を 増やします。",
            "exVi": "Tăng thêm tiền tiết kiệm."
        },
        "note": "ふえる (Tự) vs ふやす (Tha đuôi -su)"
    },
    {
        "id": 22,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-u / -asu",
        "meaning": "Giảm xuống (chi phí, cân nặng)",
        "ji": {
            "kanji": "減る",
            "kana": "へる",
            "masu": "へります",
            "te": "へって",
            "particle": "が",
            "example": "体重が 減りました。",
            "exVi": "Cân nặng tự giảm xuống."
        },
        "ta": {
            "kanji": "減らす",
            "kana": "へらす",
            "masu": "へらします",
            "te": "へらして",
            "particle": "を",
            "example": "無駄遣いを 減らします。",
            "exVi": "Giảm bớt sự lãng phí."
        },
        "note": "へる (Tự) vs へらす (Tha đuôi -su)"
    },
    {
        "id": 23,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-aru / -eru",
        "meaning": "Tập hợp / Thu thập, sưu tầm",
        "ji": {
            "kanji": "集まる",
            "kana": "あつまる",
            "masu": "あつまります",
            "te": "あつまって",
            "particle": "が",
            "example": "人が 広場に 集まります。",
            "exVi": "Mọi người tụ tập ở quảng trường."
        },
        "ta": {
            "kanji": "集める",
            "kana": "あつめる",
            "masu": "あつめます",
            "te": "あつめて",
            "particle": "を",
            "example": "趣味で 切手を 集めています。",
            "exVi": "Tôi sưu tầm tem như một sở thích."
        },
        "note": "あつまる (Tự) vs あつめる (Tha)"
    },
    {
        "id": 24,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-u / -eru",
        "meaning": "Xếp hàng / Bày biện, sắp xếp",
        "ji": {
            "kanji": "並ぶ",
            "kana": "ならぶ",
            "masu": "ならびます",
            "te": "ならんで",
            "particle": "が",
            "example": "人が 店の前に 並んでいます。",
            "exVi": "Mọi người đang xếp hàng trước quán."
        },
        "ta": {
            "kanji": "並べる",
            "kana": "ならべる",
            "masu": "ならべます",
            "te": "ならべて",
            "particle": "を",
            "example": "机の上に 皿を 並べます。",
            "exVi": "Bày bát đĩa lên trên bàn."
        },
        "note": "ならぶ (Tự) vs ならべる (Tha)"
    },
    {
        "id": 25,
        "cat": "appliance",
        "catName": "Thiết bị & Đồ vật",
        "pattern": "-u / -asu",
        "meaning": "Chuyển động / Di chuyển, vận hành",
        "ji": {
            "kanji": "動く",
            "kana": "うごく",
            "masu": "うごきます",
            "te": "うごいて",
            "particle": "が",
            "example": "機械が 動きます。",
            "exVi": "Máy móc đang chạy/hoạt động."
        },
        "ta": {
            "kanji": "動かす",
            "kana": "うごかす",
            "masu": "うごかします",
            "te": "うごかして",
            "particle": "を",
            "example": "重い荷物を 動かします。",
            "exVi": "Di chuyển hành lý nặng."
        },
        "note": "うごく (Tự) vs うごかす (Tha đuôi -su)"
    },
    {
        "id": 26,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-aru / -eru",
        "meaning": "Tăng lên, lên / Nâng lên, giơ tay",
        "ji": {
            "kanji": "上がる",
            "kana": "あがる",
            "masu": "あがります",
            "te": "あがって",
            "particle": "が",
            "example": "物価が 上がります。",
            "exVi": "Giá cả tăng cao."
        },
        "ta": {
            "kanji": "上げる",
            "kana": "あげる",
            "masu": "あげます",
            "te": "あげて",
            "particle": "を",
            "example": "質問がある人は 手を 上げてください。",
            "exVi": "Ai có câu hỏi hãy giơ tay lên."
        },
        "note": "あがる (Tự) vs あげる (Tha)"
    },
    {
        "id": 27,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-aru / -eru",
        "meaning": "Hạ xuống / Hạ thấp, giảm giá",
        "ji": {
            "kanji": "下がる",
            "kana": "さがる",
            "masu": "さがります",
            "te": "さがって",
            "particle": "が",
            "example": "熱が 下がりました。",
            "exVi": "Cơn sốt đã hạ."
        },
        "ta": {
            "kanji": "下げる",
            "kana": "さげる",
            "masu": "さげます",
            "te": "さげて",
            "particle": "を",
            "example": "店の主人が 値段を 下げました。",
            "exVi": "Chủ quán đã hạ giá sản phẩm."
        },
        "note": "さがる (Tự) vs さげる (Tha)"
    },
    {
        "id": 28,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-u / -eru",
        "meaning": "Đứng dậy, mọc lên / Dựng lên, xây nhà",
        "ji": {
            "kanji": "立つ",
            "kana": "たつ",
            "masu": "たちます",
            "te": "たって",
            "particle": "が",
            "example": "高いビルが 立ちました。",
            "exVi": "Tòa nhà chọc trời đã mọc lên."
        },
        "ta": {
            "kanji": "立てる",
            "kana": "たてる",
            "masu": "たてます",
            "te": "たてて",
            "particle": "を",
            "example": "新しい家を 建てます。",
            "exVi": "Xây dựng một ngôi nhà mới."
        },
        "note": "たつ (Tự) vs たてる (Tha)"
    },
    {
        "id": 29,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-iru / -osu",
        "meaning": "Thức dậy / Đánh thức ai dậy",
        "ji": {
            "kanji": "起きる",
            "kana": "おきる",
            "masu": "おきます",
            "te": "おきて",
            "particle": "が",
            "example": "毎朝 6時に 起きます。",
            "exVi": "Mỗi sáng tự dậy lúc 6 giờ."
        },
        "ta": {
            "kanji": "起こす",
            "kana": "おこす",
            "masu": "おこします",
            "te": "おこして",
            "particle": "を",
            "example": "母が 毎朝 私を 起こします。",
            "exVi": "Mẹ đánh thức tôi dậy mỗi sáng."
        },
        "note": "おきる (Tự) vs おこす (Tha đuôi -su)"
    },
    {
        "id": 30,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-eru / -asu",
        "meaning": "Tỉnh giấc / Làm tỉnh táo",
        "ji": {
            "kanji": "覚める",
            "kana": "さめる",
            "masu": "さめます",
            "te": "さめて",
            "particle": "が",
            "example": "今朝 早く 目が 覚めました。",
            "exVi": "Sáng nay tự nhiên mở mắt thức sớm."
        },
        "ta": {
            "kanji": "覚ます",
            "kana": "さます",
            "masu": "さまします",
            "te": "さまして",
            "particle": "を",
            "example": "冷たい水で 目を 覚まします。",
            "exVi": "Rửa nước lạnh cho tỉnh táo."
        },
        "note": "さめる (Tự) vs さます (Tha đuôi -su)"
    },
    {
        "id": 31,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-eru / -asu",
        "meaning": "Lạnh đi / Làm lạnh (bia, đồ uống)",
        "ji": {
            "kanji": "冷える",
            "kana": "ひえる",
            "masu": "ひえます",
            "te": "ひえて",
            "particle": "が",
            "example": "ビールが よく 冷えています。",
            "exVi": "Bia đang được ướp lạnh ngon."
        },
        "ta": {
            "kanji": "冷やす",
            "kana": "ひやす",
            "masu": "ひやします",
            "te": "ひやして",
            "particle": "を",
            "example": "冷蔵庫で ビールを 冷やします。",
            "exVi": "Làm lạnh bia trong tủ lạnh."
        },
        "note": "ひえる (Tự) vs ひやす (Tha đuôi -su)"
    },
    {
        "id": 32,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-aru / -eru",
        "meaning": "Ấm lên / Làm ấm, hâm nóng thức ăn",
        "ji": {
            "kanji": "温まる",
            "kana": "あたたまる",
            "masu": "あたたまります",
            "te": "あたたまって",
            "particle": "が",
            "example": "お風呂に入って 体が 温まりました。",
            "exVi": "Tắm bồn xong cơ thể ấm lên."
        },
        "ta": {
            "kanji": "温める",
            "kana": "あたためる",
            "masu": "あたためます",
            "te": "あたためて",
            "particle": "を",
            "example": "電子レンジで スープを 温めます。",
            "exVi": "Hâm nóng súp bằng lò vi sóng."
        },
        "note": "あたたまる (Tự) vs あたためる (Tha)"
    },
    {
        "id": 33,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-u / -asu",
        "meaning": "Sôi / Đun sôi (nước)",
        "ji": {
            "kanji": "沸く",
            "kana": "わく",
            "masu": "わきます",
            "te": "わいて",
            "particle": "が",
            "example": "お湯が 沸きました。",
            "exVi": "Nước sôi rồi."
        },
        "ta": {
            "kanji": "沸かす",
            "kana": "わかす",
            "masu": "わかします",
            "te": "わかして",
            "particle": "を",
            "example": "やかんの お湯を 沸かします。",
            "exVi": "Đun sôi nước ấm."
        },
        "note": "わく (Tự) vs わかす (Tha đuôi -su)"
    },
    {
        "id": 34,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-u / -asu",
        "meaning": "Khô / Làm khô, sấy (quần áo, tóc)",
        "ji": {
            "kanji": "乾く",
            "kana": "かわく",
            "masu": "かわきます",
            "te": "かわいて",
            "particle": "が",
            "example": "洗濯物が よく 乾きました。",
            "exVi": "Đồ giặt đã khô ráo."
        },
        "ta": {
            "kanji": "乾かす",
            "kana": "かわかす",
            "masu": "かわかします",
            "te": "かわかして",
            "particle": "を",
            "example": "ドライヤーで 髪を 乾かします。",
            "exVi": "Sấy khô tóc bằng máy sấy."
        },
        "note": "かわく (Tự) vs かわかす (Tha đuôi -su)"
    },
    {
        "id": 35,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-eru / -asu",
        "meaning": "Ướt / Làm ướt",
        "ji": {
            "kanji": "濡れる",
            "kana": "ぬれる",
            "masu": "ぬれます",
            "te": "ぬれて",
            "particle": "が",
            "example": "雨で 服が 濡れました。",
            "exVi": "Áo bị ướt do mưa."
        },
        "ta": {
            "kanji": "濡らす",
            "kana": "ぬらす",
            "masu": "ぬらします",
            "te": "ぬらして",
            "particle": "を",
            "example": "タオルを 水で 濡らします。",
            "exVi": "Nhúng khăn vào nước làm ướt."
        },
        "note": "ぬれる (Tự) vs ぬらす (Tha đuôi -su)"
    },
    {
        "id": 36,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-u / -eru",
        "meaning": "Đến nơi / Gửi, chuyển phát bưu phẩm",
        "ji": {
            "kanji": "届く",
            "kana": "とどく",
            "masu": "とどきます",
            "te": "とどいて",
            "particle": "が",
            "example": "荷物が 届きました。",
            "exVi": "Bưu phẩm đã tới nơi."
        },
        "ta": {
            "kanji": "届ける",
            "kana": "とどける",
            "masu": "とどけます",
            "te": "とどけて",
            "particle": "を",
            "example": "郵便屋さんが 荷物を 届けます。",
            "exVi": "Bác bưu tá giao bưu phẩm đến."
        },
        "note": "とどく (Tự) vs とどける (Tha)"
    },
    {
        "id": 37,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -su",
        "meaning": "Tràn ra / Làm đổ (nước, cà phê)",
        "ji": {
            "kanji": "こぼれる",
            "kana": "こぼれる",
            "masu": "こぼれます",
            "te": "こぼれて",
            "particle": "が",
            "example": "コップから 水が こぼれました。",
            "exVi": "Nước từ cốc tự tràn ra ngoài."
        },
        "ta": {
            "kanji": "こぼす",
            "kana": "こぼす",
            "masu": "こぼします",
            "te": "こぼして",
            "particle": "を",
            "example": "机の上に コーヒーを こぼしました。",
            "exVi": "Tôi lỡ làm đổ cà phê ra bàn."
        },
        "note": "こぼれる (Tự) vs こぼす (Tha đuôi -su)"
    },
    {
        "id": 38,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-eru / -su",
        "meaning": "Tuột ra / Tháo gỡ (nút áo, cúc, kính)",
        "ji": {
            "kanji": "外れる",
            "kana": "はずれる",
            "masu": "はずれます",
            "te": "はずれて",
            "particle": "が",
            "example": "ボタンが 外れました。",
            "exVi": "Cúc áo bị tuột ra."
        },
        "ta": {
            "kanji": "外す",
            "kana": "はずす",
            "masu": "はずします",
            "te": "はずして",
            "particle": "を",
            "example": "暑いので ネクタイを 外します。",
            "exVi": "Nóng quá nên tháo cà vạt ra."
        },
        "note": "はずれる (Tự) vs はずす (Tha đuôi -su)"
    },
    {
        "id": 39,
        "cat": "appliance",
        "catName": "Thiết bị & Đồ vật",
        "pattern": "-u / -asu",
        "meaning": "Kêu, reo / Bấm còi, rung chuông",
        "ji": {
            "kanji": "鳴る",
            "kana": "なる",
            "masu": "なります",
            "te": "なって",
            "particle": "が",
            "example": "電話のベルが 鳴っています。",
            "exVi": "Chuông điện thoại đang reo."
        },
        "ta": {
            "kanji": "鳴らす",
            "kana": "ならす",
            "masu": "ならします",
            "te": "ならして",
            "particle": "を",
            "example": "車のクラクションを 鳴らします。",
            "exVi": "Bấm còi xe ô tô."
        },
        "note": "なる (Tự) vs ならす (Tha đuôi -su)"
    },
    {
        "id": 40,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -asu",
        "meaning": "Cháy / Đốt cháy (rác, lửa)",
        "ji": {
            "kanji": "燃える",
            "kana": "もえる",
            "masu": "もえます",
            "te": "もえて",
            "particle": "が",
            "example": "ごみが よく 燃えます。",
            "exVi": "Rác cháy đượm."
        },
        "ta": {
            "kanji": "燃やす",
            "kana": "もやす",
            "masu": "もやします",
            "te": "もやして",
            "particle": "を",
            "example": "庭で 落ち葉を 燃やします。",
            "exVi": "Đốt lá khô trong vườn."
        },
        "note": "もえる (Tự) vs もやす (Tha đuôi -su)"
    },
    {
        "id": 41,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-eru / -su",
        "meaning": "Chảy / Xả, phát (nước, nhạc)",
        "ji": {
            "kanji": "流れる",
            "kana": "ながれる",
            "masu": "ながれます",
            "te": "ながれて",
            "particle": "が",
            "example": "きれいな 川が 流れています。",
            "exVi": "Dòng sông êm đềm đang chảy."
        },
        "ta": {
            "kanji": "流す",
            "kana": "ながす",
            "masu": "ながします",
            "te": "ながして",
            "particle": "を",
            "example": "トイレの 水を 流してください。",
            "exVi": "Xin hãy xả nước bồn cầu."
        },
        "note": "ながれる (Tự) vs ながす (Tha đuôi -su)"
    },
    {
        "id": 42,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -su",
        "meaning": "Đổ, ngã / Đốn ngã, lật đổ",
        "ji": {
            "kanji": "倒れる",
            "kana": "たおれる",
            "masu": "たおれます",
            "te": "たおれて",
            "particle": "が",
            "example": "強い風で 木が 倒れました。",
            "exVi": "Cây bị đổ do gió to."
        },
        "ta": {
            "kanji": "倒す",
            "kana": "たおす",
            "masu": "たおします",
            "te": "たおして",
            "particle": "を",
            "example": "木を 倒します。",
            "exVi": "Chặt đốn đổ thân cây."
        },
        "note": "たおれる (Tự) vs たおす (Tha đuôi -su)"
    },
    {
        "id": 43,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -u",
        "meaning": "Đứt, hết pin / Cắt (dây, giấy, kết nối)",
        "ji": {
            "kanji": "切れる",
            "kana": "きれる",
            "masu": "きれます",
            "te": "きれて",
            "particle": "が",
            "example": "糸が 切れてしまいました。",
            "exVi": "Sợi chỉ lỡ bị đứt mất rồi."
        },
        "ta": {
            "kanji": "切る",
            "kana": "きる",
            "masu": "きります",
            "te": "きって",
            "particle": "を",
            "example": "はさみで 紙を 切ります。",
            "exVi": "Dùng kéo cắt giấy."
        },
        "note": "きれる (Tự) vs きる (Tha)"
    },
    {
        "id": 44,
        "cat": "appliance",
        "catName": "Thiết bị & Đồ vật",
        "pattern": "-u / -eru",
        "meaning": "Dính vào / Gắn, dán lên",
        "ji": {
            "kanji": "付く",
            "kana": "つく",
            "masu": "つきます",
            "te": "ついて",
            "particle": "が",
            "example": "服に 汚れが つきました。",
            "exVi": "Vết bẩn dính vào quần áo."
        },
        "ta": {
            "kanji": "付ける",
            "kana": "つける",
            "masu": "つけます",
            "te": "つけて",
            "particle": "を",
            "example": "封筒に 切手を 付けます (貼ります)。",
            "exVi": "Dán tem lên phong bì thư."
        },
        "note": "つく (Tự) vs つける (Tha)"
    },
    {
        "id": 45,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-eru / -u",
        "meaning": "Tuột ra / Lấy, hái (quả, cúc)",
        "ji": {
            "kanji": "取れる",
            "kana": "とれる",
            "masu": "とれます",
            "te": "とれて",
            "particle": "が",
            "example": "シャツの ボタンが 取れました。",
            "exVi": "Cúc áo sơ mi bị tuột."
        },
        "ta": {
            "kanji": "取る",
            "kana": "とる",
            "masu": "とります",
            "te": "とって",
            "particle": "を",
            "example": "木から りんごを 取ります。",
            "exVi": "Hái quả táo từ trên cây."
        },
        "note": "とれる (Tự) vs とる (Tha)"
    },
    {
        "id": 46,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-aru / -eru",
        "meaning": "Truyền tới / Nhắn lại, truyền đạt ý nghĩa",
        "ji": {
            "kanji": "伝わる",
            "kana": "つたわる",
            "masu": "つたわります",
            "te": "つたわって",
            "particle": "が",
            "example": "彼の 気持ちが 伝わりました。",
            "exVi": "Tâm ý của anh ấy đã được thấu hiểu."
        },
        "ta": {
            "kanji": "伝える",
            "kana": "つたえる",
            "masu": "つたえます",
            "te": "つたえて",
            "particle": "を",
            "example": "先生に メッセージを 伝えます。",
            "exVi": "Nhắn lại lời nhắn cho thầy giáo."
        },
        "note": "つたわる (Tự) vs つたえる (Tha)"
    },
    {
        "id": 47,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-u / -asu",
        "meaning": "Trôi qua, qua / Để cho qua, làm trải qua",
        "ji": {
            "kanji": "通る",
            "kana": "とおる",
            "masu": "とおります",
            "te": "とおって",
            "particle": "が",
            "example": "車が 目の前を 通りました。",
            "exVi": "Chiếc xe chạy ngang qua trước mắt."
        },
        "ta": {
            "kanji": "通す",
            "kana": "とおす",
            "masu": "とおします",
            "te": "とおして",
            "particle": "を",
            "example": "針に 糸を 通します。",
            "exVi": "Xâu sợi chỉ qua lỗ kim."
        },
        "note": "とおる (Tự) vs とおす (Tha đuôi -su)"
    },
    {
        "id": 48,
        "cat": "damage",
        "catName": "Hư hỏng & Rơi vỡ",
        "pattern": "-eru / -su",
        "meaning": "Lẫn vào / Trộn lẫn, hòa trộn",
        "ji": {
            "kanji": "混ざる",
            "kana": "まざる",
            "masu": "まざります",
            "te": "まざって",
            "particle": "が",
            "example": "水と油は 混ざりません。",
            "exVi": "Nước và dầu không hòa lẫn vào nhau."
        },
        "ta": {
            "kanji": "混ぜる",
            "kana": "まぜる",
            "masu": "まぜます",
            "te": "まぜて",
            "particle": "を",
            "example": "卵と牛乳を よく 混ぜます。",
            "exVi": "Khuấy đều trứng và sữa."
        },
        "note": "まざる (Tự) vs まぜる (Tha)"
    },
    {
        "id": 49,
        "cat": "life",
        "catName": "Sinh hoạt thường nhật",
        "pattern": "-u / -asu",
        "meaning": "Quay tròn / Vặn, xoay (vô lăng, chìa khóa)",
        "ji": {
            "kanji": "回る",
            "kana": "まわる",
            "masu": "まわります",
            "te": "まわって",
            "particle": "が",
            "example": "地球は 太陽の周りを 回ります。",
            "exVi": "Trái Đất quay xung quanh Mặt Trời."
        },
        "ta": {
            "kanji": "回す",
            "kana": "まわす",
            "masu": "まわします",
            "te": "まわして",
            "particle": "を",
            "example": "鍵を 回して ドアを開けます。",
            "exVi": "Vặn chìa khóa để mở cửa."
        },
        "note": "まわる (Tự) vs まわす (Tha đuôi -su)"
    },
    {
        "id": 50,
        "cat": "change",
        "catName": "Biến đổi & Trạng thái",
        "pattern": "-u / -asu",
        "meaning": "Khỏi / Chữa trị (bảo vệ, gìn giữ)",
        "ji": {
            "kanji": "助かる",
            "kana": "たすかる",
            "masu": "たすかります",
            "te": "たすかって",
            "particle": "が",
            "example": "手伝ってもらって 助かりました！",
            "exVi": "Được bạn giúp thật là may mắn / đỡ quá!"
        },
        "ta": {
            "kanji": "助ける",
            "kana": "たすける",
            "masu": "たすけます",
            "te": "たすけて",
            "particle": "を",
            "example": "川で 溺れている人を 助けます。",
            "exVi": "Cứu người bị đuối nước trên sông."
        },
        "note": "たすかる (Tự) vs たすける (Tha)"
    }
]

quiz_data = [
    {
        "id": 1,
        "question": "部屋が 暑いですね。窓を ________ ください。",
        "options": ["開いて (あいて)", "開けて (あけて)", "閉まって (しまって)", "閉めて (しめて)"],
        "answer": 1,
        "explain": "Ta thấy có tân ngữ và trợ từ <strong>窓を</strong> + yêu cầu người khác làm gì đó (<strong>～てください</strong>) nên bắt buộc dùng <strong>Tha động từ 開けて</strong> (mở cửa). (開いて là Tự động từ đi với が)."
    },
    {
        "id": 2,
        "question": "あれ？ 教室の 電気が ________ いますね。まだ 誰か いるのかな。",
        "options": ["つけて", "ついて", "消して", "消えて"],
        "answer": 1,
        "explain": "Chủ ngữ là <strong>電気が</strong> (trợ từ が) mô tả trạng thái tự nhiên trước mắt (đèn đang sáng) ➔ Dùng <strong>Tự động từ: ついて います</strong>."
    },
    {
        "id": 3,
        "question": "出かける 前に、必ず エアコンを ________ おきます。",
        "options": ["消して", "消えて", "止まって", "壊れて"],
        "answer": 0,
        "explain": "Cấu trúc chuẩn bị trước <strong>～を + Vて おきます</strong> bắt buộc đi với <strong>Tha động từ</strong> ➔ <strong>エアコンを 消して おきます</strong> (tắt máy lạnh trước)."
    },
    {
        "id": 4,
        "question": "大変だ！ 大切な コップが 床に 落ちて ________ しまいました。",
        "options": ["割って", "割れて", "壊して", "汚して"],
        "answer": 1,
        "explain": "Chủ ngữ <strong>コップが</strong> (cái cốc) bị rơi và lỡ vỡ mất (sự cố ngoài ý muốn) ➔ Dùng <strong>Tự động từ: 割れて</strong> しまいました."
    },
    {
        "id": 5,
        "question": "危ないですから、ここに 車を ________ ください。",
        "options": ["止まらないで", "止めないで", "落ちないで", "落とさないで"],
        "answer": 1,
        "explain": "Cụm 'dừng/đỗ xe' có tác động của tài xế: <strong>車を 止める</strong> (Tha động từ) ➔ Khuyên cấm: <strong>車を 止めないで ください</strong>."
    },
    {
        "id": 6,
        "question": "あ、ポケットから お金が ________ そうですよ！",
        "options": ["落ち", "落とし", "壊れ", "破れ"],
        "answer": 0,
        "explain": "Trợ từ là <strong>お金が</strong> mô tả sự vật sắp rơi ➔ Dùng gốc Vます của <strong>Tự động từ: 落ちそう</strong> (suýt rơi)."
    },
    {
        "id": 7,
        "question": "会議室の 壁に 今月の 予定表が ________ あります。",
        "options": ["貼って", "ついて", "並んで", "入って"],
        "answer": 0,
        "explain": "Cấu trúc <strong>N が + V(tha)て あります</strong> diễn tả hành động có chủ ý do ai đó đã làm sẵn ➔ <strong>貼る (dán) là Tha động từ</strong>: 予定表が 貼って あります."
    },
    {
        "id": 8,
        "question": "明日は 朝 早く 起きなければ ならないので、目覚まし時計を 6時に ________ おきます。",
        "options": ["鳴って", "鳴らして", "覚めて", "起きて"],
        "answer": 1,
        "explain": "Có trợ từ <strong>目覚まし時計を</strong> (chủ động hẹn giờ chuông) kết hợp cấu trúc chuẩn bị trước <strong>～ておきます</strong> ➔ Dùng <strong>Tha động từ 鳴らして</strong>."
    },
    {
        "id": 9,
        "question": "服に ケチャップが ________ しまいました。どうしよう！",
        "options": ["汚して", "ついて", "落として", "破って"],
        "answer": 1,
        "explain": "Vết bẩn dính vào quần áo dùng Tự động từ <strong>付く (つく)</strong>: ケチャップが ついて しまいました."
    },
    {
        "id": 10,
        "question": "スーパーの 前に たくさんの 自転車が ________ います。",
        "options": ["並べて", "並んで", "集めて", "止めて"],
        "answer": 1,
        "explain": "Trợ từ <strong>自転車が</strong> mô tả trạng thái hàng xe đang xếp ngay ngắn ➔ Dùng <strong>Tự động từ: 並んで います</strong>. (並べて là Tha động từ)."
    },
    {
        "id": 11,
        "question": "ビールが 冷蔵庫で よく ________ いますから、今すぐ 飲みましょう！",
        "options": ["冷やして", "冷えて", "温めて", "沸かして"],
        "answer": 1,
        "explain": "Bia đang ở trạng thái mát lạnh ngon lành (<strong>ビールが</strong>) ➔ Dùng <strong>Tự động từ: 冷えて います</strong>."
    },
    {
        "id": 12,
        "question": "パーティーの 前に、ビールを 冷蔵庫に 入れて ________ おきます。",
        "options": ["冷えて", "冷やして", "温まって", "沸いて"],
        "answer": 1,
        "explain": "Người nói chủ động ướp lạnh bia (<strong>ビールを</strong>) để chuẩn bị tiệc ➔ Dùng <strong>Tha động từ: 冷やして おきます</strong>."
    },
    {
        "id": 13,
        "question": "風邪が すっかり ________ ので、明日から 会社に 行きます。",
        "options": ["治した", "治った", "直した", "変えた"],
        "answer": 1,
        "explain": "Bệnh cảm tự thuyên giảm, khỏi hẳn (<strong>風邪が</strong>) ➔ Dùng <strong>Tự động từ: 治った</strong> (なおった)."
    },
    {
        "id": 14,
        "question": "駅前に 新しい ショッピングセンターが ________。",
        "options": ["建てました", "立ちました", "開けました", "止めました"],
        "answer": 1,
        "explain": "Trung tâm thương mại tự mọc lên/được dựng lên (<strong>センターが</strong>) ➔ Dùng <strong>Tự động từ: 立ちました</strong>."
    },
    {
        "id": 15,
        "question": "すみません、この パソコンが ________ しまったんですが、見て いただけませんか。",
        "options": ["壊して", "壊れて", "割って", "破れて"],
        "answer": 1,
        "explain": "Máy tính bị hỏng (<strong>パソコンが</strong>) ➔ Dùng <strong>Tự động từ: 壊れて しまった</strong>."
    },
    {
        "id": 16,
        "question": "シャツの ボタンが ________ いますよ。取れそうですね。",
        "options": ["外して", "外れて", "落として", "破れて"],
        "answer": 1,
        "explain": "Cúc áo bị tuột ra (<strong>ボタンが</strong>) ➔ Dùng <strong>Tự động từ: 外れて います</strong>."
    },
    {
        "id": 17,
        "question": "最近、日本語を 勉強する 外国人が ________ きましたね。",
        "options": ["増えて", "増やして", "減らして", "集めて"],
        "answer": 0,
        "explain": "Số lượng người tăng lên tự nhiên (<strong>外国人が</strong>) ➔ Dùng <strong>Tự động từ: 増えて</strong> きました."
    },
    {
        "id": 18,
        "question": "昨日 なくした 財布が 交番で ________！ 本当に よかった。",
        "options": ["見つけました", "見つかりました", "落としました", "忘れました"],
        "answer": 1,
        "explain": "Chiếc ví được tìm thấy ở đồn cảnh sát (<strong>財布が</strong>) ➔ Dùng <strong>Tự động từ: 見つかりました</strong>."
    },
    {
        "id": 19,
        "question": "お客さんが 来る 前に、部屋の 掃除を ________ しまいました。",
        "options": ["終わって", "終えて", "始まって", "止まって"],
        "answer": 1,
        "explain": "Chủ động hoàn thành việc dọn phòng (<strong>掃除を</strong>) ➔ Dùng <strong>Tha động từ: 終えて しまいました</strong>."
    },
    {
        "id": 20,
        "question": "寒いですから、ドアを ________ ください。",
        "options": ["閉まって", "閉めて", "開いて", "開けて"],
        "answer": 1,
        "explain": "Vì trời lạnh nên yêu cầu đóng cửa (<strong>ドアを</strong>) ➔ Dùng <strong>Tha động từ: 閉めて ください</strong>."
    }
]

# Write data JS file
os.makedirs(os.path.join(WORKSPACE, "assets/data"), exist_ok=True)
data_file = os.path.join(WORKSPACE, "assets/data/tu_tha_dong_tu_data.js")
with open(data_file, "w", encoding="utf-8") as f:
    f.write("/* 50 Pairs of Transitive & Intransitive Verbs (自動詞・他動詞) & 20 Practice Quizzes */\n")
    f.write("window.TU_THA_PAIRS_DATA = " + json.dumps(pairs_data, ensure_ascii=False, indent=2) + ";\n")
    f.write("window.TU_THA_QUIZ_DATA = " + json.dumps(quiz_data, ensure_ascii=False, indent=2) + ";\n")

print(f"Generated data file: {data_file}")
