"""UX regression: real Chromium/app; fixture inventory and simulated job states.

Actual capture/generation are covered separately by smoke_web_management.py.
"""
import json
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server
from website_downloader import app as web, service
from web_management_fixtures import generated_design_system, claude_version


def main():
    out = ROOT / '.cache/verification-006' / ('ui-clarity-' + uuid.uuid4().hex[:10])
    out.mkdir(parents=True)
    gate, seen = threading.Event(), threading.Event()
    generation_gate, generation_seen = threading.Event(), threading.Event()
    checks, errors = [], []
    with tempfile.TemporaryDirectory(prefix='ui-clarity-') as temporary:
        root = Path(temporary)
        for index in range(12):
            directory = root / 'sites' / f'reference-{index:02}'
            directory.mkdir(parents=True)
            url = 'https://example.com/' if index in (0, 1) else f'https://reference-{index:02}.example/'
            cid = str(uuid.uuid4())
            (directory / 'index.html').write_text('<!doctype html><h1>Fixture reference</h1>')
            (directory / 'capture-report.json').write_text(json.dumps({'capture_id': cid, 'requested_url': url, 'final_url': url, 'status': 'complete', 'created_at': '2026-12-12T12:00:00Z', 'options': {'mode': 'desktop'}}))
            (directory / 'capture.json').write_text(json.dumps({'capture_id': cid, 'url': url, 'mode': 'desktop', 'quality': 'complete'}))
            if index == 0:
                generation = generated_design_system(root, cid)
                claude_version(root, 'g-example.com', generation)
        for name in ('Atlas', 'Editorial'):
            directory = root / 'design-system/new' / name
            directory.mkdir(parents=True)
            (directory / 'index.html').write_text('<!doctype html><h1>Fixture catalog</h1>')

        def delayed_start():
            seen.set()
            gate.wait(20)
            return web.jsonify(error='Servidor de teste indisponível. Tente novamente.'), 503

        def delayed_generation():
            generation_seen.set()
            generation_gate.wait(20)
            return web.jsonify(error='Geração de teste indisponível. Tente novamente.'), 503

        server = make_server('127.0.0.1', 0, web.app, threaded=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        operations, network = [], {'offline': False}
        try:
            with patch.object(web, 'PROJECT_ROOT', root), patch.object(service, 'SITES_DIR', root / 'sites'), patch.dict(web.app.view_functions, {'start_download': delayed_start, 'design_system.resolve': delayed_generation}), sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page(viewport={'width': 1440, 'height': 1000})
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.route('**/api/claude/status', lambda route: route.fulfill(json={'available': True, 'version': 'test-fixture', 'consented': False}))
                def activity(route):
                    if network['offline']:
                        route.abort()
                    else:
                        route.fulfill(json={'operations': operations})
                page.route('**/api/operations', activity)
                page.goto(base)
                expect(page.locator('#sitesLibrary .library-item')).to_have_count(6)
                page.screenshot(path=str(out / 'sites-desktop.png'), full_page=True)
                page.click('#sitesMore')
                expect(page.locator('#sitesLibrary .library-item')).to_have_count(12)
                expect(page.locator('#sitesLibrary').get_by_text('Em uso', exact=True)).to_have_count(0)
                assert page.locator('#sitesLibrary [data-action="recapture"]:visible').count() == 12
                assert page.locator('#sitesLibrary [data-action="generate"]:visible').count() == 12
                assert page.locator('#sitesLibrary').get_by_role('link', name='Abrir URL', exact=True).count() == 12
                assert page.locator('#sitesLibrary').get_by_role('link', name='Abrir site baixado', exact=True).count() == 12
                assert page.locator('#sitesLibrary .action-menu:not([open])').count() == 12
                page.fill('#sitesSearch', 'reference-07')
                expect(page.locator('#sitesLibrary .library-item')).to_have_count(1)
                expect(page.locator('#sitesCount')).to_have_text('(1 de 12)')
                menu = page.locator('#sitesLibrary .action-menu')
                menu.locator('summary').focus()
                page.keyboard.press('Enter')
                expect(page.locator('[data-action="recapture"]')).to_be_visible()
                page.keyboard.press('Escape')
                expect(page.locator('[data-action="recapture"]')).to_be_visible()
                expect(page.locator('[data-action="delete-site"]')).not_to_be_visible()
                expect(menu.locator('summary')).to_be_focused()
                page.keyboard.press('Enter')
                page.click('#sitesHeading')
                expect(menu).not_to_have_attribute('open', '')
                menu.locator('summary').focus()
                (root / 'sites/reference-08/extra.txt').write_text('An unrelated row changed.')
                page.evaluate('window.libraryUI.refresh()')
                expect(menu.locator('summary')).to_be_focused()
                menu.locator('summary').click()
                page.locator('[data-action="delete-site"]').click()
                expect(page.locator('#libraryConfirm')).to_be_visible()
                page.keyboard.press('Escape')
                expect(page.locator('#libraryConfirm')).not_to_be_visible()
                assert (root / 'sites/reference-07/index.html').is_file()
                expect(menu.locator('summary')).to_be_focused()
                checks.append('6 initial rows and show-more exposes all 12; four primary actions visible; secondary actions hidden; keyboard/search/focus')
                page.fill('#sitesSearch', '')
                page.click('#tab-design-systems')
                expect(page.locator('#dsSaved .library-item')).to_have_count(3)
                expect(page.locator('#dsForm')).not_to_be_visible()
                page.locator('#dsCreatePanel > summary').click()
                expect(page.locator('#dsForm')).to_be_visible()
                page.locator('#dsCreatePanel > summary').click()
                page.screenshot(path=str(out / 'design-systems-desktop.png'), full_page=True)
                page.fill('#dsSearch', 'editorial')
                expect(page.locator('#dsSaved .library-item')).to_have_count(1)
                page.fill('#dsSearch', '')
                checks.append('generation is opt-in; catalogs/Claude version use one action menu; filtered inventory')

                # A URL can have multiple saved captures: match operation IDs to the chosen item only.
                page.click('#tab-sites')
                site_id = page.locator('#sitesLibrary .library-item').first.get_attribute('data-item-id')
                row_operation = {'id': str(uuid.uuid4()), 'kind': 'recapture', 'source_item_id': site_id,
                                 'target': 'https://example.com/', 'status': 'processing', 'job_phase': 'running',
                                 'stage': 'Fixture capture log', 'started_at': time.time()}
                operations.append(row_operation)
                page.evaluate('window.activityUI.refresh(true)')
                expect(page.locator('#sitesLibrary .item-operation .spinner')).to_have_count(1)
                expect(page.locator('#sitesLibrary [data-action="generate"] .spinner')).to_have_count(0)
                page.evaluate('() => {window.followed=[];window.followCaptureOperation=data=>window.followed.push(data.session_id)}')
                page.locator('#sitesLibrary .is-processing').click()
                expect(page.locator('.capture-logs')).to_have_attribute('open', '')
                assert page.evaluate('window.followed') == [row_operation['id']]
                expect(page.locator('#captureTarget')).to_contain_text('example.com')
                row_operation.update(status='error', error='Fixture recapture failed')
                page.evaluate('window.activityUI.refresh(true)')
                expect(page.locator('#sitesLibrary .item-operation .spinner')).to_have_count(0)
                expect(page.locator('#sitesLibrary [data-action="recapture"]').first).to_be_enabled()
                row_operation.update(id=str(uuid.uuid4()), kind='generation', status='processing', job_phase='queued')
                page.evaluate('window.activityUI.refresh(true)')
                expect(page.locator('#sitesLibrary [data-action="generate"] .spinner')).to_have_count(1)
                expect(page.locator('#sitesLibrary [data-action="recapture"] .spinner')).to_have_count(0)
                page.evaluate('() => {window.generationUI.resume=id=>window.followed.push(id)}')
                page.locator('#sitesLibrary .is-processing').click()
                expect(page.locator('#panel-design-systems')).to_be_visible()
                expect(page.locator('#dsLogDetails')).to_have_attribute('open', '')
                assert page.evaluate('window.followed')[-1] == row_operation['id']
                expect(page.locator('#dsSaved [data-action="regenerate"] .spinner')).to_have_count(1)
                operations.clear()
                page.reload()
                expect(page.locator('#sitesLibrary .library-item')).to_have_count(6)
                checks.append('spinner belongs only to the matching saved item and operation; click opens its logs; failure restores retry')

                row = {'id': str(uuid.uuid4()), 'kind': 'capture', 'target': 'https://reference.example/', 'status': 'processing', 'job_phase': 'queued', 'stage': 'Aguardando uma vaga.', 'started_at': time.time(), 'elapsed_seconds': 12}
                operations.append(row)
                page.evaluate('window.activityUI.refresh(true)')
                expect(page.locator('#activeOperationsHeading')).to_contain_text('Na fila')
                expect(page.locator('.operation-track')).to_be_visible()
                page.click('#tab-settings')
                expect(page.locator('#operationsSummary')).to_be_visible()
                row.update(job_phase='running', stage='Validando a referência offline.')
                page.evaluate('window.activityUI.refresh(true)')
                expect(page.locator('#activeOperationsHeading')).to_contain_text('Em andamento')
                expect(page.locator('.operation-stage')).to_contain_text('Validando')
                row.update(status='complete', quality='partial', finished_at=time.time())
                page.evaluate('window.activityUI.refresh(true)')
                expect(page.locator('#operationsSummary')).to_have_attribute('data-state', 'partial')
                expect(page.locator('#activeOperationsHeading')).to_have_text('Concluída com limitações')
                expect(page.locator('.operation-track')).not_to_be_visible()
                expect(page.locator('#appActivityState')).to_have_text('Nenhuma operação em andamento')
                for status, label in (('error', 'Não concluída'), ('interrupted', 'Interrompida'), ('cancelled', 'Cancelada')):
                    operations[:] = [{**row, 'id': str(uuid.uuid4()), 'status': status, 'kind': 'claude' if status == 'cancelled' else 'capture', 'reason': 'Fixture diagnostic'}]
                    page.evaluate('window.activityUI.refresh(true)')
                    expect(page.locator('#activeOperationsHeading')).to_contain_text(label)
                    assert page.locator('.operation-track:visible').count() == 0
                network['offline'] = True
                page.evaluate('window.activityUI.refresh(true)')
                expect(page.locator('#activityConnection')).to_be_visible()
                expect(page.locator('#appActivityState')).to_have_text('Reconectando…')
                network['offline'] = False
                page.evaluate('window.activityUI.refresh(true)')
                expect(page.locator('#activityConnection')).not_to_be_visible()
                checks.append('simulated queue/running/partial/failure/interruption/cancellation and connection recovery remain distinct across tabs')

                operations.clear()
                page.evaluate('window.activityUI.refresh(true)')
                page.click('#tab-sites')
                page.fill('#urlInput', 'https://reference.example/')
                page.click('#downloadBtn')
                assert seen.wait(3)
                expect(page.locator('#activeOperationsHeading')).to_contain_text('Iniciando')
                expect(page.locator('#downloadBtn')).to_be_disabled()
                page.screenshot(path=str(out / 'processing-desktop.png'), full_page=True)
                gate.set()
                expect(page.locator('#activeOperationsHeading')).to_contain_text('Não concluída')
                expect(page.locator('#downloadBtn')).to_be_enabled()
                expect(page.locator('.operation-stage')).to_contain_text('Servidor de teste indisponível')
                checks.append('immediate feedback before delayed HTTP response; explicit failure and unlocked retry')

                page.locator('#sitesLibrary [data-action="generate"]').first.click()
                assert generation_seen.wait(3)
                expect(page.locator('#sitesLibrary [data-action="generate"] .spinner')).to_have_count(1)
                expect(page.locator('#panel-sites')).to_be_visible()
                page.locator('#sitesLibrary .is-processing').click()
                expect(page.locator('#panel-design-systems')).to_be_visible()
                expect(page.locator('#dsProgress')).to_contain_text('Enviando a solicitação')
                generation_gate.set()
                expect(page.locator('#sitesLibrary [data-action="generate"] .spinner')).to_have_count(0)
                expect(page.locator('#dsLibraryError')).to_contain_text('Geração de teste indisponível')
                checks.append('per-site generation spinner appears while HTTP is pending; pending logs open on click; failure clears spinner')

                page.set_viewport_size({'width': 390, 'height': 844})
                for tab in ('sites', 'design-systems', 'settings'):
                    page.click('#tab-' + tab)
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), tab
                    page.screenshot(path=str(out / (tab + '-390.png')), full_page=True)
                page.click('#tab-sites')
                page.fill('#sitesSearch', 'reference-07')
                page.locator('#sitesLibrary .action-menu > summary').click()
                rect = page.locator('#sitesLibrary .action-list').bounding_box()
                assert rect['x'] >= 0 and rect['x'] + rect['width'] <= 390, rect
                page.screenshot(path=str(out / 'actions-390.png'), full_page=True)
                assert not errors, errors
                checks.append('390px panels and expanded menu without overflow or JavaScript errors')
                browser.close()
        finally:
            gate.set()
            generation_gate.set()
            server.shutdown()
            server.server_close()
            thread.join()
    (out / 'result.json').write_text(json.dumps({'status': 'passed', 'source': 'real Chromium and app; fixture inventory and simulated operation states; delayed local HTTP response', 'checks': checks, 'human_acceptance': 'pending'}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(out / 'result.json')


if __name__ == '__main__':
    main()
