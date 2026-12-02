"""Focused course-switching regressions. Run: python3 qa/browser/test_kanji_courses.py"""
import json
from pathlib import Path
import unittest

from playwright.sync_api import expect

try:
    from . import test_browser as harness
except ImportError:
    import test_browser as harness


class KanjiCourses(unittest.TestCase):
    setUpClass = classmethod(harness.StudyFlows.setUpClass.__func__)
    tearDownClass = classmethod(harness.StudyFlows.tearDownClass.__func__)
    setUp = harness.StudyFlows.setUp
    tearDown = harness.StudyFlows.tearDown
    go = harness.StudyFlows.go
    reload = harness.StudyFlows.reload

    def test_old_single_character_filter_does_not_hide_lesson_six(self):
        self.go('kanji_a2.html')
        self.page.evaluate('''() => localStorage.setItem(KANJI_CP_KEY, JSON.stringify({
            currentKanjiCourse:'A2_2', currentKanjiTab:'tab-cards',
            selectedLessons:['A2-2 L6'], searchQuery:'光', kanjiViewMode:'grid', kanjiCurrentPage:3,
            typingAnswers:{saved:'keep-this-answer'}, showHints:true
        }))''')
        self.reload()
        expect(self.page.locator('.kanji-card')).to_have_count(28)
        self.assertEqual(self.page.locator('#searchInput').input_value(), '')
        self.assertEqual(self.page.locator('.kanji-badge').last.inner_text(), '用')
        self.assertEqual(self.page.evaluate('typingAnswers'), {'saved':'keep-this-answer'})
        for route in ['lesson-button', 'range', 'chip']:
            with self.subTest(route=route):
                if route == 'chip':
                    self.page.locator('#preset-none').click()
                self.page.locator('#searchInput').fill('光')
                self.page.clock.run_for(150)
                if route == 'lesson-button':
                    expect(self.page.locator('.kanji-card')).to_have_count(1)
                    self.page.locator('#lesson-index-A2-2-L6').click()
                elif route == 'range':
                    self.page.locator('#btnToggleDrawer').click()
                    self.page.locator('#rangeStartBar').select_option('A2-2 L6')
                    self.page.locator('#rangeEndBar').select_option('A2-2 L6')
                    self.page.locator('.btn-range-apply').click()
                else:
                    self.page.locator('#chip-A2-2-L6').click()
                expect(self.page.locator('.kanji-card')).to_have_count(28)
                self.assertEqual(self.page.locator('#searchInput').input_value(), '')
                self.assertEqual(self.page.locator('#kanjiPaginationTop button, #kanjiPaginationBottom button').count(), 0)
        self.page.locator('[onclick="switchTab(\'tab-vocab-11-18\')"]').click()
        self.page.locator('#search121Input').fill('光')
        self.page.locator('[onclick="filter121Vocab(\'A2-2 L6\', this)"]').click()
        self.assertEqual(self.page.locator('#search121Input').input_value(), '')
        expect(self.page.locator('#table121Body .kanji-lookup-row')).to_have_count(28)

    def test_all_supplied_words_are_listed_by_lesson_and_new_characters_can_be_written(self):
        reference = json.loads((Path(__file__).resolve().parents[2] / 'data/reference/kanji_vocab_a2_2_supplement.json').read_text(encoding='utf-8'))
        for number, count in [(5,15), (6,19), (7,28), (8,14), (9,17), (10,18)]:
            with self.subTest(lesson=number):
                self.go(f'lessons/Marugoto_A2_2_Lesson_{number}.html')
                rows = self.page.locator('#sec-kanji .kanji-word-table tbody tr')
                self.assertEqual(rows.count(), count)
                actual = rows.evaluate_all('els => els.map(tr => [...tr.cells].slice(1).map(td => td.firstChild.textContent))')
                self.assertEqual(actual, [[item['word'],item['kana'],item['mean']] for item in reference[f'lesson_{number}']])
                for width in [390,1440]:
                    self.page.set_viewport_size({'width':width,'height':1000})
                    self.assertEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
                    self.assertTrue(self.page.locator('#sec-kanji .kanji-detail-card').evaluate_all('els => els.every(el => el.scrollWidth <= el.clientWidth)'))
        self.go('lessons/Marugoto_A2_2_Lesson_8.html')
        card = self.page.locator('#sec-kanji [data-kanji="研"]')
        self.assertIn('研究者 (けんきゅうしゃ)', card.inner_text())
        expect(card.locator('.kanji-stroke-diagrams li')).to_have_count(9)
        card.locator('.kanji-writing-link').click()
        detail = self.page.locator('.kanji-card[data-kanji="研"]')
        expect(self.page.locator('.kanji-card')).to_have_count(20)
        expect(detail.locator('.stroke-step-box')).to_have_count(9)
        detail.locator('[id^="btn-draw-"]').click()
        expect(detail.locator('.practice-canvas')).to_have_class('practice-canvas active')
        self.page.locator('[onclick="switchTab(\'tab-exercises\')"]').click()
        self.assertTrue(self.page.evaluate('currentVocabExercises.some(item => item.word === "研究者" && item.reading === "けんきゅうしゃ")'))

    def test_a22_lists_lessons_individually_with_group_headings(self):
        self.go('kanji_a2.html')
        expect(self.page.locator('#kanjiLessonIndex')).to_be_hidden()
        self.page.locator('#course-A2_2').click()
        expect(self.page.locator('#kanjiLessonIndex')).to_be_visible()
        buttons = self.page.locator('#kanjiLessonButtons button')
        self.assertEqual(buttons.count(), 18)
        for number in range(1, 19):
            lesson = f'A2-2 L{number}'
            button = self.page.locator(f'#lesson-index-A2-2-L{number}')
            button.click()
            expected = self.page.evaluate('(lesson) => A2_2_KANJI_DATA.filter(item => item.lesson === lesson)', lesson)
            self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), [lesson])
            expect(button).to_have_attribute('aria-pressed', 'true')
            self.assertEqual(self.page.locator('#kanjiLessonButtons .active').count(), 1)
            expect(self.page.locator('#cardsContainer .kanji-lesson-heading')).to_have_text(f'A2.2 Bài {number}')
            self.assertEqual(self.page.locator('#cardsContainer .kanji-badge').all_text_contents(), [item['char'] for item in expected])
            self.assertEqual(self.page.locator('#kanjiPaginationTop button, #kanjiPaginationBottom button').count(), 0)
            self.assertTrue(self.page.locator('.examples-section').evaluate_all('els => els.every(el => el.textContent.trim())'))
        self.reload()
        expect(self.page.locator('#lesson-index-A2-2-L18')).to_have_attribute('aria-pressed', 'true')
        expect(self.page.locator('#cardsContainer .kanji-lesson-heading')).to_have_text('A2.2 Bài 18')
        self.page.locator('#searchInput').fill('khong-co-chu-phu-hop')
        self.page.locator('#lesson-index-A2-2-L1').click()
        self.assertEqual(self.page.locator('#searchInput').input_value(), '')
        expect(self.page.locator('#cardsContainer .kanji-lesson-heading')).to_have_text('A2.2 Bài 1')
        self.page.locator('#btnViewGrid').click()
        self.page.locator('#preset-all').click()
        self.assertEqual(self.page.locator('#cardsContainer .kanji-lesson-heading').all_text_contents(), ['A2.2 Bài 1', 'A2.2 Bài 2'])
        for width in [390, 1440]:
            self.page.set_viewport_size({'width': width, 'height': 1000})
            self.assertEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
        self.page.locator('[onclick="switchTab(\'tab-vocab-11-18\')"]').click()
        expect(self.page.locator('#kanjiLessonIndex')).to_be_hidden()
        self.page.locator('[onclick="filter121Vocab(\'A2_2\', this)"]').click()
        self.assertEqual(self.page.locator('#table121Body .lookup-lesson-heading').all_text_contents(), [f'A2.2 Bài {number}' for number in range(1, 19)])
        self.assertEqual(self.page.locator('#table121Body .kanji-lookup-row').count(), 303)

    def test_course_counts_pagination_filters_and_readings(self):
        self.go('kanji_a2.html')
        self.assertEqual(self.page.evaluate('currentKanjiCourse'), 'A2_1')
        for course, label in [('A2_1', 'A2.1'), ('A2_2', 'A2.2')]:
            with self.subTest(course=course):
                self.page.locator(f'#course-{course}').click()
                items = self.page.evaluate('activeKanjiData')
                self.assertGreater(len(items), 0)
                expect(self.page.locator(f'#course-{course}')).to_have_attribute('aria-pressed', 'true')
                expect(self.page.locator(f'#courseCount-{course}')).to_have_text(f'({len(items)} chữ)')
                expect(self.page.locator('#tabCountCards')).to_have_text(str(len(items)))
                self.assertIn(label, self.page.locator('#selectionSummary').inner_text())
                self.assertTrue(all(len(item['char']) == 1 for item in items))
                self.assertTrue(all(isinstance(item['kun'], str) and isinstance(item['on'], str)
                                    and (item['kun'].strip() or item['on'].strip()) for item in items))

                seen = []
                for start in range(0, len(items), 24):
                    tiles = self.page.locator('#cardsContainer .kanji-compact-tile')
                    expected = items[start:start + 24]
                    self.assertEqual(tiles.locator('.k-tile-char').all_text_contents(), [item['char'] for item in expected])
                    self.assertEqual(tiles.locator('.info-value-kun').all_text_contents(), [item['kun'] or '\u2014' for item in expected])
                    self.assertEqual(tiles.locator('.info-value-on').all_text_contents(), [item['on'] or '\u2014' for item in expected])
                    seen.extend(tiles.locator('.k-tile-char').all_text_contents())
                    if start + 24 < len(items):
                        self.page.locator('#kanjiPaginationTop').get_by_role('button', name='Tiếp →').click()
                self.assertEqual(len(seen), len(items))
                self.reload()
                self.assertEqual(self.page.evaluate('currentKanjiCourse'), course)
                self.assertEqual(self.page.locator('#cardsContainer .k-tile-char').all_text_contents(),
                                 [item['char'] for item in items[start:start + 24]])

                self.page.locator('#btnToggleDrawer').click()
                lesson_ids = self.page.evaluate('KANJI_LESSON_ORDER')
                for lesson_id in lesson_ids:
                    self.page.locator('#rangeStartBar').select_option(lesson_id)
                    self.page.locator('#rangeEndBar').select_option(lesson_id)
                    self.page.locator('.btn-range-apply').click()
                    expected = [item for item in items if item['lesson'] == lesson_id]
                    expect(self.page.locator('#tabCountCards')).to_have_text(str(len(expected)))
                    self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), [lesson_id])
                self.page.locator('#preset-l1-5').click()
                self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), lesson_ids[:5])
                self.page.locator('#preset-none').click()
                chips = self.page.locator('#chipsContainerKanji .lesson-chip')
                chips.nth(2).click()
                chips.nth(4).click(modifiers=['Shift'])
                self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), lesson_ids[2:5])
                self.page.locator('#preset-all').click()
                self.page.locator('#searchInput').fill(items[0]['on'])
                self.page.clock.run_for(150)
                self.assertGreater(self.page.evaluate('filteredKanji.length'), 0)
                self.assertTrue(self.page.evaluate('filteredKanji.every(item => activeKanjiData.includes(item))'))
                self.page.locator('#searchClearBtn').click()
                self.page.locator('#btnToggleDrawer').click()

    def test_legacy_checkpoint_and_course_state_stay_separate(self):
        self.go('kanji_a2.html')
        self.page.evaluate("""() => {
            localStorage.setItem(KANJI_CP_KEY, JSON.stringify({
                selectedLessons: ['L5'], searchQuery: '', kanjiCurrentPage: 1,
                kanjiViewMode: 'grid', typingAnswers: {'legacy': 'answer'}, showHints: true
            }));
        }""")
        self.reload()
        self.assertEqual(self.page.evaluate('currentKanjiCourse'), 'A2_1')
        self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), ['L5'])
        self.assertEqual(self.page.evaluate('typingAnswers'), {'legacy': 'answer'})
        self.page.locator('#btnViewCards').click()
        self.page.locator('#searchInput').fill(self.page.evaluate('filteredKanji[0].char'))
        self.page.clock.run_for(150)
        a21_query = self.page.locator('#searchInput').input_value()

        self.page.locator('#course-A2_2').click()
        self.page.locator('#btnViewGrid').click()
        self.assertEqual(self.page.locator('#searchInput').input_value(), '')
        self.assertEqual(self.page.evaluate('typingAnswers'), {})
        self.assertTrue(self.page.evaluate("Array.from(selectedLessons).every(lid => lid.startsWith('A2-2 '))"))
        self.page.evaluate("selectPreset('L5'); setKanjiViewMode('grid'); switchTab('tab-exercises')")
        first_word = self.page.evaluate('currentVocabExercises[0].word')
        self.page.locator('#ex-in-0').fill('course-two-answer')
        self.page.locator('#searchInput').fill(self.page.evaluate('filteredKanji[0].char'))
        self.page.clock.run_for(150)
        a22_query = self.page.locator('#searchInput').input_value()
        self.reload()
        self.assertEqual(self.page.evaluate('currentKanjiCourse'), 'A2_2')
        self.assertEqual(self.page.evaluate('kanjiViewMode'), 'grid')
        self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), ['A2-2 L5'])
        self.assertEqual(self.page.locator('#searchInput').input_value(), a22_query)
        self.assertEqual(self.page.evaluate('typingAnswers')[first_word], 'course-two-answer')
        self.page.locator('#course-A2_1').click()
        self.assertEqual(self.page.evaluate('kanjiViewMode'), 'cards')
        self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), ['L5'])
        self.assertEqual(self.page.locator('#searchInput').input_value(), a21_query)
        self.assertEqual(self.page.evaluate('typingAnswers'), {'legacy': 'answer'})
        self.assertTrue(self.page.evaluate('showHints'))
        self.page.locator('#course-A2_2').click()
        self.assertEqual(self.page.locator('#searchInput').input_value(), a22_query)
        self.assertEqual(self.page.evaluate('typingAnswers')[first_word], 'course-two-answer')

    def test_quiz_uses_characters_and_respects_small_or_empty_filters(self):
        self.go('kanji_a2.html')
        for course in ['A2_1', 'A2_2']:
            self.page.locator(f'#course-{course}').click()
            self.page.evaluate("selectPreset('ALL'); switchTab('tab-exercises')")
            target = self.page.evaluate('activeKanjiData[0]')
            self.page.locator('#searchInput').fill(target['char'])
            self.page.clock.run_for(150)
            result = self.page.evaluate("""() => {
                const random = Math.random;
                try {
                    Math.random = () => 0.75;
                    generateQuiz();
                    return {prompt:document.getElementById('quizPrompt').innerText,
                        options:[...document.querySelectorAll('.quiz-opt')].map(el=>el.innerText)};
                } finally {Math.random = random;}
            }""")
            self.assertEqual(result['prompt'], target['char'])
            self.assertEqual(result['options'], [f"Kun: {target['kun']} · On: {target['on']}\n{target['meaning']}"])
            self.page.locator('.quiz-opt').click()
            expect(self.page.locator('.quiz-opt')).to_have_class('quiz-opt correct')
            self.page.evaluate("""() => {
                const random = Math.random;
                try {Math.random = () => 0.25; generateQuiz();}
                finally {Math.random = random;}
            }""")
            self.assertEqual(self.page.locator('.quiz-opt').inner_text(), f"{target['char']} [Hán Việt: {target['hv']}]")
            self.assertIn(f"On: {target['on']}", self.page.locator('#quizPrompt').inner_text())
            self.page.locator('#preset-none').click()
            self.assertEqual(self.page.locator('.quiz-opt').count(), 0)
            expect(self.page.locator('#nextQuizBtn')).to_be_hidden()
            self.assertIn('Chưa có chữ Hán', self.page.locator('#quizPrompt').inner_text())

    def test_a22_detail_readings_and_responsive_grid(self):
        self.go('kanji_a2.html')
        self.page.locator('#course-A2_2').click()
        first = self.page.evaluate('activeKanjiData[0]')
        for width in [360, 390, 768, 1440]:
            with self.subTest(width=width):
                self.page.set_viewport_size({'width': width, 'height': 900})
                self.assertEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
                self.assertTrue(self.page.locator('.k-tile-readings').evaluate_all("""els => els.every(el =>
                    el.scrollWidth <= el.clientWidth && [...el.querySelectorAll('span')].every(span =>
                        parseFloat(getComputedStyle(span).fontSize) >= 17 &&
                        span.getBoundingClientRect().right <= el.getBoundingClientRect().right))"""))
        self.page.locator('.k-tile-btn-detail').first.click()
        card = self.page.locator('.kanji-card').first
        expect(card.locator('.kanji-badge')).to_have_text(first['char'])
        expect(card.locator('.info-value-kun')).to_have_text(first['kun'])
        expect(card.locator('.info-value-on')).to_have_text(first['on'])
        self.assertIn('A2.2', card.locator('.lesson-tag').inner_text())
        card.locator('[id^="btn-draw-"]').click()
        expect(card.locator('.practice-canvas')).to_have_class('practice-canvas active')

    def test_lesson_five_teaches_separate_characters_with_word_examples(self):
        self.go('lessons/Marugoto_A2_2_Lesson_5.html')
        cards = self.page.locator('#sec-kanji .kanji-detail-card')
        self.assertEqual(cards.count(), 22)
        self.assertEqual(cards.locator('.kanji-big-char').all_text_contents(), list('木森島自然船暑帰予約運転中旅行全国定束動手車'))
        for char in ['自', '然']:
            card = self.page.locator(f'#sec-kanji [data-kanji="{char}"]')
            self.assertIn('自然 (しぜん)', card.inner_text())
            self.assertIn('On (âm Hán):', card.inner_text())
            self.assertIn('Kun (âm Nhật):', card.inner_text())
        for width in [360, 390, 768, 1440]:
            with self.subTest(width=width):
                self.page.set_viewport_size({'width': width, 'height': 900})
                self.assertEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
                self.assertTrue(cards.evaluate_all('els => els.every(el => el.scrollWidth <= el.clientWidth)'))

    def test_lesson_six_lookup_characters_examples_search_and_writing(self):
        self.go('kanji_a2.html#tab-vocab-11-18')
        self.page.locator('[onclick="filter121Vocab(\'A2-2 L6\', this)"]').click()
        rows = self.page.locator('#table121Body .kanji-lookup-row')
        self.assertEqual(rows.locator('.lookup-char').all_text_contents(), list('観光地女性男動物空気料金無明便利中一年運会活入場日説不用'))
        self.assertEqual(rows.count(), 28)
        for char in ['観', '光', '地']:
            row = self.page.locator(f'#table121Body [data-kanji="{char}"]')
            self.assertIn('観光地（かんこうち）', row.inner_text())
            self.assertIn('On:', row.inner_text())
            self.assertIn('Kun:', row.inner_text())
        for width in [360, 390, 768, 1440]:
            self.page.set_viewport_size({'width': width, 'height': 900})
            self.assertEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
        self.page.locator('#search121Input').fill('かんこうち')
        self.assertEqual(rows.locator('.lookup-char').all_text_contents(), list('観光地'))
        self.page.locator('#table121Body [data-kanji="光"] .btn-lookup-writing').click()
        expect(self.page.locator('#tab-cards')).to_have_class('tab-panel active')
        expect(self.page.locator('.kanji-card')).to_have_count(28)
        detail = self.page.locator('.kanji-card[data-kanji="光"]')
        index = detail.get_attribute('data-index')
        expect(detail.locator('.active-strokes path')).to_have_count(6)
        expect(detail.locator('.stroke-step-box')).to_have_count(6)
        detail.locator('.stroke-step-box').first.click()
        self.assertEqual(self.page.evaluate(f'kanjiPlayers[{index}].currentStroke'), 1)
        detail.locator('[id^="btn-next-"]').click()
        self.assertEqual(self.page.evaluate(f'kanjiPlayers[{index}].currentStroke'), 2)
        detail.locator('[id^="btn-prev-"]').click()
        self.assertEqual(self.page.evaluate(f'kanjiPlayers[{index}].currentStroke'), 1)
        detail.locator('[id^="btn-play-"]').click()
        self.page.clock.run_for(6000)
        self.assertEqual(self.page.evaluate(f'kanjiPlayers[{index}].currentStroke'), 6)
        detail.locator('[id^="btn-draw-"]').click()
        canvas = detail.locator('.practice-canvas')
        expect(canvas).to_have_class('practice-canvas active')
        canvas.scroll_into_view_if_needed()
        bounds = canvas.bounding_box()
        self.page.mouse.move(bounds['x'] + 20, bounds['y'] + 20)
        self.page.mouse.down()
        self.page.mouse.move(bounds['x'] + 50, bounds['y'] + 50)
        self.page.mouse.up()
        self.assertTrue(canvas.evaluate("el => el.getContext('2d').getImageData(0,0,el.width,el.height).data.some(value => value)"))
        detail.locator('[id^="btn-clear-"]').click()
        self.assertFalse(canvas.evaluate("el => el.getContext('2d').getImageData(0,0,el.width,el.height).data.some(value => value)"))
        self.page.locator('[onclick="switchTab(\'tab-vocab-11-18\')"]').click()
        self.assertEqual(self.page.locator('#search121Input').input_value(), 'かんこうち')
        self.assertEqual(rows.count(), 3)

    def test_a22_all_strokes_are_local_and_match_dictionary_counts(self):
        self.go('kanji_a2.html')
        results = self.page.evaluate('''async () => {
            const reference = await (await fetch('data/reference/kanji_characters_a2_2.json')).json();
            return Promise.all(Object.entries(reference.characters).map(async ([char, item]) => {
                const svg = new DOMParser().parseFromString(await fetchKanjiSvg(char), 'image/svg+xml');
                return {char, expected:item.stroke_count, actual:svg.querySelectorAll('path').length,
                    numbers:svg.querySelectorAll('text').length};
            }));
        }''')
        self.assertEqual(len(results), 221)
        self.assertTrue(all(item['actual'] == item['expected'] == item['numbers'] for item in results), results)

    def test_a22_lesson_diagrams_and_link_open_exact_character(self):
        self.go('lessons/Marugoto_A2_2_Lesson_6.html')
        card = self.page.locator('#sec-kanji [data-kanji="観"]')
        expect(card.locator('.kanji-stroke-diagrams li')).to_have_count(18)
        self.assertTrue(card.locator('.kanji-stroke-diagrams use').evaluate_all('els => els.every(el => document.getElementById(el.getAttribute("href").slice(1)))'))
        for width in [360, 390, 768, 1440]:
            self.page.set_viewport_size({'width': width, 'height': 900})
            self.assertEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
            self.assertTrue(self.page.locator('#sec-kanji .kanji-detail-card').evaluate_all('els => els.every(el => el.scrollWidth <= el.clientWidth)'))
        card.locator('.kanji-writing-link').click()
        expect(self.page.locator('.kanji-card')).to_have_count(28)
        expect(self.page.locator('.kanji-card[data-kanji="観"] .kanji-badge')).to_have_text('観')
        expect(self.page.locator('#stroke-steps-0 .stroke-step-box')).to_have_count(18)
        self.assertEqual(self.page.evaluate('currentKanjiCourse'), 'A2_2')
        self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), ['A2-2 L6'])
        self.reload()
        expect(self.page.locator('.kanji-card')).to_have_count(28)
        expect(self.page.locator('.kanji-card[data-kanji="観"] .kanji-badge')).to_have_text('観')


if __name__ == '__main__':
    unittest.main()
