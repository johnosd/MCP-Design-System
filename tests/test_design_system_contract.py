"""Five locked public contracts for feature 002. No real-browser proof here."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import tinycss2
from website_downloader.design_system.api import GenerationOptions, generate_design_system
from website_downloader.design_system.publication import DesignSystemPublisher, SiteBusyError
from design_system_fixtures import (
    RED, BLUE, FixtureInspector, FixtureValidator, InterruptInstall, SimulatedCrash,
    make_modern, make_legacy, make_package, tree_hashes,
)


class DesignSystemContract(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name)
        self.output=self.root/"design-system"/"original"
        self.cache=self.root/"cache"

    def generate(self,source,site_url=None):
        with patch("socket.socket.connect",side_effect=AssertionError("No network in contract")):
            return generate_design_system(GenerationOptions(source,site_url=site_url),
                output_root=self.output,cache_dir=self.cache,
                inspector=FixtureInspector(),validator=FixtureValidator())

    def report(self,result):
        return json.loads(result.report_path.read_text(encoding="utf-8"))

    def test_us1_us2_catalog_tokens_and_evidence_without_network(self):
        # US1/AC1-4, US2/AC1; FR-003,006..014,031,034; SC-001..003/010.
        source=make_modern(self.root)
        before=tree_hashes(source)
        result=self.generate(source)
        self.assertIn(result.status,("complete","partial"))
        self.assertEqual(result.site_key,"design.example")
        catalog=(result.output_dir/"design-system.html").read_text(encoding="utf-8")
        self.assertIn("Source hero A",catalog)
        self.assertIn("CTA A",catalog)
        report=self.report(result)
        self.assertEqual(report["acceptance"]["status"],"pending")
        evidence={item["id"]:item for item in report["evidence"]}
        tokens=json.loads((result.output_dir/"tokens.json").read_text(encoding="utf-8"))["tokens"]
        self.assertTrue(tokens)
        self.assertTrue(any(t["value"]==RED and t["kind"]=="observed" for t in tokens))
        declarations={}
        for rule in tinycss2.parse_stylesheet((result.output_dir/"tokens.css").read_text(encoding="utf-8")):
            if rule.type=="qualified-rule":
                for decl in tinycss2.parse_blocks_contents(rule.content):
                    if decl.type=="declaration":
                        declarations[decl.name]=tinycss2.serialize(decl.value).strip()
        for token in tokens:
            self.assertEqual(declarations[token["css_name"]],token["value"])
            self.assertTrue(token["evidence_ids"])
            for eid in token["evidence_ids"]:
                self.assertIn(eid,evidence)
                self.assertTrue((source/evidence[eid]["source_path"]).is_file())
        self.assertTrue(all(t["kind"]!="observed" for t in tokens if "#abcdef" in t["value"]))
        again=self.generate(source)
        self.assertEqual(tokens,json.loads((again.output_dir/"tokens.json").read_text(encoding="utf-8"))["tokens"])
        self.assertEqual(before,tree_hashes(source))

    def test_us2_exports_are_portable_and_contexts_not_flattened(self):
        # US2/AC2-3, US3/AC1-4; FR-015..020; SC-004/005.
        source=make_modern(self.root)
        result=self.generate(source)
        report=self.report(result)
        tokens=json.loads((result.output_dir/"tokens.json").read_text(encoding="utf-8"))["tokens"]
        observed={t["value"] for t in tokens if t["kind"]=="observed"}
        self.assertTrue({RED,BLUE}.issubset(observed))
        samples=[s for s in report["components"] if s["selector"]=="#cta"]
        self.assertTrue(samples)
        contexts={(s["context"]["mode"],s["context"]["state_id"]) for s in samples}
        self.assertEqual(contexts,{("desktop","initial"),("desktop","s0001"),("mobile","initial"),("mobile","s0001")})
        moved=self.root/"moved"
        shutil.copytree(result.output_dir,moved)
        shutil.rmtree(source)  # This test-owned fixture only.
        for sample in samples:
            path=moved/sample["html_path"]
            self.assertTrue(path.is_file())
            self.assertTrue((moved/sample["css_path"]).is_file())
            soup=BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
            self.assertIsNone(soup.find("script"))
            self.assertFalse(soup.select("[onclick],[onsubmit],form[action]"))
            for el in soup.find_all(True):
                for attr in ("href","src","poster"):
                    value=el.get(attr)
                    if value and not value.startswith(("#","data:")):
                        self.assertFalse(urlsplit(value).scheme,value)
                        self.assertTrue((path.parent/value.split("#")[0]).resolve().is_file(),value)

    def test_us6_same_site_replaces_current_preserving_unowned(self):
        # US6/AC1-2/4-5; FR-026/028/029; SC-006/007; Constitution II.
        a=make_modern(self.root,"A",origin="https://www.design.example/a")
        b=make_modern(self.root,"B",origin="http://design.example/b")
        self.output.mkdir(parents=True)
        target=self.output/"design.example";target.mkdir()
        (target/"index.html").write_bytes(b"original reference")
        (target/"assets").mkdir();(target/"assets"/"keep.css").write_bytes(b"unrelated")
        before={str(p):tree_hashes(p) for p in (a,b)}
        first=self.generate(a);old_report=self.report(first)
        removed=[x["html_path"] for x in old_report["components"] if x["selector"]=="#offer"]
        self.assertTrue(removed)
        second=self.generate(b)
        self.assertEqual(first.output_dir,second.output_dir)
        self.assertEqual(second.output_dir,target)
        self.assertEqual([p.name for p in self.output.iterdir() if p.is_dir()],["design.example"])
        self.assertIn("CTA B",(target/"design-system.html").read_text(encoding="utf-8"))
        self.assertFalse(any(x["selector"]=="#offer" for x in self.report(second)["components"]))
        self.assertTrue(all(not (target/path).exists() for path in removed))
        self.assertEqual((target/"index.html").read_bytes(),b"original reference")
        self.assertEqual((target/"assets"/"keep.css").read_bytes(),b"unrelated")
        self.assertEqual(before,{str(p):tree_hashes(p) for p in (a,b)})

    def test_us6_recovers_interrupted_swap_and_rejects_reentry(self):
        # US6/AC3/6; FR-027/030; SC-007; expensive Windows publication failure.
        publisher=DesignSystemPublisher(self.output,self.cache)
        a,files_a=make_package(self.root,"A")
        with publisher.transaction("design.example") as tx:
            target=tx.publish(a,generated_files=files_a)
        before=tree_hashes(target)
        b,files_b=make_package(self.root,"B")
        interruption=InterruptInstall(target)
        interrupted=DesignSystemPublisher(self.output,self.cache,replace=interruption)
        with self.assertRaises(SimulatedCrash):
            with interrupted.transaction("design.example") as tx:
                tx.publish(b,generated_files=files_b)
        self.assertTrue(interruption.triggered,"Contract must reach the actual install boundary")
        recovered=DesignSystemPublisher(self.output,self.cache)
        recovered.recover("design.example")
        self.assertEqual(tree_hashes(target),before)
        with recovered.transaction("design.example"):
            with self.assertRaises(SiteBusyError):
                with DesignSystemPublisher(self.output,self.cache).transaction("design.example"):
                    self.fail("Concurrent generation entered")
        with recovered.transaction("design.example") as tx:
            tx.publish(b,generated_files=files_b)
        self.assertIn("B",(target/"design-system.html").read_text(encoding="utf-8"))

    def test_us4_legacy_partial_and_empty_keeps_previous(self):
        # US4/AC1-4, US6/AC3; FR-021..023/027; SC-008; no fake original observations.
        legacy=make_legacy(self.root)
        result=self.generate(legacy,site_url="https://design.example")
        self.assertEqual(result.status,"partial")
        report=self.report(result)
        self.assertTrue(report["issues"])
        self.assertFalse(any(e["kind"]=="observed" for e in report["evidence"]))
        before=tree_hashes(result.output_dir)
        empty=self.root/"sites"/"empty";empty.mkdir()
        failed=self.generate(empty,site_url="https://design.example")
        self.assertEqual(failed.status,"error")
        self.assertIsNone(failed.output_dir)
        self.assertTrue(failed.report_path.is_file())
        self.assertFalse(failed.report_path.is_relative_to(self.output))
        self.assertEqual(tree_hashes(result.output_dir),before)
