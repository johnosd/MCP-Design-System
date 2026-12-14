"""Opt-in integration with the user's Claude plan, controlled localhost content only."""
import argparse
import hashlib
import json
import sys
import threading
import time
import uuid
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PROJECT), str(PROJECT / 'tests')]
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server
from website_downloader import app as web, service
from website_downloader.capture import CaptureOptions
from website_downloader.design_system.api import GenerationOptions, generate_design_system
from website_downloader.settings import save_settings
from website_downloader.claude_design.cli import ClaudeCli
from website_downloader.claude_design.jobs import ClaudeJobs
from website_downloader.claude_design.live import collect_live_reference
from test_claude_design import LiveFixture


def tree(root):
    return {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in root.rglob('*') if path.is_file()}


def main():
    parser = argparse.ArgumentParser(description='Consome uso real do plano Claude somente com --run-real.')
    parser.add_argument('--run-real', action='store_true', required=True)
    parser.add_argument('--model', default='haiku')
    parser.add_argument('--cancel-check', action='store_true')
    args = parser.parse_args()
    out = PROJECT / '.cache/verification-006' / ('claude-real-' + uuid.uuid4().hex[:10])
    root = out / 'root'; root.mkdir(parents=True)
    status = ClaudeCli().status()
    record = {'source': 'controlled localhost fixture; real installed Claude Code using the authenticated plan',
              'status': 'starting', 'cli': status, 'model': args.model, 'acceptance': 'pending'}
    if not status['available']:
        record.update(status='unavailable', reason=status['reason'])
        (out / 'result.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
        print(out / 'result.json'); return 2
    fixture = ThreadingHTTPServer(('127.0.0.1', 0), LiveFixture)
    server = make_server('127.0.0.1', 0, web.app, threaded=True)
    threads = [threading.Thread(target=item.serve_forever, daemon=True) for item in (fixture, server)]
    for thread in threads: thread.start()
    origin = f'http://127.0.0.1:{fixture.server_port}/'
    base = f'http://127.0.0.1:{server.server_port}'
    def collect(url, destination, timeout):
        result = collect_live_reference(url, destination, timeout)
        index = Path(destination) / 'index.md'
        if index.is_file():
            (out / 'live-index.md').write_bytes(index.read_bytes())
        return result
    try:
        capture = service.capture_with_options(CaptureOptions(origin, max_states=4, motion_mode='off', timeout_seconds=90), sites_dir=root / 'sites')
        assert capture.output_dir is not None, capture
        generated = generate_design_system(GenerationOptions(capture.output_dir, timeout_seconds=120, max_contexts=8, max_components=16),
                         output_root=root / 'design-system/original', cache_dir=root / '.cache/design-system')
        assert generated.output_dir is not None, generated
        original_hashes = tree(capture.output_dir), tree(generated.output_dir)
        save_settings(root, {'claude': {'model': args.model, 'timeout_minutes': 5}})
        factory = lambda project: ClaudeJobs(project, live=collect)
        with patch.object(web, 'PROJECT_ROOT', root), patch.object(service, 'SITES_DIR', root / 'sites'), patch('website_downloader.claude_design.jobs.ClaudeJobs', side_effect=factory), sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={'width':1440, 'height':1000})
            errors = []; page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(base); page.click('#tab-design-systems')
            expect(page.locator('#claudeAvailability')).to_contain_text('disponível', timeout=30000)
            page.locator('#dsSaved .claude-action').click()
            expect(page.locator('#confirmMessage')).to_contain_text('consumirão o uso do seu plano')
            started = time.monotonic(); page.locator('#confirmAction').click()
            page.wait_for_function("sessionStorage.getItem('claude-session')!==null", timeout=30000)
            gid = page.evaluate("sessionStorage.getItem('claude-session')")
            page.screenshot(path=str(out / 'running.png'), full_page=True)
            deadline = time.monotonic() + 330
            while time.monotonic() < deadline:
                state = page.request.get(base + '/api/claude/operations/' + gid).json()
                if state['status'] != 'processing': break
                page.wait_for_timeout(500)
            else: raise AssertionError('Claude real exceeded the bounded smoke time')
            record.update(status=state['status'], elapsed_seconds=round(time.monotonic()-started, 3),
                          reason=state.get('reason'), usage=state.get('usage'), warnings=state.get('warnings'),
                          live_reference=state.get('live_reference'), operation_id=gid)
            page.screenshot(path=str(out / 'result-ui.png'), full_page=True)
            assert state['status'] == 'complete', state.get('reason')
            expect(page.locator('#claudeResult')).to_be_visible(timeout=10000)
            version = browser.new_page(viewport={'width':1440, 'height':1000})
            version.goto(base + state['open_url'])
            version.screenshot(path=str(out / 'claude-desktop.png'), full_page=True)
            version.set_viewport_size({'width':390, 'height':844})
            assert version.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            version.screenshot(path=str(out / 'claude-mobile.png'), full_page=True)
            record['runtime_markers'] = {name:version.locator(selector).count() for name,selector in {
                'tabs':'[role=tab]', 'dialog':'[data-ds-open]', 'menu':'[data-ds-menu]', 'notice':'[data-ds-dismiss]'}.items()}
            if version.locator('[role=tab]').count()>1:
                version.locator('[role=tab]').first.focus(); version.keyboard.press('ArrowRight')
                assert version.locator('[role=tab][aria-selected=true]').count()>=1
            if version.locator('[data-ds-open]').count():
                button=version.locator('[data-ds-open]').first; target=button.get_attribute('data-ds-open')
                button.click(); expect(version.locator('#'+target)).to_be_visible(); version.keyboard.press('Escape')
            if version.locator('[data-ds-menu]').count():
                button=version.locator('[data-ds-menu]').first; button.click(); expect(button).to_have_attribute('aria-expanded','true')
                button.press('Escape')
            published = root / 'design-system/claude' / ('g-' + generated.output_dir.name)
            before = tree(published)
            record['originals_preserved'] = (tree(capture.output_dir), tree(generated.output_dir)) == original_hashes
            if args.cancel_check:
                page.locator('#dsSaved .claude-action').click()
                page.wait_for_function("old=>sessionStorage.getItem('claude-session')!==old", arg=gid, timeout=30000)
                second = page.evaluate("sessionStorage.getItem('claude-session')")
                page.wait_for_function("document.querySelector('#claudeLogs').textContent.includes('Claude conectado')", timeout=120000)
                page.click('#claudeCancel')
                cancel_deadline=time.monotonic()+20
                while time.monotonic()<cancel_deadline:
                    cancelled=page.request.get(base+'/api/claude/operations/'+second).json()
                    if cancelled['status']!='processing':break
                    page.wait_for_timeout(200)
                assert cancelled['status']=='cancelled',cancelled
                record['cancelled_second_real_process']=True
                record['previous_version_preserved_after_cancel']=tree(published)==before
                assert record['previous_version_preserved_after_cancel']
            record['page_errors']=errors
            assert not errors,errors
            browser.close()
    except Exception as error:
        record.update(smoke_error=str(error))
    finally:
        for item in (fixture,server):item.shutdown();item.server_close()
        for thread in threads:thread.join()
        (out/'result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
        print(out/'result.json')
    return 0 if record['status']=='complete' and not record.get('smoke_error') else 1


if __name__=='__main__':
    raise SystemExit(main())
