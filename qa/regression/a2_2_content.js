/* Content and deployment dependencies for all 18 Marugoto A2-2 lessons. */
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert');
const root = path.resolve(__dirname, '../..');
const read = file => fs.readFileSync(path.join(root, file), 'utf8');
const source = JSON.parse(read('data/generated/kanji_vocab_a2_2.json'));
const officialKanji = JSON.parse(read('data/reference/kanji_vocab_a2_2_official.json'));
const worksheetKanji = JSON.parse(read('data/reference/kanji_vocab_a2_2_supplement.json'));
const studyKanji = Object.fromEntries(Array.from({length:18}, (_, i) => {
    const key = `lesson_${i + 1}`;
    return [key, [...new Map([...officialKanji[key], ...(worksheetKanji[key] || [])].map(item => [item.word, item])).values()]];
}));
assert.deepStrictEqual([5,6,7,8,9,10].map(n => worksheetKanji[`lesson_${n}`].length), [15,19,28,14,17,18],
    'All 111 learner-supplied words must remain in their respective lessons');
const characterReference = JSON.parse(read('data/reference/kanji_characters_a2_2.json')).characters;
const characterSource = JSON.parse(read('data/generated/kanji_characters_a2_2.json'));
const strokeReference = JSON.parse(read('data/reference/kanji_strokes_a2_2.json')).characters;
const context = { window: {} };
vm.runInNewContext(read('assets/data/kanji_a2_data.js'), context);
vm.runInNewContext(read('assets/data/kanji_a2_2_data.js'), context);
vm.runInNewContext(read('assets/data/kanjivg_a2_2_data.js'), context);
assert.deepStrictEqual(JSON.parse(JSON.stringify(context.window.A2_2_KANJI_STROKES)), strokeReference,
    'Offline stroke player data must match the checked-in KanjiVG snapshot');
assert.deepStrictEqual(Object.keys(strokeReference).sort(), Object.keys(characterReference).sort(),
    'KanjiVG snapshot must cover every A2.2 dictionary character');
for (const [char, item] of Object.entries(strokeReference)) {
    assert.strictEqual(item.paths.length, characterReference[char].stroke_count, `${char}: KanjiVG stroke count mismatch`);
    assert(item.paths.every(d => /^M/i.test(d) && !/[<>]/.test(d)), `${char}: invalid SVG path data`);
    assert.strictEqual(item.numbers.length, item.paths.length, `${char}: missing stroke numbers`);
}
assert.deepStrictEqual(JSON.parse(JSON.stringify(context.window.A2_2_KANJI_DATA)), characterSource,
    'Runtime A2.2 character cards must exactly match the generated array');
assert.strictEqual(Object.keys(characterReference).length, 221, 'Dictionary snapshot must cover every original and supplemental character');

const characters = word => word.match(/[\u3400-\u4dbf\u4e00-\u9fff]/gu) || [];
const orderedCharacters = words => [...new Set(words.flatMap(item => characters(item.word)))];
const escapeHtml = value => value.replace(/[&<>"']/g,
    char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;' })[char]);

function assertCharacterCards(cards, words, scope) {
    assert.deepStrictEqual(cards.map(item => item.char), orderedCharacters(words),
        `${scope} must cover every word's characters in first-occurrence order`);
    assert.strictEqual(new Set(cards.map(item => item.char)).size, cards.length,
        `${scope} must merge repeated characters within the scope`);
    cards.forEach(item => {
        assert(/^[\u3400-\u4dbf\u4e00-\u9fff]$/u.test(item.char), `${scope} card must contain one Kanji: ${item.char}`);
        const reference = characterReference[item.char];
        assert(reference, `${scope} is missing dictionary metadata for ${item.char}`);
        assert.strictEqual(item.on, reference.on_readings.join('、') || '—', `${scope}:${item.char} On drift`);
        assert.strictEqual(item.kun, reference.kun_readings.join('、') || '—',
            `${scope}:${item.char} Kun must be dictionary readings, not a whole example word's reading`);
        assert.strictEqual(item.strokes, reference.stroke_count, `${scope}:${item.char} stroke-count drift`);
        assert(Number.isInteger(item.strokes) && item.strokes > 0 && item.hv && item.meaning,
            `${scope}:${item.char} character metadata is incomplete`);
        const examples = words.filter(word => characters(word.word).includes(item.char))
            .map(word => ({ word: word.word, reading: word.kana, vi: word.mean, ...(word.note ? {note:word.note} : {}) }));
        const uniqueExamples = [...new Map(examples.map(example => [JSON.stringify(example), example])).values()];
        assert(uniqueExamples.every(example => example.word && example.reading && example.vi),
            `${scope}:${item.char} source examples need their word, reading and Vietnamese meaning`);
        assert.deepStrictEqual(item.examples, uniqueExamples,
            `${scope}:${item.char} must preserve every original word, reading and Vietnamese meaning as examples`);
    });
}

const characterCounts = [15, 12, 19, 9, 22, 28, 25, 20, 19, 22, 15, 14, 17, 14, 12, 11, 15, 14];
assert.deepStrictEqual(characterSource.map(item => [item.lesson, item.char]),
    characterCounts.flatMap((_, index) => orderedCharacters(studyKanji[`lesson_${index + 1}`])
        .map(char => [`A2-2 L${index + 1}`, char])),
    'Generated character cards must retain all 18 lessons and their character order');

let totalVocab = 0;
let totalQuiz = 0;
let totalKanji = 0;

const curriculumChecks = {
    3: ['ので', 'のは', 'なら', 'ずつ'],
    4: ['てはいけません', 'てから', 'ないで', 'Vる／Vない ＋ と'],
    6: ['見られます', 'し、'],
    9: ['会えて、よかったです', 'しか', 'だけ'],
    10: ['楽しめるように', '願い事を書いたり', 'ように願います'],
    11: ['動かなくなりました', '動かなくなってしまいました', '買い物できます', '届くまで'],
    12: ['重すぎます', '使いやすいです', 'どちらが安いですか'],
    13: ['いつ来ても', '二人で', '天皇によって'],
    14: ['だそうです', 'ために', 'おいてあります'],
    15: ['ついたまま', '使うようにしています', 'へらすのにいい'],
    16: ['着られなくなりました', '着られなくなったら', 'バッグにしました'],
    17: ['するそうです', 'なってから', 'なくなるまで', 'かもしれません'],
    18: ['しかられました', '起きるようになりました', '見なくなりました', '食べられるようになりました'],
};

for (let lesson = 1; lesson <= 18; lesson++) {
    const lessonStr = String(lesson).padStart(2, '0');
    const code = read(`assets/js/lessons/lesson_a2_2_${lessonStr}.js`);
    const array = name => JSON.parse(code.match(new RegExp(`const ${name} = (\\[[\\s\\S]*?\\]);`))[1]);
    const vocab = array('VOCAB_DATA');
    const quiz = array('QUIZ_DATA');

    assert(vocab.length >= 16 && vocab.length <= 50, `Lesson ${lesson} vocab count ${vocab.length} out of range`);
    assert.strictEqual(quiz.length, lesson <= 4 ? 20 : 15, `Lesson ${lesson} quiz count mismatch`);
    if (lesson <= 4) {
        assert.deepStrictEqual(quiz.slice(0, 15).map(q => q.id), Array.from({ length: 15 }, (_, i) => i + 1),
            `Lesson ${lesson} must retain its original quiz order`);
        assert.deepStrictEqual(quiz.slice(15).map(q => [q.id, q.reviewVersion]),
            Array.from({ length: 5 }, (_, i) => [i + 16, 'a22-practice20-v1']),
            `Lesson ${lesson} must append the five versioned practice questions`);
    }
    assert(vocab.every(item => item.jp && item.kana && item.romaji && item.vi), `Missing fields in Lesson ${lesson} vocab`);
    assert(vocab.every(item => !/[A-Za-z]/.test(item.kana)), `Kana must not include template placeholders in Lesson ${lesson}`);
    if (lesson === 4) {
        const grill = array('VERB_DATA').find(item => item.masu === 'やきます');
        assert.strictEqual(grill?.form1, 'やかないで (đừng nướng)', 'Lesson 4 negative verb gloss must match やかないで');
    }

    const counts = [0, 0, 0, 0];
    quiz.forEach((q, qIdx) => {
        assert.strictEqual(new Set(q.options).size, 4, `Lesson ${lesson} question ${qIdx + 1} options must be unique`);
        assert(q.explain && Number.isInteger(q.correct) && q.correct >= 0 && q.correct < 4, `Invalid quiz question in Lesson ${lesson}`);
        counts[q.correct]++;
        assert(!q.q.includes('自分ので'));
    });
    assert(Math.max(...counts) - Math.min(...counts) <= 1, `Unbalanced answer positions in Lesson ${lesson}: ${JSON.stringify(counts)}`);

    if (lesson === 1) {
        const q = quiz[0];
        assert.strictEqual(q.q.replace('[____]', q.options[q.correct]), '「ハノイ」というのは、「川の内側」と いう意味です。');
    }

    const html = read(`lessons/Marugoto_A2_2_Lesson_${lesson}.html`);
    assert(html.includes('lesson-a2-2.css'), `Missing CSS link in Lesson ${lesson} HTML`);
    assert(html.includes('class="flashcard-grid"'), `Missing flashcard grid in Lesson ${lesson} HTML`);
    if (lesson <= 4) {
        const sentences = array('SENTENCE_PRACTICE_DATA');
        const kanjiPractice = array('KANJI_PRACTICE_DATA');
        assert.strictEqual(sentences.length, 40, `Lesson ${lesson} must have exactly 40 typing prompts`);
        assert.deepStrictEqual(sentences.map(item => item.id), Array.from({ length: 40 }, (_, i) => i + 1));
        assert(sentences.every(item => item.vi && item.jp && item.requireKanji === true));
        assert(kanjiPractice.every(item => item.id && item.word && item.mean));
        const officialPractice = kanjiPractice.filter(item => item.id.startsWith('official-'));
        assert.deepStrictEqual(officialPractice.map(item => [item.word, item.mean]),
            officialKanji[`lesson_${lesson}`].map(item => [item.word, item.mean]),
            `Lesson ${lesson} Kanji drill must contain its official vocabulary without modification`);
        if (lesson === 1 || lesson === 2) {
            const expectedSupplement = lesson === 1
                ? ['紹介', '一番目', '住所', '近所', '近い', '一番', '最近', '部屋']
                : ['姉妹', '水族館', '成長', '兄弟', '歌手'];
            assert.deepStrictEqual(kanjiPractice.filter(item => item.id.startsWith('supplement-'))
                .map(item => item.word).sort(), expectedSupplement.sort());
        }
        assert(html.includes('typing-sentence-practice.js?v=3'));
        assert(html.includes('Luyện Gõ 40 Câu'));
    }

    const officialRows = officialKanji[`lesson_${lesson}`];
    assert(officialRows, `Missing official Kanji list for Lesson ${lesson}`);
    const characterCards = characterSource.filter(item => item.lesson === `A2-2 L${lesson}`);
    assertCharacterCards(characterCards, studyKanji[`lesson_${lesson}`], `Lesson ${lesson}`);
    assert.strictEqual(characterCards.length, characterCounts[lesson - 1], `Lesson ${lesson} character count mismatch`);
    assert(characterCards.every(item => item.lessonName === `A2.2 Bài ${lesson}`));
    const kanjiSection = html.match(/<section class="content-section" id="sec-kanji">([\s\S]*?)<\/section>/)?.[1];
    assert(kanjiSection, `Lesson ${lesson} character section is missing`);
    const renderedCards = [...kanjiSection.matchAll(/<div class="kanji-detail-card" data-kanji="([^"]+)">([\s\S]*?)(?=<div class="kanji-detail-card"|$)/g)];
    assert.strictEqual((kanjiSection.match(/class="kanji-detail-card"/g) || []).length, characterCards.length);
    assert.deepStrictEqual(renderedCards.map(match => match[1]), characterCards.map(item => item.char),
        `Lesson ${lesson} HTML must render every character once, in order`);
    assert(kanjiSection.includes(`Bài ${lesson} (${characterCards.length} chữ)`));
    assert(new RegExp(`href="#sec-kanji"[^>]*>[^<]*\\b${characterCards.length} Chữ Kanji</a>`).test(html),
        `Lesson ${lesson} navigation must count character cards`);
    assert(new RegExp(`<div class="stat-number">${characterCards.length}</div>\\s*<div class="stat-label">Chữ Kanji riêng lẻ</div>`).test(html),
        `Lesson ${lesson} hero must count character cards`);
    renderedCards.forEach(([, char, cardHtml], index) => {
        const item = characterCards[index];
        assert(cardHtml.includes(`<div class="kanji-big-char" lang="ja">${char}</div>`));
        assert(cardHtml.includes(`<span class="kanji-strokes-badge">${item.strokes} nét</span>`));
        const readings = [...cardHtml.matchAll(/<strong>(?:On \(âm Hán\)|Kun \(âm Nhật\)):<\/strong>\s*<span lang="ja">([^<]*)<\/span>/g)]
            .map(match => match[1]);
        assert.deepStrictEqual(readings, [item.on, item.kun].map(escapeHtml),
            `Lesson ${lesson}:${char} HTML must show dictionary On/Kun`);
        const examples = [...cardHtml.matchAll(/<li><span lang="ja">([^<]*)<\/span>: ([\s\S]*?)<\/li>/g)]
            .map(match => [match[1], match[2]]);
        assert.deepStrictEqual(examples, item.examples.map(example =>
            [`${escapeHtml(example.word)} (${escapeHtml(example.reading)})`, escapeHtml(example.vi) +
                (example.note ? `<small class="kanji-example-note">${escapeHtml(example.note)}</small>` : '')]),
            `Lesson ${lesson}:${char} HTML must retain every example's word, reading and Vietnamese meaning`);
        assert.strictEqual((cardHtml.match(/<svg viewBox="0 0 109 109" role="img"/g) || []).length, item.strokes,
            `Lesson ${lesson}:${char} must show every stroke as a drawing`);
        assert(cardHtml.includes(`lesson=${lesson}&amp;char=${char}#tab-cards`),
            `Lesson ${lesson}:${char} must link to its own stroke player`);
    });
    const officialWords = new Set(officialRows.map(item => item.word));
    assert.deepStrictEqual(
        studyKanji[`lesson_${lesson}`],
        source[`lesson_${lesson}`],
        `Generated Kanji source must merge the complete official and supplied lists in Lesson ${lesson}`
    );
    officialRows.forEach(item => {
        assert(html.includes(item.word), `Official Kanji word ${item.word} missing from Lesson ${lesson} HTML`);
        assert(html.includes(item.kana), `Official Kanji reading ${item.kana} missing from Lesson ${lesson} HTML`);
    });
    const supplied = worksheetKanji[`lesson_${lesson}`] || [];
    supplied.forEach((item, index) => {
        assert(kanjiSection.includes(`data-word="${escapeHtml(item.word)}"><td>${index + 1}</td><td lang="ja">${escapeHtml(item.word)}</td><td lang="ja">${escapeHtml(item.kana)}</td><td>${escapeHtml(item.mean)}`),
            `Lesson ${lesson}: supplied word ${item.word} must retain its order, reading and meaning in the table`);
        for (const char of new Set(characters(item.word))) {
            const card = characterCards.find(card => card.char === char);
            assert(card?.examples.some(ex => ex.word === item.word && ex.reading === item.kana && ex.vi === item.mean),
                `Lesson ${lesson}: ${item.word} must be an example of ${char}`);
        }
    });

    const rows = context.VOCAB_121_DATA.filter(item => item.lesson === `A2-2 L${lesson}`);
    assert.strictEqual(rows.length, source[`lesson_${lesson}`].length, `Kanji vocab count mismatch in Lesson ${lesson}`);
    rows.forEach((row, i) => {
        const item = source[`lesson_${lesson}`][i];
        assert.strictEqual(row.kanji, item.word);
        assert.strictEqual(row.kana, item.kana);
        assert.strictEqual(row.vi, item.mean);
    });

    const expectedGrammar = curriculumChecks[lesson] || [];
    expectedGrammar.forEach(pattern => {
        assert(html.includes(pattern), `Official grammar item "${pattern}" missing from Lesson ${lesson}`);
    });
    quiz.filter(q => q.category === 'Chữ Hán').forEach(q => {
        assert(q.scopeKanji && officialWords.has(q.scopeKanji), `Lesson ${lesson} Kanji quiz target is outside its official list: ${q.scopeKanji}`);
        const target = officialRows.find(item => item.word === q.scopeKanji);
        assert(target, `Missing official target ${q.scopeKanji} in Lesson ${lesson}`);
        assert([target.kana, target.mean].includes(q.options[q.correct]),
            `Lesson ${lesson} Kanji answer doesn't match ${q.scopeKanji}`);
    });
    quiz.filter(q => q.category === 'Ngữ pháp').forEach(q => {
        assert.strictEqual(q.grammarScope, 'official', `Lesson ${lesson} grammar quiz isn't mapped to a confirmed pattern: ${q.q}`);
    });
    const grammarPrompts = quiz.filter(q => q.category === 'Ngữ pháp').map(q => q.q.replace(/\[[^\]]+\]/g, ''));
    assert.strictEqual(new Set(grammarPrompts).size, grammarPrompts.length, `Duplicate grammar quiz prompt in Lesson ${lesson}`);
    if (lesson === 6) {
        const answer = quiz.find(q => q.q.includes('沖縄旅行はどうでしたか'));
        assert.strictEqual(answer.options[answer.correct], 'きれいでした', 'Lesson 6 must use the correct polite past form');
    }
    if (lesson === 13) {
        assert(!quiz.some(q => q.q.includes('京都寺')), 'Lesson 13 contains an invalid place name');
    }

    totalVocab += vocab.length;
    totalQuiz += quiz.length;
    totalKanji += rows.length;
}

assert.strictEqual(totalVocab, 439, 'Official A2-2 vocabulary should contain 439 entries');
assert.strictEqual(totalQuiz, 290, 'A2-2 should have 290 quiz items after the four lesson expansions');
assert.strictEqual(totalKanji, 253, 'Merged A2-2 Kanji word list must contain 253 entries');
assert.strictEqual(Array.from({length:18}, (_, i) => officialKanji[`lesson_${i + 1}`].length).reduce((a,b) => a+b), 181,
    'Original official reference must retain its 181 words');

const reviewContext = { window: {} };
vm.runInNewContext(read('assets/data/mini_a2_2_1_4_data.js'), reviewContext);
const reviewData = JSON.parse(JSON.stringify(reviewContext.window.MINI_A2_2_1_4_DATA));
const reviewHtml = read('tests/On_Tap_Mini_Test_A2_2_1_4.html');
const supplementWords = [
    ['紹介', 'しょうかい', 'Giới thiệu'], ['一番目', 'いちばんめ', 'Thứ nhất'],
    ['住所', 'じゅうしょ', 'Địa chỉ'], ['姉妹', 'しまい', 'Chị em'],
    ['水族館', 'すいぞくかん', 'Thủy cung'], ['成長', 'せいちょう', 'Trưởng thành, phát triển'],
    ['近所', 'きんじょ', 'Hàng xóm, lân cận'], ['兄弟', 'きょうだい', 'Anh em'],
    ['近い', 'ちかい', 'Gần'], ['一番', 'いちばん', 'Nhất, số một'],
    ['最近', 'さいきん', 'Gần đây'], ['部屋', 'へや', 'Căn phòng'], ['歌手', 'かしゅ', 'Ca sĩ']
].map(([word, kana, mean]) => ({ word, kana, mean }));
const expectedGrammar = [
    'S は N という意味です', 'N1 という N2: tên gọi', 'Thể thông thường + danh từ',
    'Miêu tả tính chất: A は B が', 'N đang làm V: Vている + N', 'Trông có vẻ: ～そうです／～そうな N', 'Làm V một cách ADJ: ～く／～に／～そうに',
    'Vì: ～ので', 'Nhấn mạnh danh từ: ～のは N です', 'Nếu là N thì: Nなら', 'Mỗi thứ / mỗi lượt: ～ずつ',
    'Không được làm V: ～ては／ではいけません', 'Làm V1 xong rồi làm V2: ～てから', 'Trạng thái / cách thức: Vて／Vないで V2', 'Cứ hễ làm V thì: ～と'
];
const expectedGrammarCounts = [3, 4, 4, 4];
expectedGrammarCounts.forEach((count, index) => {
    const lessonHtml = read(`lessons/Marugoto_A2_2_Lesson_${index + 1}.html`);
    assert.strictEqual(
        (lessonHtml.match(/<section class="content-section" id="sec-grammar\d+">/g) || []).length,
        count,
        `Lesson ${index + 1} must render its canonical grammar section count`
    );
});
const reviewScopes = [1, 2, 3, 4].map(number => [`L${number}`, officialKanji[`lesson_${number}`]]);
reviewScopes.push(['SUPPLEMENT', supplementWords]);
assert.strictEqual(reviewData.rawKanji.length, 77, 'Review must have 77 character/scope cards');
assert.deepStrictEqual(reviewData.rawKanji.map(item => [item.lesson, item.char]),
    reviewScopes.flatMap(([scope, words]) => orderedCharacters(words).map(char => [scope, char])),
    'Review cards must preserve lesson order followed by worksheet characters in first-occurrence order');
const reviewCounts = reviewScopes.map(([scope, words]) => {
    const cards = reviewData.rawKanji.filter(item => item.lesson === scope);
    assertCharacterCards(cards, words, `Review ${scope}`);
    const label = scope === 'SUPPLEMENT' ? 'Bổ sung • Phiếu' : `Bài ${scope.slice(1)}`;
    assert(cards.every(item => item.lessonName === label));
    if (scope === 'SUPPLEMENT') {
        assert(cards.every(item => item.sourceScope === 'worksheet'), 'Worksheet cards must retain their source scope');
    } else {
        assert(reviewHtml.includes(`filterKanji('${scope}', this)">${label} (${cards.length} chữ)`));
    }
    return cards.length;
});
assert.deepStrictEqual(reviewCounts, [15, 12, 19, 9, 22], 'Review must have 55 official and 22 worksheet character cards');
assert.deepStrictEqual([...new Set([...characterSource.map(item => item.char), ...orderedCharacters(supplementWords)])].sort(),
    Object.keys(characterReference).sort(), 'The snapshot must cover every official and worksheet character');
assert.strictEqual((reviewHtml.match(/class="content-section review-grammar-section"/g) || []).length, 15,
    'Review theory must render all 15 canonical grammar sections');
expectedGrammar.forEach((title, i) => {
    assert(reviewHtml.includes(title), `Review theory is missing grammar section ${i + 1}: ${title}`);
});
assert(reviewHtml.includes('Câu luyện dịch • Đáp án tham khảo'));
assert(reviewHtml.includes("filterKanji('SUPPLEMENT', this)"));
assert(reviewHtml.includes(`Tất cả (${reviewData.rawKanji.length} thẻ)`));
assert(reviewHtml.includes(`Bổ sung từ phiếu (${reviewCounts[4]} chữ)`));
assert(reviewHtml.includes(`${reviewCounts.slice(0, 4).reduce((sum, count) => sum + count, 0)} thẻ từ bài 1–4 và ${reviewCounts[4]} thẻ bổ sung từ phiếu`));
assert(!reviewHtml.includes('__KANJI_COUNT__') && !reviewHtml.includes('__SUPPLEMENT_COUNT__'));
assert.strictEqual((reviewHtml.match(/class="contraction-table"/g) || []).length, 1);
const reviewContractions = reviewHtml.match(/<table class="contraction-table">([\s\S]*?)<\/table>/)[1];
assert.strictEqual((reviewContractions.match(/<tr><td>/g) || []).length, 10, 'Review contraction table must have 10 verb rows');
const reviewSummary = reviewHtml.match(/<details[^>]*id="review-grammar-summary">([\s\S]*?)<\/details>/)[1];
assert.strictEqual((reviewSummary.match(/<th scope="row">/g) || []).length, 18, 'PDF summary must cover all 18 structures');
assert.strictEqual((reviewSummary.match(/<li>/g) || []).length, 6, 'PDF summary must include all six reminders');
assert.strictEqual((reviewHtml.match(/class="review-reference-table"/g) || []).length, 6, 'Render the PDF summary and five rule tables');
for (const match of reviewSummary.matchAll(/href="#(review-grammar\d+)"/g)) {
    assert(reviewHtml.includes(`id="${match[1]}"`), `PDF summary target missing: ${match[1]}`);
}
assert(reviewHtml.includes('../docs/pdf/ON_TAP_NGU_PHAP_LESSON_1_4_A2_2.pdf'), 'Review must link its source PDF');
for (const [lesson, examples] of [
    [2, ['ミナさんは親切そうです。']],
    [3, ['一人に一つずつあげます。']],
    [4, ['傘を持って出かけます。', '傘を持たないで出かけます。', '春になると、桜が咲きます。', 'Vる／Vない ＋ と、～。']],
]) {
    const lessonHtml = read(`lessons/Marugoto_A2_2_Lesson_${lesson}.html`);
    for (const example of examples) {
        assert(reviewHtml.includes(example), `PDF example/formula missing from review: ${example}`);
        assert(lessonHtml.includes(example), `PDF example/formula missing from Lesson ${lesson}: ${example}`);
    }
}
const lesson4Html = read('lessons/Marugoto_A2_2_Lesson_4.html');
assert(lesson4Html.includes('class="contraction-table"'), 'Lesson 4 must render the canonical contraction data');
assert.strictEqual((lesson4Html.match(/<tr><td>/g) || []).length, 10, 'Lesson 4 contraction table must have 10 rows');
assert(reviewHtml.includes('mini-test-a2-2-1-4.js?v=7'));
assert(reviewHtml.includes('mini_a2_2_1_4_data.js?v=5'));
assert(reviewHtml.includes('kana-review-practice.css?v=5'));
assert(reviewHtml.includes('id="tab-kana"'));
assert(!reviewHtml.includes('kana-review-entry'), 'Remove the top practice CTA');
assert(!reviewHtml.includes('gradeKanaLesson()'), 'Grade each visible sentence instead of the whole lesson');
assert(reviewHtml.includes('kanaReviewProgressBar') && reviewHtml.includes('role="progressbar"'));
assert(reviewHtml.includes('id="kanaLessonGrammar"'));
assert.strictEqual(reviewData.kanaReviewLessons.length, 4);
const kanaGrammarTargets = [
    ['S は N という意味です', 'N1 という N2', 'Thể thông thường + danh từ'],
    ['A は B が', 'Vている + N', '～そうです／～そうな N', 'Trạng từ ～く／～に／～そうに'],
    ['～ので', '～のは N です', 'N なら', '～ずつ'],
    ['～てはいけません', '～てから', 'Vて／Vないで', '～と'],
];
const kanaIds = new Set();
reviewData.kanaReviewLessons.forEach((lesson, index) => {
    assert.strictEqual(lesson.lesson, index + 1);
    assert.strictEqual(lesson.items.length, 20, `Kana lesson ${lesson.lesson} must contain exactly 20 sentences`);
    assert.deepStrictEqual(lesson.grammarFocus, kanaGrammarTargets[index], `Kana lesson ${lesson.lesson} must show its official grammar focus`);
    const vocab = reviewData.rawVocab.filter(item => item.l === `L${lesson.lesson}`);
    const covered = new Set();
    lesson.items.forEach(item => {
        assert(item.id && !kanaIds.has(item.id), 'Kana question IDs must be stable and unique');
        kanaIds.add(item.id);
        assert(item.vi && item.jp && item.grammar && Array.isArray(item.accepted));
        for (const answer of [item.jp, ...item.accepted]) {
            assert(/^[\p{Script=Hiragana}\p{Script=Katakana}ー\p{P}\s]+$/u.test(answer),
                `Kana answer must contain only hiragana, katakana and punctuation: ${item.id}: ${answer}`);
        }
        assert(Array.isArray(item.vocab) && item.vocab.length > 0);
        item.vocab.forEach(number => {
            assert(Number.isInteger(number) && number >= 1 && number <= vocab.length, `Unknown vocabulary in ${item.id}`);
            covered.add(number);
            const katakana = vocab[number - 1].kana.match(/[\p{Script=Katakana}ー]+/gu) || [];
            katakana.forEach(word => {
                for (const answer of [item.jp, ...item.accepted]) {
                    assert(answer.includes(word), `Katakana vocabulary must keep its spelling in ${item.id}: ${word}`);
                }
            });
        });
    });
    assert.deepStrictEqual([...covered].sort((a, b) => a - b), Array.from({ length: vocab.length }, (_, i) => i + 1),
        `Kana lesson ${lesson.lesson} must cover all of its new vocabulary`);
});
assert.strictEqual(kanaIds.size, 80);
const kanaById = new Map(reviewData.kanaReviewLessons.flatMap(lesson => lesson.items.map(item => [item.id, item])));
assert.strictEqual(kanaById.get('l1-q01').vi, 'Lời tự giới thiệu mà người bạn mới nói rất hay.');
assert(kanaById.get('l1-q01').jp.includes('ともだちがしたじこしょうかい'));
assert(kanaById.get('l1-q04').jp.includes('わたしがすんでいるむら'));
assert(kanaById.get('l1-q11').jp.includes('わたしがうまれたむら'));
assert.strictEqual(reviewData.part1Data.length, 10);
assert.strictEqual(reviewData.part2Data.length, 5);
assert.strictEqual(reviewData.part3Data.length, 5);
assert.strictEqual(reviewData.part4Data.length, 4);
assert.strictEqual(reviewData.part5Data.reduce((count, passage) => count + passage.questions.length, 0), 4);
assert.strictEqual(reviewData.part6Data.length, 4);
assert.strictEqual(reviewData.part1Data[4].options[2], '着ます', 'Ambiguous completed-clothing distractor must be removed without moving its slot');
assert(reviewData.part1Data[7].q.includes('現在・肯定の普通形'));
assert(reviewData.part1Data[9].q.includes('V-ては いけません'));
assert(reviewData.part3Data.find(item => item.id === 19).sentence.includes('現在・肯定の普通形'));
assert.strictEqual(reviewData.part6Data.find(item => item.id === 30).vi, 'Đứa bé đang ăn bánh kem một cách ngon lành.');

const curriculumSource = read('scripts/a2_2/official_curriculum.py');
for (const name of ['QUIZ_OVERRIDES', 'GRAMMAR_OVERRIDE_IDS']) {
    const match = curriculumSource.match(new RegExp(`${name}\\s*=\\s*\\{([\\s\\S]*?)\\n\\}`));
    assert(match, `Missing ${name} declaration`);
    const keys = [...match[1].matchAll(/\((\d+),\s*(\d+)\)\s*(?=[:,])/g)]
        .map(([, lesson, question]) => `${lesson}:${question}`);
    assert.strictEqual(new Set(keys).size, keys.length, `${name} contains duplicate lesson/question keys`);
}

console.log(`✅ A2-2 curriculum checked: ${totalVocab} vocabulary cards, ${totalQuiz} quiz questions and ${totalKanji} Kanji words across all 18 lessons (all 181 official words and all 111 supplied words retained); ${characterSource.length} lesson character cards, ${reviewData.rawKanji.length} review cards (55 official + 22 worksheet), ${Object.keys(characterReference).length} dictionary characters.`);
