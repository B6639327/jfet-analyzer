"""Regression tests for the Lab 06 FET Bias & Q-Point Analyzer (offline HTML app).

Run with:
    python -m unittest discover -s tests -v

Requires:
    python -m pip install playwright
    (uses the locally installed Microsoft Edge via channel="msedge")
"""

from __future__ import annotations

import math
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
APP_URI = (ROOT / "index.html").resolve().as_uri()

# (IDQ mA, VGSQ V, VDSQ V, VG V, VS V, VD V)
PRESET_RESULTS = {
    "EE01": (3.125, -1.500, 8.750, -1.500, 0.000, 8.750),
    "EE02": (2.000, -2.000, 9.000, 0.000, 2.000, 11.000),
    "EE03": (4.127, -1.127, 6.746, 3.000, 4.127, 10.873),
    "EE04": (12.500, 1.000, 8.750, 1.000, 0.000, 8.750),
    "EE05": (3.056, -1.528, 10.416, 0.000, 1.528, 11.944),
    "EE06": (11.266, 0.747, 7.114, 3.000, 2.253, 9.367),
    "EE07": (4.000, 4.000, 7.000, 4.000, 0.000, 7.000),
    "EE08": (2.000, 4.000, 10.000, 5.000, 1.000, 11.000),
    "EE09": (4.000, 4.000, 4.000, 4.000, 0.000, 4.000),
}

PRESET_FAMILY = {
    "EE01": "jfet", "EE02": "jfet", "EE03": "jfet",
    "EE04": "dmos", "EE05": "dmos", "EE06": "dmos",
    "EE07": "emos", "EE08": "emos", "EE09": "emos",
}


class Lab06AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._pw = sync_playwright().start()
        cls.browser = cls._pw.chromium.launch(channel="msedge", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls._pw.stop()

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 1440, "height": 1100})
        self.external_requests: list[str] = []

        def block_external(route):
            url = route.request.url
            if url.startswith(("http://", "https://")):
                self.external_requests.append(url)
                route.abort()
            else:
                route.continue_()

        self.page.route("**/*", block_external)
        if not (ROOT / "index.html").exists():
            self.fail(f"App file not found: {ROOT / 'index.html'}")
        self.page.goto(APP_URI, wait_until="load")
        self.page.wait_for_selector("#statusCode")

    def tearDown(self):
        self.page.close()

    # ---------- helpers ----------
    def set_num(self, key: str, value: str | int | float):
        self.page.locator(f"#num-{key}").fill(str(value))

    def load_preset(self, code: str):
        self.page.locator(f'.preset-btn[data-code="{code}"]').click()

    def metric(self, key: str) -> str:
        return self.page.locator(f"#metric-{key}").inner_text().strip()

    def status(self) -> str:
        return self.page.locator("#statusCode").inner_text().strip()

    def assert_metric(self, key: str, expected: float):
        self.assertEqual(self.metric(key), f"{expected:.3f}", f"metric {key}")

    # ---------- coverage & calculations ----------
    def test_all_nine_presets_exist_and_calculate_correct_values(self):
        buttons = self.page.locator(".preset-btn")
        self.assertEqual(buttons.count(), 9)
        codes = self.page.locator(".preset-btn").evaluate_all(
            "els => els.map(e => e.dataset.code)"
        )
        self.assertEqual(sorted(codes), [f"EE0{i}" for i in range(1, 10)])

        for code, (idq, vgsq, vdsq, vg, vs, vd) in PRESET_RESULTS.items():
            with self.subTest(code=code):
                self.load_preset(code)
                self.assertEqual(self.status(), "MODEL_VALID")
                self.assertIn("is-valid", self.page.locator("#statusBanner").get_attribute("class"))
                self.assert_metric("ID", idq)
                self.assert_metric("VGS", vgsq)
                self.assert_metric("VDS", vdsq)
                self.assert_metric("VG", vg)
                self.assert_metric("VS", vs)
                self.assert_metric("VD", vd)
                self.assertEqual(
                    self.page.locator(f'.preset-btn[data-code="{code}"]').get_attribute("aria-pressed"),
                    "true",
                )
                self.assertIn(code, self.page.locator("#circuitBadge").inner_text())
                self.assertEqual(self.page.locator("#modePill").inner_text().strip(), code)

                # Q graph metadata must come from the same solved values
                tsvg = self.page.locator("#transferWrap svg")
                dsvg = self.page.locator("#drainWrap svg")
                self.assertAlmostEqual(float(tsvg.get_attribute("data-qx")), vgsq, places=3)
                self.assertAlmostEqual(float(tsvg.get_attribute("data-qy")), idq, places=3)
                self.assertAlmostEqual(float(dsvg.get_attribute("data-qx")), vdsq, places=3)
                self.assertAlmostEqual(float(dsvg.get_attribute("data-qy")), idq, places=3)

                # Visible Q dot in both graphs
                for wrap in ("#transferWrap", "#drainWrap"):
                    dot = self.page.locator(f"{wrap} svg .g-q-dot")
                    self.assertEqual(dot.count(), 1)
                    cx = float(dot.get_attribute("cx"))
                    cy = float(dot.get_attribute("cy"))
                    self.assertGreater(cx, 40.0)
                    self.assertLess(cx, 530.0)
                    self.assertGreater(cy, 15.0)
                    self.assertLess(cy, 335.0)

                # Step-by-step panel is populated
                self.assertGreaterEqual(self.page.locator("#stepsContent .step").count(), 5)
                self.assertEqual(self.page.locator("#inputAlert").is_hidden(), True)

    def test_initial_state_is_ee01_valid(self):
        self.assertEqual(self.status(), "MODEL_VALID")
        self.assertEqual(self.page.locator("#modePill").inner_text().strip(), "EE01")
        self.assert_metric("ID", 3.125)
        self.assert_metric("VGS", -1.500)
        self.assert_metric("VDS", 8.750)

    def test_sensitivity_changing_rs_updates_q_and_graphs(self):
        self.load_preset("EE03")
        self.assert_metric("ID", 4.127)
        old_qx = float(self.page.locator("#transferWrap svg").get_attribute("data-qx"))
        self.set_num("RS", "2")
        self.assertEqual(self.status(), "MODEL_VALID")
        self.assert_metric("ID", 2.404)
        self.assert_metric("VGS", -1.807)
        self.assert_metric("VDS", 7.789)
        self.assert_metric("VS", 4.807)
        self.assert_metric("VD", 12.596)
        new_qx = float(self.page.locator("#transferWrap svg").get_attribute("data-qx"))
        self.assertLess(new_qx, old_qx)
        self.assertEqual(self.page.locator("#modePill").inner_text().strip(), "CUSTOM")
        self.assertEqual(self.page.locator('.preset-btn[aria-pressed="true"]').count(), 0)

    def test_cutoff_case_ee07_vg_below_vt(self):
        self.load_preset("EE07")
        self.set_num("VG", "1.5")
        self.assertEqual(self.status(), "CUTOFF")
        self.assertIn("is-cutoff", self.page.locator("#statusBanner").get_attribute("class"))
        self.assert_metric("ID", 0.000)
        self.assert_metric("VGS", 1.500)
        self.assert_metric("VDS", 15.000)
        self.assert_metric("VG", 1.500)
        self.assert_metric("VD", 15.000)
        self.assert_metric("VS", 0.000)
        self.assertEqual(self.page.locator("#inputAlert").is_hidden(), True)

    def test_triode_warning_ee08_high_rd(self):
        self.load_preset("EE08")
        self.set_num("RD", "6.5")
        self.assertEqual(self.status(), "WARNING_TRIODE")
        self.assertIn("is-warning", self.page.locator("#statusBanner").get_attribute("class"))
        self.assert_metric("ID", 2.000)
        self.assert_metric("VGS", 4.000)
        self.assert_metric("VDS", 1.000)
        self.assertIn("Triode", self.page.locator("#statusTitle").inner_text())

    def test_forward_gate_warning_ee01(self):
        self.load_preset("EE01")
        self.set_num("VG", "0.5")
        self.set_num("RD", "0.5")
        self.assertEqual(self.status(), "WARNING_FORWARD_GATE")
        self.assertIn("is-warning", self.page.locator("#statusBanner").get_attribute("class"))
        self.assert_metric("ID", 10.125)
        self.assert_metric("VGS", 0.500)
        self.assert_metric("VDS", 9.938)
        self.assertIn("Forward", self.page.locator("#statusTitle").inner_text())

    # ---------- graph edge cases from the review ----------
    def test_low_vdd_ee02_plots_q_at_actual_negative_vds_not_zero(self):
        self.load_preset("EE02")
        self.set_num("VDD", "4")
        self.assertEqual(self.status(), "WARNING_TRIODE")
        self.assertIn("is-warning", self.page.locator("#statusBanner").get_attribute("class"))
        self.assert_metric("ID", 2.000)
        self.assert_metric("VDS", -2.000)
        dsvg = self.page.locator("#drainWrap svg")
        self.assertAlmostEqual(float(dsvg.get_attribute("data-qx")), -2.000, places=3)
        self.assertLess(float(dsvg.get_attribute("data-xmin")), -2.0)
        dot = dsvg.locator(".g-q-dot")
        zero = dsvg.locator('.g-zero[data-zero="vds"]')
        dot_cx = float(dot.get_attribute("cx"))
        zero_x = float(zero.get_attribute("x1"))
        self.assertLess(dot_cx, zero_x, "Q must sit left of VDS=0, at the real negative VDS")
        # Playwright inner_text() only supports HTMLElement; read SVG text content instead.
        self.assertIn("-2.00", dsvg.text_content())
        self.assertIn("VDS < 0", self.page.locator("#statusTitle").inner_text())

    def test_negative_vg_emos_cutoff_keeps_q_inside_transfer_plot(self):
        self.load_preset("EE07")
        self.set_num("VG", "-2")
        self.assertEqual(self.status(), "CUTOFF")
        self.assert_metric("VGS", -2.000)
        self.assert_metric("ID", 0.000)
        tsvg = self.page.locator("#transferWrap svg")
        self.assertLess(float(tsvg.get_attribute("data-xmin")), -2.0)
        self.assertAlmostEqual(float(tsvg.get_attribute("data-qx")), -2.000, places=3)
        dot = tsvg.locator(".g-q-dot")
        zero = tsvg.locator('.g-zero[data-zero="vgs"]')
        dot_cx = float(dot.get_attribute("cx"))
        zero_x = float(zero.get_attribute("x1"))
        self.assertLess(dot_cx, zero_x)
        self.assertGreater(dot_cx, 40.0, "Q dot must not be clipped off the left edge")
        bias = tsvg.locator(".g-bias")
        self.assertEqual(bias.count(), 1)
        self.assertLess(float(bias.get_attribute("data-x")), zero_x)

    def test_self_bias_rs_zero_draws_vertical_bias_line_without_nan(self):
        self.load_preset("EE02")
        self.set_num("RS", "0")
        self.set_num("RD", "0.5")
        self.assertEqual(self.status(), "MODEL_VALID")
        self.assert_metric("ID", 8.000)
        self.assert_metric("VGS", 0.000)
        self.assert_metric("VDS", 11.000)
        tsvg = self.page.locator("#transferWrap svg")
        bias = tsvg.locator(".g-bias")
        self.assertEqual(bias.count(), 1)
        d = bias.get_attribute("d") or ""
        self.assertNotIn("NaN", d)
        self.assertNotIn("Infinity", d)
        self.assertEqual(bias.get_attribute("data-bias-kind"), "vertical")
        self.assertEqual(tsvg.locator(".g-q-dot").count(), 1)

    # ---------- inputs, validation, preset labels ----------
    def test_blank_required_input_becomes_invalid_and_clears_stale_result(self):
        self.load_preset("EE01")
        self.set_num("RD", "")
        self.assertEqual(self.status(), "INVALID_INPUT")
        self.assertIn("is-invalid", self.page.locator("#statusBanner").get_attribute("class"))
        self.assertEqual(self.metric("ID"), "—")
        self.assertEqual(self.metric("VDS"), "—")
        self.assertTrue(self.page.locator("#inputAlert").is_visible())
        self.assertIn("RD", self.page.locator("#inputAlert").inner_text())
        self.assertTrue(self.page.locator('#paramControls .param[data-key="RD"]').get_attribute("class").find("is-invalid") >= 0)
        self.assertGreaterEqual(self.page.locator("#stepsContent .step.is-invalid").count(), 1)
        self.assertIn("RD", self.page.locator("#stepsContent").inner_text())
        self.assertEqual(self.page.locator("#transferWrap .plot-empty").count(), 1)
        self.assertEqual(self.page.locator("#drainWrap .plot-empty").count(), 1)

        # typing a valid value again restores the calculation immediately
        self.set_num("RD", "2")
        self.assertEqual(self.status(), "MODEL_VALID")
        self.assert_metric("ID", 3.125)
        self.assertTrue(self.page.locator("#inputAlert").is_hidden())

    def test_out_of_range_inputs_are_rejected_and_sliders_do_not_silently_disagree(self):
        self.load_preset("EE01")
        self.set_num("VDD", "100")
        self.assertEqual(self.status(), "INVALID_INPUT")
        self.assertEqual(self.metric("ID"), "—")
        self.assertIn("VDD", self.page.locator("#inputAlert").inner_text())
        # slider is visually clamped to its declared safe range (30) while input stays 100 and is flagged
        self.assertEqual(self.page.locator("#rng-VDD").input_value(), "30")
        self.assertIn("is-invalid", self.page.locator('#paramControls .param[data-key="VDD"]').get_attribute("class"))

        self.set_num("VDD", "0")
        self.assertEqual(self.status(), "INVALID_INPUT")
        self.assertIn("VDD", self.page.locator("#inputAlert").inner_text())

        self.set_num("VDD", "15")
        self.assertEqual(self.status(), "MODEL_VALID")
        self.assert_metric("ID", 3.125)

    def test_rg_is_validated_and_has_no_effect_on_dc_qpoint_when_changed(self):
        self.load_preset("EE02")
        base_id = self.metric("ID")
        base_vgs = self.metric("VGS")
        self.set_num("RG", "500")
        self.assertEqual(self.status(), "MODEL_VALID")
        self.assertEqual(self.metric("ID"), base_id)
        self.assertEqual(self.metric("VGS"), base_vgs)
        self.assertEqual(self.page.locator("#modePill").inner_text().strip(), "CUSTOM")
        self.assertIn("ไม่มีผลต่อ DC Q-point", self.page.locator("#tabLearn").inner_text())
        self.assertIn("ไม่มีผลต่อ DC Q-point", self.page.locator(".control-note").inner_text())

        self.set_num("RG", "-5")
        self.assertEqual(self.status(), "INVALID_INPUT")
        self.assertIn("RG", self.page.locator("#inputAlert").inner_text())
        self.assertEqual(self.metric("ID"), "—")
        self.assertIn("is-invalid", self.page.locator('#paramControls .param[data-key="RG"]').get_attribute("class"))

    def test_switching_family_does_not_keep_wrong_preset_highlight(self):
        self.load_preset("EE02")
        self.page.locator("#familySelect").select_option("emos")
        self.assertEqual(self.page.locator("#biasSelect").input_value(), "fixed")
        self.assertEqual(self.status(), "CUTOFF")
        self.assertEqual(self.page.locator("#modePill").inner_text().strip(), "CUSTOM")
        self.assertEqual(self.page.locator('.preset-btn[aria-pressed="true"]').count(), 0)
        self.assertIn("CUSTOM", self.page.locator("#circuitBadge").inner_text())

        self.load_preset("EE07")
        self.assertEqual(self.status(), "MODEL_VALID")
        self.assertEqual(self.page.locator("#modePill").inner_text().strip(), "EE07")
        self.assertEqual(
            self.page.locator('.preset-btn[data-code="EE07"]').get_attribute("aria-pressed"), "true"
        )

    def test_preset_combo_options_and_reset_follow_family(self):
        self.load_preset("EE03")
        self.page.locator("#familySelect").select_option("dmos")
        self.assertEqual(self.page.locator("#biasSelect").input_value(), "divider")
        self.assertEqual(self.page.locator("#modePill").inner_text().strip(), "CUSTOM")
        self.page.locator("#resetBtn").click()
        self.assertEqual(self.page.locator("#modePill").inner_text().strip(), "EE06")
        self.assertEqual(self.status(), "MODEL_VALID")
        self.assert_metric("ID", 11.266)

        # e-MOSFET has no self-bias option
        self.page.locator("#familySelect").select_option("emos")
        options = self.page.locator("#biasSelect option").evaluate_all("els => els.map(e => e.value)")
        self.assertEqual(options, ["fixed", "divider", "feedback"])

    def test_only_relevant_parameters_are_shown_for_each_topology(self):
        self.load_preset("EE01")
        for key in ("VDD", "VG", "RD", "RG", "IDSS", "VP"):
            self.assertTrue(self.page.locator(f'.param[data-key="{key}"]').is_visible(), key)
        for key in ("RS", "R1", "R2", "VT", "K"):
            self.assertTrue(self.page.locator(f'.param[data-key="{key}"]').is_hidden(), key)

        self.load_preset("EE08")
        for key in ("VDD", "RD", "RS", "R1", "R2", "VT", "K"):
            self.assertTrue(self.page.locator(f'.param[data-key="{key}"]').is_visible(), key)
        for key in ("VG", "RG", "IDSS", "VP"):
            self.assertTrue(self.page.locator(f'.param[data-key="{key}"]').is_hidden(), key)

    # ---------- UI, tabs, schematic, offline ----------
    def test_learning_tab_contains_answers_and_rg_explanation(self):
        self.page.locator("#tabBtnLearn").click()
        self.assertTrue(self.page.locator("#tabLearn").is_visible())
        self.assertTrue(self.page.locator("#tabSteps").is_hidden())
        self.assertEqual(self.page.locator("#tabBtnLearn").get_attribute("aria-selected"), "true")
        text = self.page.locator("#tabLearn").inner_text()
        self.assertIn("normally-off", text.lower())
        for phrase in (
            "Q-point",
            "Feedback",
            "Saturation",
            "ไม่มีผลต่อ DC Q-point",
        ):
            self.assertIn(phrase, text, phrase)
        self.page.locator("#tabBtnSteps").click()
        self.assertTrue(self.page.locator("#tabSteps").is_visible())
        self.assertTrue(self.page.locator("#tabLearn").is_hidden())

    def test_live_schematic_has_mosfet_body_arrow_and_fixed_vg_return(self):
        self.load_preset("EE01")
        svg = self.page.locator("#circuitWrap svg")
        self.assertEqual(svg.count(), 1)
        html = svg.inner_html()
        self.assertNotIn("NaN", html)
        self.assertNotIn("Infinity", html)
        self.assertEqual(svg.locator(".c-body-arrow").count(), 0)
        self.assertGreaterEqual(svg.locator(".c-vg-return").count(), 1)

        for code in ("EE04", "EE08", "EE09"):
            with self.subTest(code=code):
                self.load_preset(code)
                svg = self.page.locator("#circuitWrap svg")
                self.assertEqual(svg.locator(".c-body-arrow").count(), 1)
                self.assertNotIn("NaN", svg.inner_html())
                self.assertNotIn("Infinity", svg.inner_html())

        # all nine presets render a finite schematic
        for code in PRESET_RESULTS:
            self.load_preset(code)
            html = self.page.locator("#circuitWrap svg").inner_html()
            self.assertNotIn("NaN", html, code)
            self.assertNotIn("Infinity", html, code)

    def test_graph_axis_titles_use_tspan_and_stay_in_place(self):
        # Regression: HTML <sub> inside SVG <text> made the browser split the
        # <text> node, leaving the axis titles broken. SVG must use <tspan>.
        self.load_preset("EE09")
        for wrap, expected in (
            ("#transferWrap", ["VGS (V)", "ID (mA)"]),
            ("#drainWrap", ["VDS (V)", "ID (mA)"]),
        ):
            with self.subTest(wrap=wrap):
                svg = self.page.locator(f"{wrap} svg")
                self.assertEqual(svg.locator("sub").count(), 0)
                titles = svg.locator(".g-axis-title")
                self.assertEqual(titles.count(), 2)
                self.assertEqual(titles.all_text_contents(), expected)
                self.assertGreaterEqual(svg.locator(".g-axis-title tspan").count(), 2)

                meta = self.page.evaluate(
                    """(sel) => {
                        const svg = document.querySelector(sel + ' svg');
                        const sr = svg.getBoundingClientRect();
                        return Array.from(svg.querySelectorAll('.g-axis-title')).map((t) => {
                            const r = t.getBoundingClientRect();
                            const m = t.getScreenCTM();
                            return {
                                cx: (r.left + r.width / 2 - sr.left) / sr.width,
                                cy: (r.top + r.height / 2 - sr.top) / sr.height,
                                rotate: m ? Math.round(Math.atan2(m.b, m.a) * 180 / Math.PI) : 0,
                            };
                        });
                    }""",
                    wrap,
                )
                x_title, y_title = meta
                self.assertAlmostEqual(x_title["rotate"], 0, delta=1)
                self.assertGreater(x_title["cx"], 0.4)
                self.assertLess(x_title["cx"], 0.7)
                self.assertGreater(x_title["cy"], 0.85)
                self.assertEqual(y_title["rotate"], -90)
                self.assertLess(y_title["cx"], 0.1)
                self.assertGreater(y_title["cy"], 0.35)
                self.assertLess(y_title["cy"], 0.75)

    def test_app_is_self_contained_and_offline(self):
        self.assertEqual(self.external_requests, [])
        external_assets = self.page.evaluate(
            """() => Array.from(document.querySelectorAll('script[src], link[href], img[src]'))
                     .map(e => e.getAttribute('src') || e.getAttribute('href'))
                     .filter(Boolean)
                     .filter(u => /^https?:/i.test(u))"""
        )
        self.assertEqual(external_assets, [])
        radius = self.page.evaluate(
            "() => getComputedStyle(document.querySelector('.hero')).borderRadius"
        )
        self.assertNotIn(radius, ("", "0px"))
        self.assertEqual(self.status(), "MODEL_VALID")


if __name__ == "__main__":
    unittest.main(verbosity=2)
