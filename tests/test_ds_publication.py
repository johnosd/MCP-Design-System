import json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from website_downloader.design_system.publication import DesignSystemPublisher
from design_system_fixtures import make_package,tree_hashes

class PublicationTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
        self.output=self.root/"out";self.cache=self.root/"cache"
        self.publisher=DesignSystemPublisher(self.output,self.cache)
        self.a,self.afiles=make_package(self.root,"A")
        with self.publisher.transaction("design.example") as tx:self.target=tx.publish(self.a,generated_files=self.afiles)
    def test_process_lock(self):
        code="from website_downloader.design_system.publication import *;from pathlib import Path;import sys\np=DesignSystemPublisher(Path(sys.argv[1]),Path(sys.argv[2]))\ntry:\n with p.transaction('design.example'):pass\nexcept SiteBusyError:sys.exit(23)"
        with self.publisher.transaction("design.example"):
            p=subprocess.run([sys.executable,"-c",code,str(self.output),str(self.cache)],capture_output=True)
        self.assertEqual(p.returncode,23,p.stderr)
    def test_real_process_death_after_move(self):
        before=tree_hashes(self.target);b,files=make_package(self.root,"B")
        code="""from website_downloader.design_system.publication import *
from pathlib import Path
import sys,os
root=Path(sys.argv[1]);target=root/'out/design.example'
def replace(src,dest):
 if Path(dest)==target:os._exit(19)
 return os.replace(src,dest)
p=DesignSystemPublisher(root/'out',root/'cache',replace=replace)
with p.transaction('design.example') as tx:
 tx.publish(root/'package-B',generated_files=('design-system.html','tokens.css','tokens.json','generation-report.json'))
"""
        p=subprocess.run([sys.executable,"-c",code,str(self.root)],capture_output=True)
        self.assertEqual(p.returncode,19,p.stderr)
        self.assertFalse(self.target.exists())
        self.publisher.recover("design.example")
        self.assertEqual(tree_hashes(self.target),before)
    def test_permission_error_rolls_back(self):
        before=tree_hashes(self.target);b,files=make_package(self.root,"B")
        def replace(src,dest):
            if Path(dest)==self.target:raise PermissionError("blocked install")
            return os.replace(src,dest)
        pub=DesignSystemPublisher(self.output,self.cache,replace=replace)
        with self.assertRaises(PermissionError):
            with pub.transaction("design.example") as tx:tx.publish(b,generated_files=files)
        self.assertEqual(tree_hashes(self.target),before)
    def test_unowned_and_malicious_manifest(self):
        (self.target/"index.html").write_bytes(b"keep")
        manifest=self.target/".design-system-manifest.json"
        data=json.loads(manifest.read_text(encoding='utf-8'));data["files"]["index.html"]="pretend"
        manifest.write_text(json.dumps(data))
        b,files=make_package(self.root,"B")
        with self.assertRaises(ValueError):
            with self.publisher.transaction("design.example") as tx:tx.publish(b,generated_files=files)
        self.assertEqual((self.target/"index.html").read_bytes(),b"keep")
    def test_output_limit_preserves_previous(self):
        before=tree_hashes(self.target);b,files=make_package(self.root,"B")
        pub=DesignSystemPublisher(self.output,self.cache,max_output_bytes=1)
        with self.assertRaisesRegex(ValueError,"output_limit"):
            with pub.transaction("design.example") as tx:tx.publish(b,generated_files=files)
        self.assertEqual(tree_hashes(self.target),before)

    def test_open_file_never_exposes_mixed_package(self):
        b,files=make_package(self.root,"B")
        with (self.target/"tokens.css").open("rb"):
            try:
                with self.publisher.transaction("design.example") as tx:tx.publish(b,generated_files=files)
            except PermissionError:pass
        self.publisher.recover("design.example")
        html=(self.target/"design-system.html").read_text(encoding='utf-8')
        css=(self.target/"tokens.css").read_text(encoding='utf-8')
        self.assertEqual("B" in html,"B" in css)
    def test_invalid_journal_does_not_touch_destination(self):
        before=tree_hashes(self.target)
        journal=self.cache/"journals/design.example.json"
        journal.write_text('{"site_key":"different","transaction_id":"invalid"}')
        with self.assertRaises(ValueError):self.publisher.recover("design.example")
        self.assertEqual(tree_hashes(self.target),before)
    def test_optional_artifacts_are_owned_replaced_and_removed(self):
        names=("tokens-inventory.json","catalog-model.json","evidence.html","ds-llm/layer.json")
        (self.a/"ds-llm").mkdir()
        for name in names:(self.a/name).write_text("A",encoding="utf-8")
        with self.publisher.transaction("design.example") as tx:tx.publish(self.a,generated_files=self.afiles+names)
        for name in names:self.assertTrue((self.target/name).is_file())
        b,files=make_package(self.root,"B");(b/"evidence.html").write_text("B",encoding="utf-8")
        with self.publisher.transaction("design.example") as tx:tx.publish(b,generated_files=files+("evidence.html",))
        self.assertEqual((self.target/"evidence.html").read_text(encoding="utf-8"),"B")
        for name in ("tokens-inventory.json","catalog-model.json","ds-llm"):self.assertFalse((self.target/name).exists(),name)
        for name in ("ds-llm/other.json","notes.json"):
            with self.assertRaises(ValueError),self.publisher.transaction("design.example") as tx:tx.publish(b,generated_files=files+(name,))

class RetryingReplaceTests(unittest.TestCase):
    def test_transient_denial_is_retried_then_succeeds_and_persistent_denial_raises(self):
        from unittest.mock import patch
        from website_downloader.design_system.publication import retrying_replace
        calls=[];waits=[]
        def flaky(source,destination):
            calls.append((source,destination))
            if len(calls)<3:raise PermissionError("WinError 5")
        with patch("os.replace",flaky):
            retrying_replace("a","b",sleep=waits.append)
        self.assertEqual(len(calls),3);self.assertEqual(waits,[.25,.5])
        def denied(source,destination):raise PermissionError("always")
        with patch("os.replace",denied):
            with self.assertRaises(PermissionError):retrying_replace("a","b",attempts=3,sleep=lambda _:None)
        def missing(source,destination):raise FileNotFoundError("gone")
        with patch("os.replace",missing):
            with self.assertRaises(FileNotFoundError):retrying_replace("a","b",sleep=lambda _:self.fail("must not retry"))
