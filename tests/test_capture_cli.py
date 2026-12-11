import contextlib,io,json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from website_downloader.__main__ import main

class CliTests(unittest.TestCase):
    def test_partial_exit_zero_and_effective_options(self):
        with tempfile.TemporaryDirectory() as tmp:
            report=Path(tmp)/"capture-report.json";report.write_text(json.dumps({"issues":[{"message":"Missing font"}],"pending":[]}))
            result=SimpleNamespace(status="partial",output_dir=Path(tmp),report_path=report)
            out=io.StringIO()
            with patch("sys.argv",["downloader","https://example.test","--mode","both","--include-internal","--max-pages","2","--max-states","0"]),patch("website_downloader.__main__.capture_with_options",return_value=result) as operation,contextlib.redirect_stdout(out):
                self.assertEqual(main(),0)
            self.assertIn("partial",out.getvalue());self.assertIn("Missing font",out.getvalue());self.assertIn("aguardando",out.getvalue())
            self.assertEqual(operation.call_args.args[0].max_pages,2)
            self.assertTrue(operation.call_args.args[0].include_internal)
    def test_invalid_argument_exit_two_and_operational_error_one(self):
        with patch("sys.argv",["downloader","https://a.test","--max-pages","0"]),contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:main()
            self.assertEqual(error.exception.code,2)
        with patch("sys.argv",["downloader","https://a.test"]),patch("website_downloader.__main__.capture_with_options",side_effect=RuntimeError("failed")),contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(),1)
