"""Focused browser coverage for the Japanese potential-form lab."""
import unittest

try:
    from . import test_browser as harness
except ImportError:
    import test_browser as harness


class PotentialForms(unittest.TestCase):
    setUpClass = classmethod(harness.StudyFlows.setUpClass.__func__)
    tearDownClass = classmethod(harness.StudyFlows.tearDownClass.__func__)
    setUp = harness.StudyFlows.setUp
    tearDown = harness.StudyFlows.tearDown
    go = harness.StudyFlows.go
    reload = harness.StudyFlows.reload

    DATA = [
        ("行く", "いく", "いける", "いけます", "いけない", "いけた"),
        ("買う", "かう", "かえる", "かえます", "かえない", "かえた"),
        ("書く", "かく", "かける", "かけます", "かけない", "かけた"),
        ("泳ぐ", "およぐ", "およげる", "およげます", "およげない", "およげた"),
        ("話す", "はなす", "はなせる", "はなせます", "はなせない", "はなせた"),
        ("待つ", "まつ", "まてる", "まてます", "まてない", "まてた"),
        ("遊ぶ", "あそぶ", "あそべる", "あそべます", "あそべない", "あそべた"),
        ("飲む", "のむ", "のめる", "のめます", "のめない", "のめた"),
        ("読む", "よむ", "よめる", "よめます", "よめない", "よめた"),
        ("帰る", "かえる", "かえれる", "かえれます", "かえれない", "かえれた"),
        ("入る", "はいる", "はいれる", "はいれます", "はいれない", "はいれた"),
        ("走る", "はしる", "はしれる", "はしれます", "はしれない", "はしれた"),
        ("切る", "きる", "きれる", "きれます", "きれない", "きれた"),
        ("作る", "つくる", "つくれる", "つくれます", "つくれない", "つくれた"),
        ("会う", "あう", "あえる", "あえます", "あえない", "あえた"),
        ("食べる", "たべる", "たべられる", "たべられます", "たべられない", "たべられた"),
        ("見る", "みる", "みられる", "みられます", "みられない", "みられた"),
        ("寝る", "ねる", "ねられる", "ねられます", "ねられない", "ねられた"),
        ("起きる", "おきる", "おきられる", "おきられます", "おきられない", "おきられた"),
        ("借りる", "かりる", "かりられる", "かりられます", "かりられない", "かりられた"),
        ("降りる", "おりる", "おりられる", "おりられます", "おりられない", "おりられた"),
        ("着る", "きる", "きられる", "きられます", "きられない", "きられた"),
        ("来る", "くる", "こられる", "こられます", "こられない", "こられた"),
        ("する", "する", "できる", "できます", "できない", "できた"),
        ("勉強する", "べんきょうする", "べんきょうできる", "べんきょうできます", "べんきょうできない", "べんきょうできた"),
        ("持って来る", "もってくる", "もってこられる", "もってこられます", "もってこられない", "もってこられた"),
        ("聞く", "きく", "きける", "きけます", "きけない", "きけた"),
        ("使う", "つかう", "つかえる", "つかえます", "つかえない", "つかえた"),
        ("持つ", "もつ", "もてる", "もてます", "もてない", "もてた"),
        ("運転する", "うんてんする", "うんてんできる", "うんてんできます", "うんてんできない", "うんてんできた"),
    ]

    def open_practice(self):
        self.go("the_kha_nang.html")
        self.page.locator('[data-vol-tab="vol-practice"]').click()

    def test_all_30_verbs_have_four_standard_forms(self):
        self.open_practice()
        self.page.locator("#volGroupFilter").select_option("all")
        for form_index, form in enumerate(("plain", "polite", "negative", "past"), 2):
            self.page.locator("#potFormFilter").select_option(form)
            self.assertIn(("いける", "いけます", "いけない", "いけた")[form_index - 2],
                          self.page.locator("#volAnswer").get_attribute("placeholder"))
            for index, (kanji, reading, plain, polite, negative, past) in enumerate(self.DATA):
                with self.subTest(form=form, index=index, verb=kanji):
                    self.assertEqual(self.page.locator("#volVerb").inner_text(), kanji)
                    self.assertEqual(self.page.locator("#volReading").inner_text(), reading)
                    expected = (plain, polite, negative, past)[form_index - 2]
                    self.page.locator("#volAnswer").fill(expected)
                    self.page.locator("#volCheck").click()
                    self.assertIn("Đúng", self.page.locator("#volFeedback").inner_text())
                    self.page.locator("#volCheck").click()

    def test_lookup_audio_and_display_preserve_kanji_reading(self):
        self.go("the_kha_nang.html")
        self.assertEqual(self.page.locator("#potVerbSelect option").count(), 30)
        self.page.locator("#potVerbSelect").select_option("kuru")
        self.assertIn("来られる（こられる）", self.page.locator("#potPlain").inner_text())
        self.page.locator("#potVerbSelect").select_option("motte-kuru")
        self.assertIn("持って来られる（もってこられる）", self.page.locator("#potPlain").inner_text())
        self.page.evaluate("() => { window.__spoken = []; window.speakJapanese = text => window.__spoken.push(text); }")
        self.page.locator("#potLookupListen").click()
        self.assertEqual(self.page.evaluate("window.__spoken.at(-1)"), "もってこられる")
        self.page.locator('[data-vol-tab="vol-practice"]').click()
        self.page.locator("#volReveal").click()
        self.page.locator("#volListen").click()
        self.assertEqual(self.page.evaluate("window.__spoken.at(-1)"), "いける")

    def test_tabs_keyboard_mobile_and_composition_enter(self):
        self.open_practice()
        self.page.set_viewport_size({"width": 360, "height": 900})
        self.assertEqual(self.page.evaluate("document.documentElement.scrollWidth"), 360)
        subtitle = self.page.locator(".vol-hero p").filter(has_text="Nói").first
        self.assertNotIn("255, 255, 255", subtitle.evaluate("el => getComputedStyle(el).color"))
        self.page.locator('[data-vol-tab="vol-practice"]').press("ArrowLeft")
        self.assertTrue(self.page.locator('[data-vol-tab="vol-usage"]').get_attribute("aria-selected") == "true")
        self.page.locator('[data-vol-tab="vol-usage"]').press("Home")
        self.assertTrue(self.page.locator('[data-vol-tab="vol-rules"]').get_attribute("aria-selected") == "true")
        self.page.locator('[data-vol-tab="vol-rules"]').press("End")
        self.assertTrue(self.page.locator('[data-vol-tab="vol-practice"]').get_attribute("aria-selected") == "true")
        self.page.locator("#volAnswer").fill("いける")
        self.page.evaluate("""() => document.getElementById('volAnswer').dispatchEvent(
            new KeyboardEvent('keydown', {key:'Enter', keyCode:13, isComposing:true, bubbles:true}))""")
        self.assertNotIn("Đúng", self.page.locator("#volFeedback").inner_text())
        self.page.locator("#volAnswer").press("Enter")
        self.assertIn("Đúng", self.page.locator("#volFeedback").inner_text())

    def test_drafts_filters_forms_and_lookup_persist_without_overwriting(self):
        self.open_practice()
        self.page.locator("#volAnswer").fill(" いける ")
        self.page.locator("#potFormFilter").select_option("negative")
        self.page.locator("#volAnswer").fill("いけない")
        self.page.locator("#volGroupFilter").select_option("1")
        self.page.locator('[data-vol-tab="vol-rules"]').click()
        self.page.locator("#potVerbSelect").select_option("unten-suru")
        self.page.locator('[data-vol-tab="vol-usage"]').click()
        self.reload()
        self.assertEqual(self.page.locator("#volAnswer").input_value(), "いけない")
        self.assertEqual(self.page.locator("#potFormFilter").input_value(), "negative")
        self.assertEqual(self.page.locator("#volGroupFilter").input_value(), "1")
        self.assertEqual(self.page.locator("#potVerbSelect").input_value(), "unten-suru")
        self.assertEqual(self.page.locator('[data-vol-tab="vol-usage"]').get_attribute("aria-selected"), "true")
        self.page.locator('[data-vol-tab="vol-practice"]').click()
        self.page.locator("#potFormFilter").select_option("plain")
        self.assertEqual(self.page.locator("#volAnswer").input_value(), " いける ")

    def test_reset_is_scoped_and_blocked_storage_is_safe(self):
        self.open_practice()
        self.page.evaluate("""() => {
            localStorage.setItem('unrelated_page_state', 'keep');
            localStorage.setItem('marugoto_potential_v1', JSON.stringify({answers:{'iku:plain':{draft:'いける',checked:true}}}));
        }""")
        self.reload()
        self.page.locator('[data-vol-tab="vol-practice"]').click()
        self.page.locator("#volReset").click()
        self.assertEqual(self.page.evaluate("localStorage.getItem('unrelated_page_state')"), "keep")
        self.assertEqual(self.page.evaluate("Object.keys(JSON.parse(localStorage.getItem('marugoto_potential_v1')).answers)"), [])

        blocked = self.browser.new_context(viewport={"width": 390, "height": 844})
        blocked.add_init_script("Storage.prototype.setItem=function(){throw new Error('blocked')}; Storage.prototype.getItem=function(){throw new Error('blocked')};")
        page = blocked.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.clock.install()
        page.goto(self.base + "the_kha_nang.html")
        page.clock.run_for(400)
        self.assertEqual(page.locator("#potVerbSelect option").count(), 30)
        self.assertEqual(errors, [])
        blocked.close()


if __name__ == "__main__":
    unittest.main()
