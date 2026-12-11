"""Families, variants and sample markup as pure functions of nodes."""
import itertools
import unittest

from website_downloader.design_system import families as F

IDENTITY = {"background": "rgb(10, 12, 10)", "surfaces": [], "accent_reason": "measured",
            "accents": [{"colour": (214 / 255, 248 / 255, 102 / 255, 1.0), "value": "rgb(214, 248, 102)"}]}


def node(family="button", text="Ação", *, bg="rgba(0, 0, 0, 0)", color="rgb(245, 245, 245)", border="0px", radius="999px", size="16px", height=48,
         cls=None, context="p/desktop/initial/main", mode="desktop", tag="button", extra=None, states=None, children=None):
    style = {"color": color, "font-size": size, "font-family": "Arial", "font-weight": "600", "border-top-left-radius": radius}
    if bg != "rgba(0, 0, 0, 0)":
        style["background-color"] = bg
    if border != "0px":
        style.update({"border-top-width": border, "border-top-color": "rgb(245, 245, 245)", "border-top-style": "solid"})
    style.update(extra or {})
    return {"index": 0, "family": family, "tag": tag, "role": None, "region": "content", "rect": {"w": 120, "h": height}, "stage": None,
            "selector": "html > body > " + (cls or tag), "interactive": True, "repeats": 1, "issue": None, "elements": 1,
            "tree": {"tag": tag, "attrs": {}, "style": style, "children": children if children is not None else [text]},
            "states": states or {}, "context": {"context_id": context, "mode": mode}}


LIME = "rgb(214, 248, 102)"


class VariantTests(unittest.TestCase):
    def build(self, nodes):
        return F.build_families(nodes, IDENTITY)

    def test_same_look_with_different_classes_and_texts_is_one_variant(self):
        rows = self.build([node(bg=LIME, color="rgb(10, 12, 10)", cls="a", text="Começar"), node(bg=LIME, color="rgb(10, 12, 10)", cls="b", text="Criar conta")])
        (family,) = rows
        self.assertEqual(len(family["variants"]), 1)
        self.assertEqual(family["variants"][0]["occurrences"], 2)
        self.assertEqual(family["variants"][0]["label"], "Botão")

    def test_names_are_plain_unique_and_hierarchy_ordered_whatever_the_input_order(self):
        nodes = [node(bg=LIME, color="rgb(10, 12, 10)"), node(border="1px"), node(), node(bg="rgb(40, 40, 40)", radius="4px"),
                 node(bg=LIME, color="rgb(10, 12, 10)", size="24px", height=72)]
        expected = None
        for order in itertools.islice(itertools.permutations(nodes), 24):
            labels = [v["label"] for v in self.build(list(order))[0]["variants"]]
            expected = expected or labels
            self.assertEqual(labels, expected)
        self.assertEqual(len(set(expected)), len(expected), expected)
        self.assertEqual(expected[0].split()[1], "Primário")
        self.assertFalse(any("nth" in label or "." in label for label in expected))

    def test_desktop_and_mobile_of_one_signature_are_one_variant_with_the_desktop_exemplar(self):
        rows = self.build([node(text="Mobile", mode="mobile", context="p/mobile/initial/main"), node(text="Desktop")])
        (variant,) = rows[0]["variants"]
        self.assertIn("Desktop", variant["states"][0]["html"])
        self.assertEqual(sorted(variant["contexts"]), ["p/desktop/initial/main", "p/mobile/initial/main"])

    def test_states_are_extracted_only_when_the_page_declares_them(self):
        hover = {"hover": {0: {"background-color": "rgb(1, 2, 3)"}}, "active": {0: {"background-color": "rgb(1, 2, 3)"}}}
        (family,) = self.build([node(states=hover)])
        states = {s["name"]: s for s in family["variants"][0]["states"]}
        self.assertEqual(list(states), ["default", "hover"], "active identical to hover adds nothing")
        self.assertIn("background-color:rgb(1, 2, 3)", states["hover"]["css"])
        self.assertIn(".e0:hover{background-color:rgb(1, 2, 3)}", states["default"]["css"])
        self.assertTrue(all(s["origin"] == "extracted" for s in states.values()))

    def test_text_that_cannot_be_read_on_the_measured_stage_moves_to_a_readable_surface(self):
        identity = {**IDENTITY, "background": "rgb(10, 12, 10)", "surfaces": [{"value": "rgb(250, 250, 250)"}]}
        light_text = node(color="rgb(245, 245, 245)")
        light_text["stage"] = "rgb(255, 255, 255)"
        self.assertEqual(F.choose_stage(light_text, identity), "rgb(10, 12, 10)")
        light_text["stage"] = "rgb(30, 30, 30)"
        self.assertEqual(F.choose_stage(light_text, identity), "rgb(30, 30, 30)")


class SampleMarkupTests(unittest.TestCase):
    def test_unsafe_content_never_reaches_the_sample(self):
        tree = {"tag": "div", "attrs": {"onclick": "x()", "role": "button", "src": "https://remote.invalid/a.png"}, "style": {
            "background-image": "url(https://remote.invalid/x.png)", "color": "red;}body{display:none", "padding-top": "4px"}, "children": [
            {"tag": "img", "attrs": {"src": "https://remote.invalid/a.png", "alt": "x"}, "style": {}, "children": []},
            {"tag": "script", "attrs": {}, "style": {}, "children": ["alert(1)"]}, "<b>texto</b>",
            {"tag": "svg", "svg": '<svg viewBox="0 0 1 1" onload="x()"><script>x()</script><use href="https://a"/><path d="M0 0" style="fill:url(#a)"/></svg>', "style": {}, "attrs": {}, "children": []}]}
        html, css = F.render_tree(tree)
        joined = html + css
        for forbidden in ("onclick", "remote.invalid", "url(", "alert", "<script", "onload", "<use", "display:none", "<b>"):
            self.assertNotIn(forbidden, joined)
        self.assertIn("&lt;b&gt;texto", html)
        self.assertIn("<path", html)
        self.assertIn("padding-top:4px", css)

    def test_output_is_identical_for_the_same_tree_and_positional(self):
        tree = {"tag": "article", "attrs": {}, "style": {"padding-top": "8px", "color": "red"}, "children": [
            {"tag": "h3", "attrs": {}, "style": {"font-size": "20px"}, "children": ["A"]}, "texto"]}
        first = F.render_tree(tree, overrides={"1": {"color": "blue"}}, interactive=True)
        self.assertEqual(first, F.render_tree(tree, overrides={"1": {"color": "blue"}}, interactive=True))
        self.assertIn('class="e0"', first[0])
        self.assertIn('tabindex="0"', first[0])
        self.assertIn(".e1{color:blue;font-size:20px}", first[1])


REST = {"color": "rgb(255, 255, 255)", "background-color": "rgb(0, 170, 119)", "opacity": "1", "outline": "rgb(16, 16, 16) none 0px"}


def evidence(*, hover=None, focus=None, association="verified"):
    """Component evidence in the shape the capture of feature 004 writes (probed from a real capture): one instance, one context per action."""
    def obs(state, props, assoc=association):
        return {"context_id": "p0001/desktop/%s/main" % state, "node_ref": "n7", "association": assoc, "properties": {**REST, **props}}
    observations = [obs("initial", {}, "verified")]
    actions = []
    for number, (kind, props) in enumerate((("hover", hover), ("focus", focus)), 1):
        if props is not None:
            state = "s%04d" % number
            observations.append(obs(state, props))
            actions.append({"id": state, "type": kind, "element_ref": "n7", "frame_ref": "main", "state_id": state, "context_id": "p0001/desktop/%s/main" % state})
    return {"instances": [{"id": "i1", "observations": observations}], "actions": actions}


class CapturedStateTests(unittest.TestCase):
    """T026 / FR-016: states the capture itself produced come first, then those declared in the local CSS."""
    def index(self, **kwargs):
        return F.captured_state_index(evidence(**kwargs)).get(("p0001/desktop/initial/main", "n7"), {})

    def test_hover_and_focus_are_the_difference_to_the_initial_observation(self):
        found = self.index(hover={"background-color": "rgb(0, 102, 68)", "color": "rgb(255, 255, 238)"}, focus={"outline": "rgb(0, 0, 0) solid 2px"})
        self.assertEqual(found["hover"], {"0": {"background-color": "rgb(0, 102, 68)", "color": "rgb(255, 255, 238)"}})
        self.assertEqual(found["focus"], {"0": {"outline": "rgb(0, 0, 0) solid 2px"}})

    def test_browser_focus_ring_unchanged_values_and_other_properties_are_not_states(self):
        self.assertEqual(self.index(hover={"opacity": "1", "width": "300px"}, focus={"outline": "rgb(16, 16, 16) auto 1px"}), {})

    def test_an_observation_not_verified_as_the_same_element_is_ignored(self):
        self.assertEqual(self.index(hover={"background-color": "rgb(1, 2, 3)"}, association="context_only"), {})

    def test_a_click_is_not_a_css_state(self):
        data = evidence(hover={"background-color": "rgb(1, 2, 3)"})
        data["actions"][0]["type"] = "click"
        self.assertEqual(F.captured_state_index(data), {})

    def test_hostile_values_never_become_declarations_and_bad_input_is_harmless(self):
        self.assertEqual(self.index(hover={"background-color": "red;}body{display:none", "color": "url(https://x.invalid/a)"}), {})
        for bad in (None, [], {"instances": "x", "actions": 3}, {"instances": [{"id": "i", "observations": [None]}], "actions": [{}]}):
            try:
                F.captured_state_index(bad)
            except Exception as error:  # noqa: BLE001
                self.fail("evidence is untrusted data: %r raised %r" % (bad, error))

    def test_captured_wins_over_declared_and_each_state_says_where_it_came_from(self):
        declared = {"hover": {"0": {"background-color": "rgb(9, 9, 9)"}}, "focus": {"0": {"outline": "rgb(1, 1, 1) solid 3px"}}}
        n = node(bg="rgb(0, 170, 119)", states=declared)
        n["captured_states"] = {"hover": {"0": {"background-color": "rgb(0, 102, 68)"}}}
        states, basis = F.states_with_basis(n)
        self.assertEqual(states["hover"], {"0": {"background-color": "rgb(0, 102, 68)"}})
        self.assertEqual(basis, {"hover": "captured", "focus": "declared"})
        (family,) = F.build_families([n], IDENTITY)
        shown = {s["name"]: s.get("basis") for s in family["variants"][0]["states"]}
        self.assertEqual(shown, {"default": None, "hover": "captured", "focus": "declared"})
        self.assertIn("rgb(0, 102, 68)", family["variants"][0]["states"][1]["css"])

    def test_nodes_without_any_state_are_unchanged(self):
        (family,) = F.build_families([node()], IDENTITY)
        self.assertEqual([s["name"] for s in family["variants"][0]["states"]], ["default"])


if __name__ == "__main__":
    unittest.main()
