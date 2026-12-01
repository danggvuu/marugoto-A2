/* Potential-form practice keeps group membership explicit for ambiguous verbs. */
(() => {
    'use strict';

    const verbs = [
        { id: 'iku', ru: 'いく', kanji: '行く', vi: 'Đi', group: 1 },
        { id: 'kau', ru: 'かう', kanji: '買う', vi: 'Mua', group: 1 },
        { id: 'kaku', ru: 'かく', kanji: '書く', vi: 'Viết', group: 1 },
        { id: 'oyogu', ru: 'およぐ', kanji: '泳ぐ', vi: 'Bơi', group: 1 },
        { id: 'hanasu', ru: 'はなす', kanji: '話す', vi: 'Nói chuyện', group: 1 },
        { id: 'matsu', ru: 'まつ', kanji: '待つ', vi: 'Chờ', group: 1 },
        { id: 'asobu', ru: 'あそぶ', kanji: '遊ぶ', vi: 'Chơi', group: 1 },
        { id: 'nomu', ru: 'のむ', kanji: '飲む', vi: 'Uống', group: 1 },
        { id: 'yomu', ru: 'よむ', kanji: '読む', vi: 'Đọc', group: 1 },
        { id: 'kaeru', ru: 'かえる', kanji: '帰る', vi: 'Về nhà (nhóm 1)', group: 1 },
        { id: 'hairu', ru: 'はいる', kanji: '入る', vi: 'Vào (nhóm 1)', group: 1 },
        { id: 'hashiru', ru: 'はしる', kanji: '走る', vi: 'Chạy (nhóm 1)', group: 1 },
        { id: 'kiru-cut', ru: 'きる', kanji: '切る', vi: 'Cắt (nhóm 1)', group: 1 },
        { id: 'tsukuru', ru: 'つくる', kanji: '作る', vi: 'Làm, chế biến', group: 1 },
        { id: 'au', ru: 'あう', kanji: '会う', vi: 'Gặp', group: 1 },
        { id: 'taberu', ru: 'たべる', kanji: '食べる', vi: 'Ăn', group: 2 },
        { id: 'miru', ru: 'みる', kanji: '見る', vi: 'Xem', group: 2 },
        { id: 'neru', ru: 'ねる', kanji: '寝る', vi: 'Ngủ', group: 2 },
        { id: 'okiru', ru: 'おきる', kanji: '起きる', vi: 'Thức dậy', group: 2 },
        { id: 'kariru', ru: 'かりる', kanji: '借りる', vi: 'Mượn (nhóm 2)', group: 2 },
        { id: 'oriru', ru: 'おりる', kanji: '降りる', vi: 'Xuống xe (nhóm 2)', group: 2 },
        { id: 'kiru-wear', ru: 'きる', kanji: '着る', vi: 'Mặc áo (nhóm 2)', group: 2 },
        { id: 'kuru', ru: 'くる', kanji: '来る', vi: 'Đến', group: 3 },
        { id: 'suru', ru: 'する', kanji: 'する', vi: 'Làm', group: 3 },
        { id: 'benkyou', ru: 'べんきょうする', kanji: '勉強する', vi: 'Học', group: 3 },
        { id: 'motte-kuru', ru: 'もってくる', kanji: '持って来る', vi: 'Mang đến', group: 3 },
        { id: 'kiku', ru: 'きく', kanji: '聞く', vi: 'Nghe, hỏi', group: 1 },
        { id: 'tsukau', ru: 'つかう', kanji: '使う', vi: 'Dùng', group: 1 },
        { id: 'motsu', ru: 'もつ', kanji: '持つ', vi: 'Cầm, có', group: 1 },
        { id: 'unten-suru', ru: 'うんてんする', kanji: '運転する', vi: 'Lái xe', group: 3 }
    ];

    const storageKey = 'marugoto_potential_v1';
    const tabs = ['vol-rules', 'vol-usage', 'vol-practice'];
    const forms = ['plain', 'polite', 'negative', 'past'];
    const formLabels = {
        plain: 'Thể khả năng ngắn (hiragana)',
        polite: 'Thể khả năng lịch sự (hiragana)',
        negative: 'Thể khả năng phủ định ngắn (hiragana)',
        past: 'Thể khả năng quá khứ ngắn (hiragana)'
    };
    const formPlaceholders = {
        plain: 'Ví dụ: いける',
        polite: 'Ví dụ: いけます',
        negative: 'Ví dụ: いけない',
        past: 'Ví dụ: いけた'
    };
    const g1Kana = { 'う': 'え', 'く': 'け', 'ぐ': 'げ', 'す': 'せ', 'つ': 'て', 'ぬ': 'ね', 'ぶ': 'べ', 'む': 'め', 'る': 'れ' };
    const g1Suffix = { 'う': 'える', 'く': 'ける', 'ぐ': 'げる', 'す': 'せる', 'つ': 'てる', 'ぬ': 'ねる', 'ぶ': 'べる', 'む': 'める', 'る': 'れる' };
    const state = {
        tab: 'vol-rules',
        group: 'all',
        current: verbs[0].id,
        form: 'plain',
        lookup: verbs[0].id,
        answers: {}
    };

    window.__MARUGOTO_NATIVE_DOM_DISABLED__ = true;
    window.__MARUGOTO_CP_EXTRA_KEYS__ = [storageKey];

    const el = id => document.getElementById(id);
    const normalize = value => String(value || '').normalize('NFKC').replace(/[\s\u3000]+/g, '');
    const isHiragana = value => /^[\u3041-\u3096ー]+$/u.test(value);
    const answerKey = (verb, form = state.form) => `${verb.id}:${form}`;
    const validVerb = id => verbs.some(verb => verb.id === id);

    function plainKana(verb) {
        if (verb.group === 2) return `${verb.ru.slice(0, -1)}られる`;
        if (verb.group === 3) {
            if (verb.ru.endsWith('する')) return `${verb.ru.slice(0, -2)}できる`;
            return `${verb.ru.slice(0, -2)}こられる`;
        }
        const ending = verb.ru.slice(-1);
        return `${verb.ru.slice(0, -1)}${g1Kana[ending]}る`;
    }

    function plainKanji(verb) {
        if (verb.group === 2) return `${verb.kanji.slice(0, -1)}られる`;
        if (verb.group === 3) {
            if (verb.ru.endsWith('する')) return `${verb.kanji.slice(0, -2)}できる`;
            return `${verb.kanji.slice(0, -1)}られる`;
        }
        return `${verb.kanji.slice(0, -1)}${g1Suffix[verb.ru.slice(-1)]}`;
    }

    function conjugate(verb, form = state.form) {
        const kana = plainKana(verb);
        const kanji = plainKanji(verb);
        if (form === 'plain') return { kana, kanji };
        const kanaStem = kana.slice(0, -1);
        const kanjiStem = kanji.slice(0, -1);
        const suffix = { polite: 'ます', negative: 'ない', past: 'た' }[form];
        return { kana: `${kanaStem}${suffix}`, kanji: `${kanjiStem}${suffix}` };
    }

    function formatForm(result) {
        return result.kanji === result.kana ? result.kana : `${result.kanji}（${result.kana}）`;
    }

    function save() {
        try { localStorage.setItem(storageKey, JSON.stringify(state)); } catch (error) {}
    }

    function load() {
        let saved;
        try { saved = JSON.parse(localStorage.getItem(storageKey) || 'null'); } catch (error) { return; }
        if (!saved || typeof saved !== 'object' || Array.isArray(saved)) return;
        if (tabs.includes(saved.tab)) state.tab = saved.tab;
        if (['all', '1', '2', '3'].includes(String(saved.group))) state.group = String(saved.group);
        if (validVerb(saved.current)) state.current = saved.current;
        if (forms.includes(saved.form)) state.form = saved.form;
        if (validVerb(saved.lookup)) state.lookup = saved.lookup;

        const savedAnswers = saved.answers;
        if (!savedAnswers || typeof savedAnswers !== 'object' || Array.isArray(savedAnswers)) return;
        for (const verb of verbs) {
            for (const form of forms) {
                const key = `${verb.id}:${form}`;
                const answer = savedAnswers[key];
                if (answer && typeof answer === 'object' && !Array.isArray(answer) && typeof answer.draft === 'string') {
                    state.answers[key] = {
                        draft: answer.draft,
                        checked: answer.checked === true,
                        revealed: answer.revealed === true
                    };
                }
            }
            /* Keep a pre-form-version draft useful without allowing it to overwrite a form answer. */
            const legacy = savedAnswers[verb.id];
            if (!state.answers[`${verb.id}:plain`] && legacy && typeof legacy.draft === 'string') {
                state.answers[`${verb.id}:plain`] = {
                    draft: legacy.draft,
                    checked: legacy.checked === true,
                    revealed: legacy.revealed === true
                };
            }
        }
    }

    function setTab(tab) {
        if (!tabs.includes(tab)) return;
        state.tab = tab;
        document.querySelectorAll('[data-vol-tab]').forEach(button => {
            const active = button.dataset.volTab === tab;
            button.setAttribute('aria-selected', String(active));
            button.tabIndex = active ? 0 : -1;
            const panel = el(button.dataset.volTab);
            if (panel) panel.hidden = !active;
        });
        save();
    }

    function pool() {
        return verbs.filter(verb => state.group === 'all' || String(verb.group) === state.group);
    }

    function currentVerb() {
        const list = pool();
        return list.find(verb => verb.id === state.current) || list[0];
    }

    function answerFor(verb) {
        return state.answers[answerKey(verb)] || {};
    }

    function renderLookup() {
        const verb = verbs.find(item => item.id === state.lookup) || verbs[0];
        state.lookup = verb.id;
        const selected = el('potVerbSelect');
        if (selected && selected.value !== verb.id) selected.value = verb.id;
        for (const form of forms) {
            const target = el(`pot${form[0].toUpperCase()}${form.slice(1)}`);
            if (target) target.textContent = formatForm(conjugate(verb, form));
        }
        const ending = verb.group === 1 ? `${verb.ru.slice(-1)} → ${g1Suffix[verb.ru.slice(-1)]}`
            : verb.group === 2 ? 'Bỏ る, thêm られる.'
                : verb.ru.endsWith('する') ? 'する → できる.' : 'くる → こられる.';
        if (el('potLookupRule')) el('potLookupRule').textContent = `Nhóm ${verb.group}: ${ending}`;
    }

    function render(focus = false) {
        const list = pool();
        const verb = currentVerb();
        if (!verb) return;
        state.current = verb.id;
        const index = list.indexOf(verb);
        const answer = answerFor(verb);
        const draft = typeof answer.draft === 'string' ? answer.draft : '';
        const value = normalize(draft);
        const expected = conjugate(verb);
        const correct = Boolean(answer.checked && isHiragana(value) && value === expected.kana);
        const ready = Boolean((answer.checked && value) || answer.revealed);
        if (el('volVerb')) el('volVerb').textContent = verb.kanji;
        if (el('volReading')) el('volReading').textContent = verb.ru;
        if (el('volMeaning')) el('volMeaning').textContent = verb.vi;
        if (el('volPosition')) el('volPosition').textContent = `Câu ${index + 1} / ${list.length}`;
        if (el('volQuestionGroup')) el('volQuestionGroup').textContent = `NHÓM ${verb.group}`;
        if (el('volAnswer') && el('volAnswer').value !== draft) el('volAnswer').value = draft;
        if (el('potAnswerLabel')) el('potAnswerLabel').textContent = formLabels[state.form];
        if (el('volAnswer')) el('volAnswer').placeholder = formPlaceholders[state.form];
        if (el('volAnswer')) el('volAnswer').setAttribute('aria-invalid', String(Boolean(answer.checked && !correct)));
        if (el('volPracticeCard')) {
            el('volPracticeCard').classList.toggle('is-correct', correct);
            el('volPracticeCard').classList.toggle('is-wrong', Boolean(answer.checked && !correct));
        }
        let feedback = 'Enter: chấm / câu tiếp.';
        if (answer.checked) {
            if (!value) feedback = 'Chưa có đáp án. Hãy nhập thể khả năng bằng hiragana.';
            else if (!isHiragana(value)) feedback = 'Hãy nhập hiragana, không dùng Kanji, katakana hoặc romaji.';
            else feedback = correct ? 'Đúng. Bạn đã chia đúng thể khả năng.' : 'Chưa đúng. Sửa đáp án hoặc xem quy tắc rồi thử lại.';
        } else if (answer.revealed) feedback = 'Đang xem đáp án; câu này chưa được tính đúng.';
        if (el('volFeedback')) el('volFeedback').textContent = feedback;
        if (el('volCheck')) el('volCheck').textContent = ready ? (index === list.length - 1 ? 'Về câu đầu' : 'Câu tiếp') : 'Kiểm tra';
        if (el('volReveal')) {
            el('volReveal').textContent = answer.revealed ? 'Ẩn đáp án' : 'Xem đáp án';
            el('volReveal').setAttribute('aria-expanded', String(Boolean(answer.revealed)));
        }
        if (el('volExplanation')) el('volExplanation').hidden = !answer.revealed;
        if (el('volExpected')) el('volExpected').textContent = `${verb.kanji} → ${formatForm(expected)}`;
        if (el('volRuleHint')) {
            el('volRuleHint').textContent = verb.group === 1
                ? `Nhóm 1: ${verb.ru.slice(-1)} → ${g1Suffix[verb.ru.slice(-1)]}. Sau đó dùng như động từ nhóm 2 (${state.form}).`
                : verb.group === 2 ? 'Nhóm 2: bỏ る, thêm られる; các dạng sau dùng thân khả năng.'
                    : verb.ru.endsWith('する') ? 'Nhóm 3: する → できる; giữ nguyên phần đứng trước する.' : 'Nhóm 3: くる → こられる; 来られる đọc là こられる.';
        }
        const checked = list.filter(item => {
            const itemAnswer = answerFor(item);
            return itemAnswer.checked && normalize(itemAnswer.draft);
        });
        const score = checked.filter(item => normalize(answerFor(item).draft) === conjugate(item).kana).length;
        if (el('volProgress')) el('volProgress').textContent = `Đã chấm ${checked.length}/${list.length} · Đúng ${score}/${list.length}`;
        if (el('volPrevious')) el('volPrevious').disabled = index === 0;
        if (el('volNext')) el('volNext').disabled = index === list.length - 1;
        renderLookup();
        if (focus && el('volAnswer')) el('volAnswer').focus({ preventScroll: true });
    }

    function move(offset) {
        const list = pool();
        const index = list.indexOf(currentVerb());
        state.current = list[Math.max(0, Math.min(list.length - 1, index + offset))].id;
        render(true);
        save();
    }

    function check() {
        const verb = currentVerb();
        const key = answerKey(verb);
        const answer = state.answers[key] || {};
        if ((answer.checked && normalize(answer.draft)) || answer.revealed) {
            const list = pool();
            const index = list.indexOf(verb);
            move(index === list.length - 1 ? -index : 1);
            return;
        }
        state.answers[key] = { draft: el('volAnswer').value, checked: true, revealed: false };
        render();
        save();
    }

    function init() {
        load();
        document.querySelectorAll('[data-vol-tab]').forEach(button => {
            button.addEventListener('click', () => setTab(button.dataset.volTab));
            button.addEventListener('keydown', event => {
                const tabButtons = [...document.querySelectorAll('[data-vol-tab]')];
                let index = tabButtons.indexOf(button);
                if (event.key === 'ArrowRight') index = (index + 1) % tabButtons.length;
                else if (event.key === 'ArrowLeft') index = (index + tabButtons.length - 1) % tabButtons.length;
                else if (event.key === 'Home') index = 0;
                else if (event.key === 'End') index = tabButtons.length - 1;
                else return;
                event.preventDefault();
                setTab(tabButtons[index].dataset.volTab);
                tabButtons[index].focus({ preventScroll: true });
            });
        });
        document.querySelectorAll('[data-vol-audio]').forEach(button => button.addEventListener('click', () => window.speakJapanese?.(button.dataset.volAudio, button)));
        if (el('volGroupFilter')) {
            el('volGroupFilter').value = state.group;
            el('volGroupFilter').addEventListener('change', event => {
                state.group = ['all', '1', '2', '3'].includes(event.target.value) ? event.target.value : 'all';
                state.current = pool()[0].id;
                render();
                save();
            });
        }
        if (el('potFormFilter')) {
            el('potFormFilter').value = state.form;
            el('potFormFilter').addEventListener('change', event => {
                state.form = forms.includes(event.target.value) ? event.target.value : 'plain';
                render();
                save();
            });
        }
        if (el('volAnswer')) {
            el('volAnswer').addEventListener('input', () => {
                const verb = currentVerb();
                state.answers[answerKey(verb)] = { draft: el('volAnswer').value, checked: false, revealed: false };
                render();
                save();
            });
            el('volAnswer').addEventListener('keydown', event => {
                if (event.key === 'Enter' && !event.shiftKey && !event.isComposing && event.keyCode !== 229) {
                    event.preventDefault();
                    check();
                }
            });
        }
        if (el('volCheck')) el('volCheck').addEventListener('click', check);
        if (el('volReveal')) el('volReveal').addEventListener('click', () => {
            const verb = currentVerb();
            const key = answerKey(verb);
            const answer = state.answers[key] || { draft: el('volAnswer').value, checked: false };
            state.answers[key] = { ...answer, revealed: !answer.revealed };
            render();
            save();
        });
        if (el('volListen')) el('volListen').addEventListener('click', () => window.speakJapanese?.(conjugate(currentVerb()).kana, el('volListen')));
        if (el('volPrevious')) el('volPrevious').addEventListener('click', () => move(-1));
        if (el('volNext')) el('volNext').addEventListener('click', () => move(1));
        if (el('volReset')) el('volReset').addEventListener('click', () => {
            if (!window.confirm('Xóa toàn bộ đáp án luyện thể khả năng? Các bài học khác được giữ nguyên.')) return;
            state.answers = {};
            state.current = pool()[0].id;
            render();
            save();
        });
        if (el('potVerbSelect')) {
            el('potVerbSelect').replaceChildren(...verbs.map(verb => {
                const option = document.createElement('option');
                option.value = verb.id;
                option.textContent = `${verb.kanji}（${verb.ru}） · ${verb.vi}`;
                return option;
            }));
            el('potVerbSelect').addEventListener('change', event => {
                if (validVerb(event.target.value)) state.lookup = event.target.value;
                renderLookup();
                save();
            });
        }
        if (el('potLookupListen')) el('potLookupListen').addEventListener('click', () => {
            const verb = verbs.find(item => item.id === state.lookup) || verbs[0];
            window.speakJapanese?.(plainKana(verb), el('potLookupListen'));
        });
        render();
        setTab(state.tab);
    }

    document.addEventListener('DOMContentLoaded', init);
})();
