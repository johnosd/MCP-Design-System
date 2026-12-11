"""Derivation rules (feature 005, US3) without a browser: formal language, variables, states and the base models."""
import re
import unittest

from website_downloader.design_system import base_components as base
from website_downloader.design_system import derive
from website_downloader.design_system.identity import contrast_ratio, parse_colour

LIME, DARK, WHITE, INK = "rgb(214, 248, 102)", "rgb(10, 12, 10)", "rgb(255, 255, 255)", "rgb(20, 20, 24)"


def identity(background=DARK, text="rgb(245, 245, 245)", accent=LIME, on_accent=DARK, reason="measured"):
    return {"background": background, "text": {"value": text}, "accent": {"value": accent}, "on_accent": {"value": on_accent},
            "surfaces": [], "semantic": {}, "accent_reason": reason, "accents": [{"colour": parse_colour(accent), "value": accent}] if reason == "measured" else []}


def token(role, value, evidence=("e1",)):
    return {"id": role.replace(".", "-"), "css_name": "--" + role.replace(".", "-"), "role": role, "value": value, "evidence_ids": list(evidence), "origin": "extracted"}


def node(**style):
    base_style = {"background-color": LIME, "color": DARK, "border-top-left-radius": "0px", "border-top-width": "0px", "padding-top": "14px", "padding-left": "28px",
                  "font-size": "18px", "font-weight": "400", "line-height": "28px", "text-transform": "none", "letter-spacing": "normal",
                  "font-family": "Georgia, serif"}
    return {"tag": "button", "rect": {"w": 120, "h": 48}, "tree": {"tag": "button", "attrs": {"type": "button"}, "style": {**base_style, **style}, "children": ["Comprar"]}}


def variant(family, ident, states=("default",), occurrences=3, **style):
    n = node(**style)
    return {"id": "v-" + family + str(len(style)), "label": family, "origin": "extracted", "rule": "visual_signature", "stage": ident["background"], "occurrences": occurrences,
            "states": [{"name": s, "origin": "extracted", "html": "<i></i>", "css": "", "image": None, "image_reason": None, "interactive": s == "default"} for s in states],
            "_node": n, "contexts": [], "selectors": [], "issue": None, "featured": True}


def family(name, *variants):
    return {"id": name, "label": name, "description": "", "base": True, "variants": list(variants), "more": []}


def lean_tokens(*extra):
    return [token("color.bg", DARK), token("color.text", "rgb(245, 245, 245)"), token("color.accent", LIME), token("color.on-accent", DARK), *extra]


def prepared(families, ident=None, lean=None):
    ident = ident or identity()
    evidence = {v["id"]: {"title": "x", "origin": "extracted", "limits": []} for f in families for v in f["variants"]}
    record, variables = derive.complete(families, ident, lean if lean is not None else lean_tokens(), evidence)
    return families, evidence, record, {n: v for n, v, _ in variables}


class LanguageTests(unittest.TestCase):
    def test_square_site_without_shadow_stays_square_and_flat(self):
        ident = identity()
        _, _, record, vars_ = prepared([family("button", variant("button", ident))], ident)
        self.assertEqual(vars_["--c-radius-control"], "0px")
        self.assertEqual(vars_["--c-radius-surface"], "0px")
        self.assertEqual(vars_["--c-edge-shadow"], "none")
        self.assertEqual(record["language"]["edge"], "border")

    def test_rounded_site_with_shadow_tokens_uses_them_for_surfaces(self):
        ident = identity()
        card = variant("card", ident, **{"border-top-left-radius": "16px", "box-shadow": "rgba(0, 0, 0, 0.2) 0px 4px 12px 0px", "background-color": "rgb(24, 28, 24)"})
        button = variant("button", ident, **{"border-top-left-radius": "8px"})
        lean = lean_tokens(token("shadow.sm", "rgba(0, 0, 0, 0.2) 0px 4px 12px 0px"), token("radius.sm", "8px"), token("radius.md", "16px"))
        _, _, record, vars_ = prepared([family("button", button), family("card", card)], ident, lean)
        self.assertEqual((vars_["--c-radius-control"], vars_["--c-radius-surface"]), ("8px", "16px"))
        self.assertEqual(record["language"]["edge"], "shadow")
        self.assertEqual(vars_["--c-edge-shadow"], "var(--shadow-sm)")
        self.assertEqual(vars_["--c-edge-border"], "none")

    def test_pill_controls_do_not_make_pill_cards(self):
        ident = identity()
        _, _, _, vars_ = prepared([family("button", variant("button", ident, **{"border-top-left-radius": "999px"}))], ident)
        self.assertEqual(vars_["--c-radius-control"], "999px")
        self.assertNotEqual(vars_["--c-radius-surface"], "999px")

    def test_density_and_emphasis_come_from_extracted_controls(self):
        ident = identity()
        button = variant("button", ident, **{"padding-top": "10px", "padding-left": "22px", "font-weight": "700", "text-transform": "uppercase"})
        _, _, _, vars_ = prepared([family("button", button)], ident)
        self.assertEqual((vars_["--c-pad-y"], vars_["--c-pad-x"]), ("10px", "22px"))
        self.assertEqual((vars_["--c-weight-ctl"], vars_["--c-transform"]), ("700", "uppercase"))

    def test_site_without_controls_or_tokens_still_gets_a_plain_language(self):
        families, _, record, vars_ = prepared([], identity(), [])
        self.assertEqual(vars_["--c-radius-control"], "0px")
        self.assertEqual(vars_["--c-duration"], "0s", "No transition evidence means no transition")
        self.assertEqual(record["language"]["rules"]["corner_control"], "no_radius_evidence")
        self.assertLessEqual(set(base.ORDER), {f["id"] for f in families})

    def test_motion_comes_from_the_fastest_duration_token(self):
        lean = lean_tokens(token("duration.1", "150ms"), token("duration.2", "0.4s"), token("ease.1", "ease-out"))
        _, _, _, vars_ = prepared([], identity(), lean)
        self.assertEqual((vars_["--c-duration"], vars_["--c-ease"]), ("var(--duration-1)", "var(--ease-1)"))


class ContrastTests(unittest.TestCase):
    def resolved(self, vars_, lean):
        tokens = {t["css_name"]: t["value"] for t in lean}
        def value(name):
            raw = vars_[name]
            match = re.fullmatch(r"var\((--[a-z0-9-]+)\)", raw)
            return parse_colour(tokens.get(match[1]) if match else raw)
        return value

    def check(self, ident, lean):
        _, _, _, vars_ = prepared([], ident, lean)
        value = self.resolved(vars_, lean)
        bg, surface = value("--c-bg"), value("--c-surface")
        panel = derive.mix(value("--c-text"), bg, .05)  # the catalog draws its own text on the alternate bands too
        for name in ("--c-text", "--c-muted", "--c-accent-text"):
            for backdrop in (bg, surface, panel):
                self.assertGreaterEqual(contrast_ratio(value(name), backdrop), 4.5, (name, vars_[name]))
        self.assertGreaterEqual(contrast_ratio(value("--c-danger-text"), bg), 4.5)
        self.assertGreaterEqual(contrast_ratio(value("--c-focus"), bg), 3)
        self.assertGreaterEqual(contrast_ratio(value("--c-line-strong"), bg), 3)
        accent = value("--c-accent")
        if contrast_ratio(value("--c-on-accent"), accent) >= 4.5:
            for name in ("--c-accent-hover", "--c-accent-active"):
                self.assertGreaterEqual(contrast_ratio(value("--c-on-accent"), value(name)), 4.5, name)

    def test_dark_site(self):
        self.check(identity(), lean_tokens())

    def test_light_site(self):
        ident = identity(WHITE, INK, "rgb(0, 82, 204)", WHITE)
        self.check(ident, [token("color.bg", WHITE), token("color.text", INK), token("color.accent", "rgb(0, 82, 204)"), token("color.on-accent", WHITE)])

    def test_bright_accent_on_white_reads_on_the_catalog_bands(self):
        """FR-027: the section labels use the accent as text, also on the alternate (slightly darker) band."""
        ident = identity(WHITE, "rgb(5, 5, 5)", "rgb(19, 168, 255)", "rgb(55, 65, 81)")
        ident["surfaces"] = [{"value": "rgb(240, 253, 244)"}]  # lighter than the band: only the band fails
        self.check(ident, [token("color.bg", WHITE), token("color.text", "rgb(5, 5, 5)"), token("color.accent", "rgb(19, 168, 255)"),
                           token("color.surface", "rgb(240, 253, 244)"), token("color.on-accent", "rgb(55, 65, 81)")])

    def test_neutral_page_without_a_colour_accent(self):
        ident = identity(WHITE, INK, INK, WHITE, reason="neutral")
        self.check(ident, [token("color.bg", WHITE), token("color.text", INK), token("color.accent", INK), token("color.on-accent", WHITE)])

    def test_mid_tone_text_still_gets_a_readable_muted_colour(self):
        ident = identity("rgb(240, 240, 240)", "rgb(90, 90, 90)", "rgb(200, 30, 30)", WHITE)
        self.check(ident, [token("color.bg", "rgb(240, 240, 240)"), token("color.text", "rgb(90, 90, 90)")])

    def test_shift_goes_the_way_that_keeps_contrast(self):
        light_text, dark_bg = parse_colour("rgb(255, 255, 255)"), parse_colour("rgb(30, 60, 160)")
        moved = derive.shift(dark_bg, derive.HOVER_SHIFT, light_text)
        self.assertGreaterEqual(contrast_ratio(light_text, moved), contrast_ratio(light_text, dark_bg))


class StatesAndPrecedenceTests(unittest.TestCase):
    def test_extracted_states_stay_and_missing_ones_are_derived_after_them(self):
        ident = identity()
        button = variant("button", ident, states=("default", "hover"))
        families, evidence, _, _ = prepared([family("button", button)], ident)
        states = {s["name"]: s for s in families[0]["variants"][0]["states"]}
        self.assertEqual(list(states)[:2], ["default", "hover"])
        self.assertEqual(states["hover"]["origin"], "extracted")
        self.assertEqual({n for n, s in states.items() if s["origin"] == "derived"}, {"active", "focus", "disabled"})
        self.assertEqual(len(states), 5, "default + hover from the capture, three derived; none created twice")
        self.assertTrue(evidence[button["id"]]["derived_states"])
        self.assertTrue(evidence[button["id"]]["evidence_ids"])

    def test_derived_states_follow_the_rules(self):
        ident = identity()
        families, _, _, _ = prepared([family("button", variant("button", ident))], ident)
        states = {s["name"]: s for s in families[0]["variants"][0]["states"]}
        self.assertIn("background-color:" + "rgb(", states["hover"]["css"])
        self.assertNotIn(LIME, states["hover"]["css"].split(".e0{")[1].split("}")[0], "Hover moves the fill")
        self.assertRegex(states["focus"]["css"], r"outline:2px solid rgb")
        self.assertIn("opacity:.45", states["disabled"]["css"])
        self.assertIn("pointer-events:none", states["disabled"]["css"])
        self.assertIn(" disabled", states["disabled"]["html"])

    def test_derived_states_reach_aa_even_when_the_extracted_control_does_not(self):
        """FR-027/SC-012: a state we create never inherits a contrast failure of the site's own control."""
        def painted(css):
            props = {}
            for block in re.findall(r"\.e0\{([^}]*)\}", css):
                props.update(dict(p.split(":", 1) for p in block.split(";") if ":" in p))
            return props

        for fill, text in (("rgb(120, 160, 130)", WHITE), ("rgb(240, 200, 60)", WHITE), ("rgb(30, 30, 30)", "rgb(90, 90, 90)")):
            with self.subTest(fill=fill, text=text):
                ident = identity()
                button = variant("button", ident, **{"background-color": fill, "color": text})
                families, _, _, _ = prepared([family("button", button)], ident)
                self.assertLess(contrast_ratio(parse_colour(text), parse_colour(fill)), 4.5, "the extracted control is the failing one")
                states = {s["name"]: s for s in families[0]["variants"][0]["states"]}
                for name in ("hover", "active", "focus"):
                    props = painted(states[name]["css"])
                    props.setdefault("background-color", fill)  # focus draws a ring and leaves the fill alone
                    ratio = contrast_ratio(parse_colour(props["color"]), parse_colour(props["background-color"]))
                    self.assertGreaterEqual(ratio, 4.5, "%s on %s" % (name, fill))
                self.assertEqual(painted(states["default"]["css"]).get("color", text), text, "the extracted state stays faithful")

    def test_a_link_with_its_own_fill_is_judged_on_that_fill_and_a_plain_link_on_the_page(self):
        def painted(css):
            props = {}
            for block in re.findall(r"\.e0\{([^}]*)\}", css):
                props.update(dict(p.split(":", 1) for p in block.split(";") if ":" in p))
            return props

        ident = identity(WHITE, "rgb(5, 5, 5)", "rgb(8, 120, 255)", WHITE)
        filled = variant("link", ident, **{"background-color": "rgb(8, 120, 255)", "color": WHITE})
        plain = variant("link", ident, **{"background-color": "rgba(0, 0, 0, 0)", "color": "rgb(0, 90, 200)"})
        plain["id"] = "v-plain"
        families, _, _, _ = prepared([family("link", filled, plain)], ident)
        links = next(f for f in families if f["id"] == "link")
        by_id = {v["id"]: {s["name"]: s for s in v["states"]} for v in links["variants"] if v["origin"] == "extracted"}
        hover = painted(by_id[filled["id"]]["hover"]["css"])
        self.assertGreaterEqual(contrast_ratio(parse_colour(hover["color"]), parse_colour(hover["background-color"])), 4.5)
        self.assertNotEqual(hover["background-color"], "rgb(8, 120, 255)", "the fill moves on hover")
        text_only = painted(by_id["v-plain"]["hover"]["css"])
        self.assertEqual(text_only["background-color"], "rgba(0, 0, 0, 0)", "a plain link keeps no fill; only its text is adjusted")
        self.assertGreaterEqual(contrast_ratio(parse_colour(text_only["color"]), parse_colour(WHITE)), 4.5)

    def test_only_missing_button_hierarchies_are_added(self):
        ident = identity()
        families, _, _, _ = prepared([family("button", variant("button", ident))], ident)
        variants = families[0]["variants"]
        self.assertEqual([v["origin"] for v in variants], ["extracted", "derived", "derived", "derived"])
        self.assertEqual({v["rule"] for v in variants[1:]}, {"base_button_secondary", "base_button_outline", "base_button_ghost"})
        self.assertNotIn("primary", {v["rule"].rsplit("_", 1)[-1] for v in variants[1:]})

    def test_other_extracted_families_are_never_completed_with_new_variants(self):
        ident = identity()
        card = variant("card", ident, **{"border-top-left-radius": "16px"})
        families, _, _, _ = prepared([family("card", card)], ident)
        cards = next(f for f in families if f["id"] == "card")
        self.assertEqual([v["origin"] for v in cards["variants"]], ["extracted"])

    def test_every_base_family_is_present_and_derived_ones_carry_rule_and_evidence(self):
        families, evidence, _, _ = prepared([], identity(), lean_tokens())
        self.assertEqual({f["id"] for f in families}, set(base.ORDER))
        for fam in families:
            for v in fam["variants"]:
                self.assertEqual(v["origin"], "derived")
                self.assertTrue(v["rule"].startswith("base_"))
                self.assertTrue(evidence[v["id"]]["evidence_ids"], v["id"])
                self.assertEqual(evidence[v["id"]]["rule"], v["rule"])
                self.assertTrue(all(s["origin"] == "derived" for s in v["states"]))
        ids = [v["id"] for f in families for v in f["variants"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_same_input_gives_the_same_model(self):
        first = prepared([family("button", variant("button", identity()))])[0]
        second = prepared([family("button", variant("button", identity()))])[0]
        self.assertEqual(first, second)


class ModelsHaveNoVisualLiteralsTests(unittest.TestCase):
    def test_css_uses_variables_for_colour_font_radius_and_shadow(self):
        for name, css in base.FAMILY_CSS.items():
            self.assertIsNone(base.LITERAL.search(css), name)
            for prop, value in re.findall(r"(font-family|border-radius|box-shadow)\s*:\s*([^;}]+)", css):
                ok = value.startswith(("var(", "inherit")) or value in ("50%", "none", "0")
                self.assertTrue(ok, (name, prop, value))
            self.assertNotRegex(css, r"(?<![\w-])(?:red|blue|green|black|white|gray|grey|orange|yellow)(?![\w-])")

    def test_markup_has_no_style_attribute_or_literal(self):
        for name, build in base.MODELS.items():
            for spec in build():
                for state in spec["states"]:
                    self.assertNotIn("style=", state["html"], (name, state["name"]))
                    self.assertIsNone(base.LITERAL.search(state["html"]), (name, state["name"]))
                    self.assertIn("data-ds-root", state["html"])

    def test_texts_do_not_invent_prices_people_or_metrics(self):
        text = " ".join(state["html"] for build in base.MODELS.values() for spec in build() for state in spec["states"])
        self.assertIsNone(re.search(r"R\$|\$\s?\d|\d+\s?%|\d{2,}", re.sub(r"<[^>]+>", " ", text)))

    def test_frozen_states_with_controls_take_no_focus_or_clicks(self):
        controls = re.compile(r"<(?:button|input|select|textarea)\b|role=\"tab\"")
        checked = 0
        for name, build in base.MODELS.items():
            for spec in build():
                for state in spec["states"]:
                    if state["interactive"]:
                        self.assertNotIn(" inert", state["html"], (name, state["name"]))
                    elif controls.search(state["html"]):
                        checked += 1
                        self.assertIn(" inert", state["html"], (name, spec["key"], state["name"]))
        self.assertGreater(checked, 10)


if __name__ == "__main__":
    unittest.main()
