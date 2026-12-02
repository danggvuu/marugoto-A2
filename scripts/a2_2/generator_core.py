# -*- coding: utf-8 -*-
"""
Core Generator utilities for Marugoto A2-2 Lessons.
Provides shared SVG rendering, JS builder with quiz balancing,
and unified responsive HTML lesson page generation.
"""

import json
import hashlib
from html import escape
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[2]


def make_svg(label, icon, color1="#4f46e5", color2="#7c3aed"):
    gradient_id = "g_" + hashlib.sha256(label.encode("utf-8")).hexdigest()[:16]
    return f'''<svg viewBox="0 0 240 120" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="{gradient_id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{color1}"/>
      <stop offset="100%" stop-color="{color2}"/>
    </linearGradient>
  </defs>
  <rect width="240" height="120" rx="14" fill="url(#{gradient_id})"/>
  <circle cx="120" cy="50" r="30" fill="rgba(255,255,255,0.2)"/>
  <text x="120" y="60" text-anchor="middle" font-size="32">{icon}</text>
</svg>'''


def build_js_file(dest_path, vocab_list, verb_list, quiz_list, badge_name, typing_list=None, kanji_practice_list=None):
    """
    Builds the lesson JS file with balanced quiz positions (4, 4, 4, 3 distribution)
    and full flashcard / verb lab interactive handlers.
    """
    expected_quiz_count = 20 if badge_name in {f"Bài {number} (A2-2)" for number in range(1, 5)} else 15
    assert len(quiz_list) == expected_quiz_count, (
        f"{badge_name} quiz must contain exactly {expected_quiz_count} questions, got {len(quiz_list)}"
    )

    # Keep the shipped 15 answer positions stable; balance any new practice items separately.
    legacy_count = 15 if expected_quiz_count == 20 else expected_quiz_count
    positions = [i % 4 for i in range(legacy_count)]
    random.Random(badge_name).shuffle(positions)
    if expected_quiz_count > legacy_count:
        answer_counts = [positions.count(index) for index in range(4)]
        positions.extend(index for index, count in enumerate(answer_counts) for _ in range(5 - count))

    processed_quiz = []
    for q, position in zip(quiz_list, positions):
        assert len(q["options"]) == 4, f"Each question must have 4 options: {q['q']}"
        answer = q["options"][q["correct"]]
        options = [option for i, option in enumerate(q["options"]) if i != q["correct"]]
        options.insert(position, answer)
        processed_quiz.append({**q, "options": options, "correct": position})

    # Prepare vocab objects
    processed_vocab = []
    for idx, v in enumerate(vocab_list, 1):
        processed_vocab.append({
            "id": idx,
            "cat": "vocab",
            "catName": "Từ Vựng",
            "badge": badge_name,
            "jp": v["jp"],
            "kana": v["kana"],
            "kanji": v["kanji"],
            "romaji": v["romaji"],
            "vi": v["vi"],
            "svg": make_svg(v["vi"], v.get("icon", "📖"))
        })

    practice_data = ""
    practice_export = ""
    if typing_list:
        practice_data = f'''\n\nconst SENTENCE_PRACTICE_DATA = {json.dumps(typing_list, ensure_ascii=False, indent=2)};

const KANJI_PRACTICE_DATA = {json.dumps(kanji_practice_list or [], ensure_ascii=False, indent=2)};'''
        practice_export = '''
if (typeof SENTENCE_PRACTICE_DATA !== "undefined") window.SENTENCE_PRACTICE_DATA = SENTENCE_PRACTICE_DATA;
if (typeof KANJI_PRACTICE_DATA !== "undefined") window.KANJI_PRACTICE_DATA = KANJI_PRACTICE_DATA;'''

    js_content = f'''/* Marugoto A2-2 {badge_name} - Extracted Data & Logic */
const VOCAB_DATA = {json.dumps(processed_vocab, ensure_ascii=False, indent=2)};

const VERB_DATA = {json.dumps(verb_list, ensure_ascii=False, indent=2)};

const QUIZ_DATA = {json.dumps(processed_quiz, ensure_ascii=False, indent=2)};{practice_data}

function escapeLessonText(value) {{
    return String(value).replace(/&/g, '&amp;').replace(/</g, '&lt;')
        .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}}

// Render Verb Lab
function initVerbLab() {{
    const row = document.getElementById('verbSelectorRow');
    if (!row || !VERB_DATA.length) return;
    row.innerHTML = '';
    VERB_DATA.forEach((v, idx) => {{
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `btn-verb-chip ${{idx === 0 ? 'active' : ''}}`;
        btn.textContent = `${{v.masu}} (${{v.vi}})`;
        btn.onclick = () => selectVerb(idx);
        row.appendChild(btn);
    }});
    selectVerb(0);
}}

function selectVerb(idx) {{
    const chips = document.querySelectorAll('.btn-verb-chip');
    chips.forEach((c, i) => c.classList.toggle('active', i === idx));
    const v = VERB_DATA[idx];
    if (!v) return;

    const elMasu = document.getElementById('morphMasu');
    const elVi = document.getElementById('morphVi');
    const elTe = document.getElementById('morphTe');
    const elForm1 = document.getElementById('morphTeIki');
    const elForm2 = document.getElementById('morphTeKi');
    const elForm2Label = document.getElementById('morphForm2Label');
    const elForm3 = document.getElementById('morphMashou');

    if (elMasu) elMasu.textContent = v.masu || '---';
    if (elVi) elVi.textContent = v.vi || '---';
    if (elTe) elTe.textContent = v.te || '---';
    if (elForm1) elForm1.textContent = v.form1 || '---';
    if (elForm2) elForm2.textContent = v.form2 || '---';
    if (elForm2Label) elForm2Label.textContent = v.form2Label || 'Ví dụ chia thể (bổ trợ)';
    if (elForm3) elForm3.textContent = v.form3 || '---';
}}

// Render Flashcards
function initFlashcards() {{
    const grid = document.getElementById('flashcardGrid');
    if (!grid) return;
    grid.innerHTML = '';
    VOCAB_DATA.forEach(v => {{
        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'fc-item';
        card.setAttribute('aria-label', `Nghe ${{v.jp}}`);
        card.onclick = () => {{
            if (typeof speakText === 'function') speakText(v.kana || v.jp);
        }};
        card.innerHTML = `
            <span class="fc-svg-wrap" aria-hidden="true">${{v.svg}}</span>
            <span class="fc-content">
                <span class="fc-jp" lang="ja">${{escapeLessonText(v.jp)}}</span>
                <span class="fc-kana" lang="ja">${{escapeLessonText(v.kana)}}</span>
                <span class="fc-romaji">${{escapeLessonText(v.romaji)}}</span>
                <span class="fc-vi">${{escapeLessonText(v.vi)}}</span>
                <span class="fc-listen">🔊 Nghe phát âm</span>
            </span>
        `;
        grid.appendChild(card);
    }});
}}

// Render Quiz
function initQuiz() {{
    const c = document.getElementById('quizContainer');
    if (!c) return;
    c.innerHTML = '';
    QUIZ_DATA.forEach((q, qIdx) => {{
        const qBox = document.createElement('div');
        qBox.className = 'quiz-card';
        const revision = q.reviewVersion || 'a22-reviewed-v2';
        const optsHtml = q.options.map((opt, oIdx) => `
            <button type="button" class="quiz-opt" onclick="checkQuizAnswer(this, ${{qIdx}}, ${{oIdx}}, '${{revision}}')">${{escapeLessonText(opt)}}</button>
        `).join('');
        qBox.innerHTML = `
            <div class="quiz-q"><b>Câu ${{qIdx + 1}}:</b> ${{escapeLessonText(q.q)}}</div>
            <div class="quiz-opts">${{optsHtml}}</div>
            <div class="quiz-explain" id="explain-${{qIdx}}">💡 ${{escapeLessonText(q.explain)}}</div>
        `;
        c.appendChild(qBox);
    }});
}}

function checkQuizAnswer(btn, qIdx, oIdx, revision) {{
    const q = QUIZ_DATA[qIdx];
    if (!q || revision !== (q.reviewVersion || 'a22-reviewed-v2') || btn.disabled) return;
    const parent = btn.parentElement;
    const allBtns = parent.querySelectorAll('.quiz-opt');
    allBtns.forEach(b => b.disabled = true);
    if (oIdx === q.correct) {{
        btn.classList.add('correct');
    }} else {{
        btn.classList.add('wrong');
        allBtns[q.correct].classList.add('correct');
    }}
    const exp = document.getElementById(`explain-${{qIdx}}`);
    if (exp) exp.style.display = 'block';
}}

function initLessonInteractive() {{
    initVerbLab();
    initFlashcards();
    initQuiz();
}}

if (document.readyState === 'loading') {{
    document.addEventListener('DOMContentLoaded', initLessonInteractive);
}} else {{
    initLessonInteractive();
}}

if (typeof VOCAB_DATA !== "undefined") window.VOCAB_DATA = VOCAB_DATA;{practice_export}
'''
    dest_path.write_text(js_content, encoding="utf-8")
    print(f"Created {dest_path}")


def build_lesson_html(
    dest_path,
    topic_num,
    topic_name_jp,
    lesson_num,
    lesson_title,
    quote,
    subtitle,
    vocab_count,
    grammar_count,
    verb_count,
    kanji_count,
    grammar_blocks,
    kanji_cards,
    js_filename,
    section_links=None,
    morph_labels=None,
    quiz_count=15,
    sentence_practice_count=0,
    kanji_supplement=None
):
    grammar_html = "\n".join(grammar_blocks)

    stroke_data = json.loads((ROOT / "data/reference/kanji_strokes_a2_2.json").read_text(encoding="utf-8"))["characters"]
    kanji_cards_html = []
    for k in kanji_cards:
        if len(k.get("char", "")) != 1:
            raise ValueError("Kanji study cards must contain exactly one character")
        examples = "".join(
            f'<li><span lang="ja">{escape(ex["word"])} ({escape(ex["reading"])})</span>: {escape(ex["vi"])}'
            + (f'<small class="kanji-example-note">{escape(ex["note"])}</small>' if ex.get("note") else "") + '</li>'
            for ex in k["examples"]
        )
        paths = stroke_data[k["char"]]["paths"]
        if len(paths) != k["strokes"]:
            raise ValueError(f"Stroke count mismatch for {k['char']}")
        stroke_id = f"lesson-{lesson_num}-{ord(k['char']):x}"
        definitions = "".join(f'<path id="{stroke_id}-{i}" d="{escape(path, quote=True)}"/>' for i, path in enumerate(paths))
        steps = "".join(
            f'<li><svg viewBox="0 0 109 109" role="img" aria-label="{k["char"]}: nét {step + 1}/{len(paths)}">'
            + '<path d="M54.5 0V109M0 54.5H109" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="3 3"/>'
            + '<g fill="none" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">'
            + "".join(f'<use href="#{stroke_id}-{i}" stroke="{"#e74c3c" if i == step else "#334155" if i < step else "#e2e8f0"}"/>' for i in range(len(paths)))
            + f'</g></svg><span>Nét {step + 1}</span></li>' for step in range(len(paths))
        )
        kanji_cards_html.append(f'''        <div class="kanji-detail-card" data-kanji="{k["char"]}">
            <div class="kanji-big-char" lang="ja">{k["char"]}</div>
            <div class="kanji-info">
                <div class="kanji-hv-title">{escape(k["hv"])} <span class="kanji-strokes-badge">{k["strokes"]} nét</span></div>
                <p>{escape(k["meaning"])}</p>
                <div class="kanji-readings"><strong>On (âm Hán):</strong> <span lang="ja">{escape(k["on"])}</span><br>
                    <strong>Kun (âm Nhật):</strong> <span lang="ja">{escape(k["kun"])}</span></div>
                <strong>Từ ví dụ trong bài:</strong><ul>{examples}</ul>
                <details class="kanji-writing-guide" open>
                    <summary>Thứ tự nét vẽ ({k["strokes"]} nét)</summary>
                    <svg class="kanji-stroke-defs" aria-hidden="true"><defs>{definitions}</defs></svg>
                    <ol class="kanji-stroke-diagrams" aria-label="Thứ tự viết chữ {k["char"]}" tabindex="0">{steps}</ol>
                    <a class="kanji-writing-link" href="../kanji_a2.html?course=A2_2&amp;lesson={lesson_num}&amp;char={k["char"]}#tab-cards">Phát nét vẽ &amp; tập viết chữ {k["char"]}</a>
                </details>
            </div>
        </div>''')
    kanji_html = "\n".join(kanji_cards_html)
    supplement_html = ""
    if kanji_supplement:
        word_rows = "".join(
            f'<tr data-word="{escape(item["word"], quote=True)}"><td>{index}</td>'
            f'<td lang="ja">{escape(item["word"])}</td><td lang="ja">{escape(item["kana"])}</td>'
            f'<td>{escape(item["mean"])}'
            + (f'<small class="kanji-example-note">{escape(item["note"])}</small>' if item.get("note") else "") + '</td></tr>'
            for index, item in enumerate(kanji_supplement, 1)
        )
        supplement_html = f'''        <details class="kanji-wordlist" open>
            <summary>Danh sách bổ sung Bài {lesson_num}: {len(kanji_supplement)} từ Kanji</summary>
            <p>Danh sách bạn bổ sung được giữ theo đúng thứ tự. Các chữ trong từ cũng có thẻ On/Kun và hướng dẫn nét vẽ bên dưới. Trên điện thoại, vuốt ngang bảng để xem đủ các cột.</p>
            <div class="kanji-word-table-wrap" tabindex="0" role="region" aria-label="Bảng từ Kanji Bài {lesson_num}, có thể cuộn ngang"><table class="kanji-word-table" aria-label="Danh sách Kanji bổ sung Bài {lesson_num}">
                <thead><tr><th scope="col">STT</th><th scope="col">Từ Kanji</th><th scope="col">Hiragana</th><th scope="col">Nghĩa tiếng Việt / lưu ý</th></tr></thead>
                <tbody>{word_rows}</tbody>
            </table></div>
        </details>
'''

    if section_links:
        sec_links_html = "\n        ".join(section_links)
    else:
        sec_links_html = '''<a href="#sec-grammar1" class="sec-link">① Ngữ Pháp 1</a>
        <a href="#sec-grammar2" class="sec-link">② Ngữ Pháp 2</a>
        <a href="#sec-grammar3" class="sec-link">③ Ngữ Pháp 3</a>'''

    if not morph_labels:
        morph_labels = {
            "form1": "Dạng ～ています (tiếp diễn / trạng thái)",
            "form2": "Thể Quá Khứ Ngắn (~ta)",
            "form3": "Thể Từ Điển (~ru / jisho)"
        }

    site_theme_version = 13 if sentence_practice_count else 12
    sentence_link = f'        <a href="#sec-sentence-practice" class="sec-link">⌨️ Luyện Gõ {sentence_practice_count} Câu</a>\n' if sentence_practice_count else ''
    sentence_section = '    <section class="content-section" id="sec-sentence-practice"></section>\n\n' if sentence_practice_count else ''
    sentence_script = '<script src="../assets/js/typing-sentence-practice.js?v=3" defer></script>\n' if sentence_practice_count else ''

    html_content = f'''<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="referrer" content="no-referrer">
    <title>Cẩm Nang & Luyện Tập Toàn Diện Bài {lesson_num} (A2-2) | {quote}</title>
    <meta name="description" content="Chinh phục toàn diện Marugoto A2-2 Bài {lesson_num}: {quote}. Đầy đủ ngữ pháp, Flashcard từ vựng, luyện gõ và Mini Test {quiz_count} câu có giải thích chi tiết.">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Sans+JP:wght@400;500;700;900&display=swap" rel="stylesheet">
    <!-- Animate UI Core -->
    <link rel="stylesheet" href="../assets/css/animate-ui.css">
    <script src="../assets/js/animate-ui.js" defer></script>
    <script src="../assets/js/audio-engine.js?v=2"></script>
    <link rel="stylesheet" href="../assets/css/lesson-a2-core.css?v=1">
    <link rel="stylesheet" href="../assets/css/site-theme.css?v={site_theme_version}">
    <link rel="stylesheet" href="../assets/css/lesson-a2-2.css?v=3">
</head>
<body class="lesson-a2-2">

<div class="main-container">
    <!-- Global Hub Navigation Placeholder -->
    <div id="navbar-placeholder"></div>

    <!-- Sticky Section Sub-Nav -->
    <div class="section-nav">
        {sec_links_html}
        <a href="#sec-verb-lab" class="sec-link">🔬 Biến Thể Động Từ</a>
        <a href="#sec-vocab" class="sec-link">🎴 {vocab_count} Flashcard</a>
        <a href="#sec-typing-practice" class="sec-link">⌨️ Luyện Gõ Từ Vựng</a>
{sentence_link}        <a href="#sec-kanji" class="sec-link">⛩️ {kanji_count} Chữ Kanji</a>
        <a href="#sec-quiz" class="sec-link">📝 Mini Test {quiz_count} Câu</a>
    </div>

    <!-- Hero Banner -->
    <div class="hero-banner">
        <div class="hero-badge">TOPIC {topic_num}: {topic_name_jp} • BÀI {lesson_num} (MARUGOTO A2-2)</div>
        <h1 class="hero-title">CHINH PHỤC TOÀN DIỆN BÀI {lesson_num} (A2-2)</h1>
        <div class="hero-jp-quote">
            <span>「{quote}」</span>
            <button type="button" class="btn-speak" style="background:rgba(255,255,255,0.2); border-color:#818cf8; color:#fff;" onclick="speakText('{quote}')">🔊</button>
        </div>
        <p class="hero-subtitle">
            {subtitle}
        </p>
        <div class="hero-stats-row">
            <div class="stat-card">
                <div class="stat-number">{vocab_count}</div>
                <div class="stat-label">Từ vựng Flashcard</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{grammar_count}</div>
                <div class="stat-label">Chuyên đề ngữ pháp</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{verb_count}</div>
                <div class="stat-label">Động từ mẫu Lab</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{kanji_count}</div>
                <div class="stat-label">Chữ Kanji riêng lẻ</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{quiz_count}</div>
                <div class="stat-label">Câu Mini Test</div>
            </div>
        </div>
    </div>

    <!-- Grammar Sections -->
{grammar_html}

    <!-- Verb Lab Section -->
    <section class="content-section" id="sec-verb-lab">
        <div class="section-header">
            <h2 class="section-title"><span>🔬</span> Phòng Thí Nghiệm Biến Thể Động Từ</h2>
            <span class="section-tag">Interactive Verb Morph</span>
        </div>
        <p style="margin-bottom: 16px; color: #475569;">Bảng chia thể là phần luyện tập bổ trợ; các mục ngữ pháp chính thức của bài nằm ở phần trên.</p>
        
        <div class="verb-selector-row" id="verbSelectorRow"></div>

        <div class="morph-display-box">
            <div class="morph-grid">
                <div class="morph-cell">
                    <span class="morph-label">Thể Lịch Sự (~masu)</span>
                    <span class="morph-val" id="morphMasu">---</span>
                </div>
                <div class="morph-cell">
                    <span class="morph-label">Ý Nghĩa Tiếng Việt</span>
                    <span class="morph-val" id="morphVi" style="color: #6366f1;">---</span>
                </div>
                <div class="morph-cell">
                    <span class="morph-label">Thể TE (~te)</span>
                    <span class="morph-val" id="morphTe">---</span>
                </div>
                <div class="morph-cell">
                    <span class="morph-label">{morph_labels['form1']}</span>
                    <span class="morph-val" id="morphTeIki">---</span>
                </div>
                <div class="morph-cell">
                    <span class="morph-label" id="morphForm2Label">{escape(morph_labels['form2'])}</span>
                    <span class="morph-val" id="morphTeKi">---</span>
                </div>
                <div class="morph-cell">
                    <span class="morph-label">{morph_labels['form3']}</span>
                    <span class="morph-val" id="morphMashou">---</span>
                </div>
            </div>
        </div>
    </section>

    <!-- Vocab 3D Flashcard Section -->
    <section class="content-section" id="sec-vocab">
        <div class="section-header">
            <h2 class="section-title"><span>🎴</span> Flashcard từ vựng theo chủ đề ({vocab_count} mục)</h2>
            <span class="section-tag">Có từ mở rộng để luyện thêm</span>
        </div>
        <p style="margin-bottom: 16px; color: #475569;">Bộ thẻ gồm từ theo chủ đề và một số từ mở rộng; không thay thế danh sách từ vựng đầy đủ trong sách. Bấm thẻ để nghe cách đọc.</p>
        <div class="flashcard-grid" id="flashcardGrid"></div>
    </section>

    <!-- Typing Practice Section -->
    <section class="content-section" id="sec-typing-practice"></section>

{sentence_section}    <!-- Kanji Section -->
    <section class="content-section" id="sec-kanji">
        <div class="section-header">
            <h2 class="section-title"><span>⛩️</span> Từng chữ Kanji trong Rikai Bài {lesson_num} ({kanji_count} chữ)</h2>
            <span class="section-tag">Chữ đơn · On / Kun</span>
        </div>
        <p>Học từng chữ trước, sau đó đọc từ ví dụ. On thường viết bằng katakana, Kun bằng hiragana; dấu chấm phân cách phần đuôi kana (ví dụ あつ.い → 暑い). Dấu — nghĩa là từ điển không liệt kê âm đó. Cách đọc của cả từ có thể có biến âm hoặc cách đọc đặc biệt; không ghép âm máy móc.</p>
        <p class="kanji-source">Từ ví dụ: Japan Foundation và danh sách bổ sung của người học (Bài 5–10). Âm đọc và số nét: <a href="https://www.edrdg.org/wiki/index.php/KANJIDIC_Project">KANJIDIC / EDRDG</a> qua <a href="https://kanjiapi.dev/">kanjiapi.dev</a>, <a href="https://www.edrdg.org/edrdg/licence.html">CC BY-SA 4.0</a>.</p>
        <p class="kanji-source">Nét vẽ: <a href="https://kanjivg.tagaini.net/">KanjiVG</a>, <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a>. Nét mới tô đỏ; vuốt dải hình để xem tiếp, hoặc mở phần phát nét và tập viết.</p>
{supplement_html}        <div class="kanji-grid">
{kanji_html}
        </div>
    </section>

    <!-- Mini Test -->
    <section class="content-section" id="sec-quiz">
        <div class="section-header">
            <h2 class="section-title"><span>📝</span> Mini Test Phản Xạ Bài {lesson_num} ({quiz_count} Câu)</h2>
            <span class="section-tag">Instant Feedback</span>
        </div>
        <p style="margin-bottom: 16px; color: #475569;">Chọn đáp án đúng nhất để kiểm tra khả năng tiếp thu bài học:</p>
        <div id="quizContainer"></div>
    </section>
</div>

<!-- Scripts -->
<script src="../assets/js/lessons/{js_filename}?v={3 if sentence_practice_count else 2}"></script>
<script src="../assets/js/nav-dropdown.js"></script>
<script src="../assets/nav.js?v=12" defer></script>
<script src="../assets/js/jp-typing-grader.js?v=1" defer></script>
<script src="../assets/js/typing-practice.js" defer></script>
{sentence_script}</body>
</html>
'''
    dest_path.write_text(html_content, encoding="utf-8")
    print(f"Created {dest_path}")
