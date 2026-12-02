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
        self.page.evaluate("document.getElementById('searchInput').value = '光'")
        self.page.locator('#kanjiLessonSelect').select_option('L6')
        expect(self.page.locator('.kanji-card')).to_have_count(28)
        self.assertEqual(self.page.locator('#searchInput').input_value(), '')
        self.assertEqual(self.page.locator('#kanjiPaginationTop button, #kanjiPaginationBottom button').count(), 0)
        expect(self.page.locator('#kanjiLessonSelect')).to_have_value('L6')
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

    def test_a22_lists_lessons_with_one_dropdown_and_full_detail_cards(self):
        self.go('kanji_a2.html')
        expect(self.page.locator('#kanjiLessonIndex')).to_be_hidden()
        self.page.locator('#course-A2_2').click()
        expect(self.page.locator('#kanjiLessonIndex')).to_be_visible()
        lesson_select = self.page.locator('#kanjiLessonSelect')
        self.assertEqual(lesson_select.locator('option').count(), 18)
        self.assertEqual(lesson_select.locator('option').all_text_contents(), [
            f'Bài {number} · {count} chữ' for number, count in enumerate(
                [15, 12, 19, 9, 22, 28, 25, 20, 19, 22, 15, 14, 17, 14, 12, 11, 15, 14], 1)
        ])
        self.assertEqual(lesson_select.input_value(), 'L1')
        for selector in ['.toolbar-primary-row', '.lesson-filter-drawer', '.kanji-view-toolbar', '#kanjiPaginationTop', '#kanjiPaginationBottom']:
            self.assertEqual(self.page.locator(selector).evaluate('(el) => getComputedStyle(el).display'), 'none')
        for number in range(1, 19):
            lesson = f'A2-2 L{number}'
            lesson_select.select_option(f'L{number}')
            expected = self.page.evaluate('(lesson) => A2_2_KANJI_DATA.filter(item => item.lesson === lesson)', lesson)
            self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), [lesson])
            self.assertEqual(lesson_select.input_value(), f'L{number}')
            expect(self.page.locator('#cardsContainer .kanji-lesson-heading')).to_have_text(f'A2.2 Bài {number}')
            expect(self.page.locator('.kanji-card')).to_have_count(len(expected))
            self.assertEqual(self.page.locator('#cardsContainer .kanji-badge').all_text_contents(), [item['char'] for item in expected])
            self.assertEqual(self.page.locator('#kanjiPaginationTop button, #kanjiPaginationBottom button').count(), 0)
            self.assertTrue(self.page.locator('.examples-section').evaluate_all('els => els.every(el => el.textContent.trim())'))
        self.reload()
        expect(lesson_select).to_have_value('L18')
        expect(self.page.locator('#cardsContainer .kanji-lesson-heading')).to_have_text('A2.2 Bài 18')
        self.page.evaluate("document.getElementById('searchInput').value = 'khong-co-chu-phu-hop'")
        lesson_select.select_option('L1')
        self.assertEqual(self.page.locator('#searchInput').input_value(), '')
        expect(self.page.locator('#cardsContainer .kanji-lesson-heading')).to_have_text('A2.2 Bài 1')
        self.page.evaluate("setKanjiViewMode('grid')")
        self.assertEqual(self.page.evaluate('kanjiViewMode'), 'cards')
        self.page.evaluate("selectPreset('ALL')")
        self.assertEqual(self.page.locator('#cardsContainer .kanji-lesson-heading').all_text_contents(), ['A2.2 Bài 1'])
        for width in [390, 1440]:
            self.page.set_viewport_size({'width': width, 'height': 1000})
            self.assertEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
        self.page.locator('[onclick="switchTab(\'tab-vocab-11-18\')"]').click()
        expect(self.page.locator('#kanjiLessonIndex')).to_be_visible()
        self.page.locator('[onclick="filter121Vocab(\'A2_2\', this)"]').click()
        self.assertEqual(self.page.locator('#table121Body .lookup-lesson-heading').all_text_contents(), [f'A2.2 Bài {number}' for number in range(1, 19)])
        self.assertEqual(self.page.locator('#table121Body .kanji-lookup-row').count(), 303)
        self.page.locator('#course-A2_1').click()
        self.assertEqual(self.page.locator('.toolbar-primary-row').evaluate('(el) => getComputedStyle(el).display'), 'flex')
        self.assertEqual(self.page.locator('#kanjiLessonIndex').evaluate('(el) => getComputedStyle(el).display'), 'none')

    def test_course_counts_pagination_filters_and_readings(self):
        self.go('kanji_a2.html')
        self.assertEqual(self.page.evaluate('currentKanjiCourse'), 'A2_1')
        self.page.locator('#course-A2_1').click()
        items = self.page.evaluate('activeKanjiData')
        self.assertEqual(len(items), 144)
        expect(self.page.locator('#courseCount-A2_1')).to_have_text(f'({len(items)} chữ)')
        expect(self.page.locator('#tabCountCards')).to_have_text(str(len(items)))
        self.assertTrue(all(len(item['char']) == 1 and (item['kun'].strip() or item['on'].strip()) for item in items))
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
        self.assertEqual(self.page.evaluate('currentKanjiCourse'), 'A2_1')
        self.assertEqual(self.page.locator('#cardsContainer .k-tile-char').all_text_contents(),
                         [item['char'] for item in items[start:start + 24]])

        self.page.locator('#course-A2_2').click()
        items = self.page.evaluate('activeKanjiData')
        expect(self.page.locator('#course-A2_2')).to_have_attribute('aria-pressed', 'true')
        expect(self.page.locator('#courseCount-A2_2')).to_have_text(f'({len(items)} chữ)')
        self.assertEqual(len(items), 303)
        self.assertTrue(all(len(item['char']) == 1 and (item['kun'].strip() or item['on'].strip()) for item in items))
        self.assertEqual(self.page.evaluate('kanjiViewMode'), 'cards')
        for number in range(1, 19):
            self.page.locator('#kanjiLessonSelect').select_option(f'L{number}')
            expected = [item for item in items if item['lesson'] == f'A2-2 L{number}']
            expect(self.page.locator('#tabCountCards')).to_have_text(str(len(expected)))
            expect(self.page.locator('.kanji-card')).to_have_count(len(expected))
            self.assertEqual(self.page.locator('.kanji-card .kanji-badge').all_text_contents(), [item['char'] for item in expected])
        self.reload()
        self.assertEqual(self.page.evaluate('currentKanjiCourse'), 'A2_2')
        expect(self.page.locator('#kanjiLessonSelect')).to_have_value('L18')
        self.assertEqual(self.page.locator('.kanji-card').count(), 14)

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
        self.page.evaluate("setKanjiViewMode('grid')")
        self.assertEqual(self.page.locator('#searchInput').input_value(), '')
        self.assertEqual(self.page.evaluate('typingAnswers'), {})
        self.assertTrue(self.page.evaluate("Array.from(selectedLessons).every(lid => lid.startsWith('A2-2 '))"))
        self.page.evaluate("selectPreset('L5'); setKanjiViewMode('grid'); switchTab('tab-exercises')")
        first_word = self.page.evaluate('currentVocabExercises[0].word')
        self.page.locator('#ex-in-0').fill('course-two-answer')
        self.page.evaluate("document.getElementById('searchInput').value = 'legacy-query'; onSearchChange()")
        self.page.clock.run_for(150)
        self.reload()
        self.assertEqual(self.page.evaluate('currentKanjiCourse'), 'A2_2')
        self.assertEqual(self.page.evaluate('kanjiViewMode'), 'cards')
        self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), ['A2-2 L5'])
        self.assertEqual(self.page.locator('#searchInput').input_value(), '')
        self.assertEqual(self.page.evaluate('typingAnswers')[first_word], 'course-two-answer')
        self.page.locator('#course-A2_1').click()
        self.assertEqual(self.page.evaluate('kanjiViewMode'), 'cards')
        self.assertEqual(self.page.evaluate('Array.from(selectedLessons)'), ['L5'])
        self.assertEqual(self.page.locator('#searchInput').input_value(), a21_query)
        self.assertEqual(self.page.evaluate('typingAnswers'), {'legacy': 'answer'})
        self.assertTrue(self.page.evaluate('showHints'))
        self.page.locator('#course-A2_2').click()
        self.assertEqual(self.page.locator('#searchInput').input_value(), '')
        self.assertEqual(self.page.evaluate('typingAnswers')[first_word], 'course-two-answer')

    def test_quiz_uses_characters_and_respects_small_or_empty_filters(self):
        self.go('kanji_a2.html')
        for course in ['A2_1', 'A2_2']:
            self.page.locator(f'#course-{course}').click()
            if course == 'A2_1':
                target = self.page.evaluate('activeKanjiData[0]')
                self.page.locator('#searchInput').fill(target['char'])
                self.page.clock.run_for(150)
            else:
                self.page.locator('#kanjiLessonSelect').select_option('L1')
            self.page.evaluate("switchTab('tab-exercises')")
            result = self.page.evaluate("""() => {
                const random = Math.random;
                try {
                    Math.random = () => 0.75;
                    generateQuiz();
                    return {prompt:document.getElementById('quizPrompt').innerText,
                        options:[...document.querySelectorAll('.quiz-opt')].map(el=>el.innerText),
                        target:filteredKanji[Math.floor(0.75 * filteredKanji.length)]};
                } finally {Math.random = random;}
            }""")
            target = result['target']
            self.assertEqual(result['prompt'], target['char'])
            correct_reading = f"Kun: {target['kun'] or '—'} · On: {target['on'] or '—'}\n{target['meaning']}"
            self.assertIn(correct_reading, result['options'])
            correct_option = self.page.locator('.quiz-opt').nth(result['options'].index(correct_reading))
            correct_option.click()
            expect(correct_option).to_have_class('quiz-opt correct')
            result = self.page.evaluate("""() => {
                const random = Math.random;
                try {
                    Math.random = () => 0.25;
                    generateQuiz();
                    return {prompt:document.getElementById('quizPrompt').innerText,
                        options:[...document.querySelectorAll('.quiz-opt')].map(el=>el.innerText),
                        target:filteredKanji[Math.floor(0.25 * filteredKanji.length)]};
                }
                finally {Math.random = random;}
            }""")
            target = result['target']
            self.assertIn(f"On: {target['on'] or '—'}", result['prompt'])
            self.assertIn(f"{target['char']} [Hán Việt: {target['hv']}]", result['options'])
            self.page.locator('.quiz-opt').filter(has_text=f"{target['char']} [Hán Việt: {target['hv']}]").click()
            if course == 'A2_1':
                self.page.locator('#preset-none').click()
            else:
                self.page.evaluate("selectPreset('NONE')")
            if course == 'A2_1':
                self.assertEqual(self.page.locator('.quiz-opt').count(), 0)
                expect(self.page.locator('#nextQuizBtn')).to_be_hidden()
                self.assertIn('Chưa có chữ Hán', self.page.locator('#quizPrompt').inner_text())
            else:
                expect(self.page.locator('.quiz-opt')).to_have_count(4)
                expect(self.page.locator('#kanjiLessonSelect')).to_have_value('L1')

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
        self.assertEqual(self.page.locator('.kanji-card').count(), 15)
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
