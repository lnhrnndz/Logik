#!/usr/bin/env python3
"""Optional offline Firefox smoke test; stdlib only, Firefox on PATH.

Builds disposable pages, uses a disposable profile and inspects real JSON
file downloads. No HTTP server, npm packages or external browser driver needed.
"""
import base64
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]


def check():
    firefox = shutil.which('firefox')
    if not firefox:
        raise SystemExit('Firefox is required for this optional browser check')
    with tempfile.TemporaryDirectory(prefix='.browser-check-', dir=ROOT) as directory:
        work = Path(directory)
        site = work / 'site'
        subprocess.run(['python3', str(ROOT / 'scripts/build.py'), '--output', str(site)],
                       cwd=ROOT, check=True)
        profile = work / 'profile'
        profile.mkdir()
        downloads = work / 'downloads'
        downloads.mkdir()
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        prefs = {
            'marionette.port': port,
            'browser.download.folderList': 2,
            'browser.download.dir': str(downloads),
            'browser.download.useDownloadDir': True,
            'browser.helperApps.neverAsk.saveToDisk': 'application/json',
            'browser.download.always_ask_before_handling_new_types': False,
            'browser.shell.checkDefaultBrowser': False,
            'datareporting.policy.dataSubmissionEnabled': False,
        }
        (profile / 'user.js').write_text(''.join(
            f'user_pref({json.dumps(key)}, {json.dumps(value)});\n' for key, value in prefs.items()))
        env = {**os.environ, 'HOME': str(work), 'MOZ_HEADLESS': '1',
               'XDG_CACHE_HOME': str(work / 'cache'), 'XDG_CONFIG_HOME': str(work / 'config')}
        with (work / 'firefox.log').open('w') as log:
            process = subprocess.Popen([firefox, '--headless', '--no-remote',
                                        '--profile', str(profile), '--marionette'],
                                       env=env, stdout=log, stderr=log)
            connection = None
            try:
                deadline = time.monotonic() + 30
                while time.monotonic() < deadline:
                    try:
                        connection = socket.create_connection(('127.0.0.1', port), timeout=1)
                        break
                    except OSError:
                        if process.poll() is not None:
                            raise RuntimeError((work / 'firefox.log').read_text())
                        time.sleep(.1)
                if connection is None:
                    raise RuntimeError('Firefox Marionette did not start')
                connection.settimeout(30)
                stream = connection.makefile('rb')

                def receive():
                    size = b''
                    while (char := stream.read(1)) != b':':
                        if not char:
                            raise RuntimeError('Firefox disconnected')
                        size += char
                    return json.loads(stream.read(int(size)))

                receive()  # Marionette protocol greeting
                sequence = 0

                def command(name, params=None):
                    nonlocal sequence
                    sequence += 1
                    data = json.dumps([0, sequence, name, params or {}]).encode()
                    connection.sendall(str(len(data)).encode() + b':' + data)
                    response = receive()
                    if response[2]:
                        raise RuntimeError(response[2])
                    return response[3]

                def js(script):
                    response = command('WebDriver:ExecuteScript', {
                        'script': script, 'args': [], 'newSandbox': False,
                        'sandbox': 'default', 'filename': 'check_browser.py', 'line': 1})
                    return response.get('value', response)

                def download():
                    existing = set(downloads.glob('*.json'))
                    js("document.getElementById('download-results').click();")
                    deadline = time.monotonic() + 10
                    while time.monotonic() < deadline:
                        paths = set(downloads.glob('*.json')) - existing
                        for path in paths:
                            try:
                                return json.loads(path.read_text())
                            except (OSError, ValueError):
                                pass
                        time.sleep(.05)
                    raise AssertionError('No valid JSON download')

                command('WebDriver:NewSession', {'capabilities': {'alwaysMatch': {
                    'acceptInsecureCerts': False}}})
                command('WebDriver:Navigate', {'url': (site / 'index.html').as_uri()})
                reference_url = js("return document.querySelector('a[href=\"baumregeln.html\"]').href;")
                command('WebDriver:Navigate', {'url': reference_url})
                assert js("return document.title;") == 'Logik I · Baumregeln kompakt'
                for width in (1280, 375, 320):
                    command('WebDriver:SetWindowRect', {'width': width, 'height': 850})
                    assert js("return document.documentElement.scrollWidth <= innerWidth;")
                    assert js("return document.querySelectorAll('#alpha tbody tr, #beta tbody tr').length;") == 9
                printed = command('WebDriver:Print', {
                    'page': {'width': 21, 'height': 29.7},
                    'margin': {'top': 1.2, 'bottom': 1.2, 'left': 1.2, 'right': 1.2},
                    'shrinkToFit': False})
                pdf = base64.b64decode(printed['value'])
                assert pdf.startswith(b'%PDF-')
                page_count = len(re.findall(rb'/Type\s*/Page\b', pdf))
                assert page_count == 1, f'Expected one printed reference page, got {page_count}'
                overview_url = js("return document.querySelector('nav a').href;")
                command('WebDriver:Navigate', {'url': overview_url})
                assert js("return document.title;") == 'Logik I · Übungsübersicht'
                command('WebDriver:Navigate', {'url': (site / 'template.html').as_uri()})
                # Help is a top-layer popover: opening it must not reflow the exam.
                for width in (1280, 375, 320):
                    command('WebDriver:SetWindowRect', {'width': width, 'height': 850})
                    before = js("""
                      return [...document.querySelectorAll('.toolbar button, #questions')]
                        .map(el => JSON.stringify(el.getBoundingClientRect()));
                    """)
                    js("""
                      const trigger = document.querySelector('.export-help-trigger');
                      trigger.focus({preventScroll: true});
                      trigger.click();
                    """)
                    assert js("return document.getElementById('export-help').matches(':popover-open');")
                    assert js("return document.activeElement.textContent;") == 'Schließen'
                    assert js("""
                      const panel = document.getElementById('export-help').getBoundingClientRect();
                      return panel.left >= 0 && panel.right <= innerWidth &&
                        panel.top >= 0 && panel.bottom <= innerHeight &&
                        document.documentElement.scrollWidth <= innerWidth;
                    """)
                    assert js("""
                      return [...document.querySelectorAll('.toolbar button, #questions')]
                        .map(el => JSON.stringify(el.getBoundingClientRect()));
                    """) == before
                    command('WebDriver:PerformActions', {'actions': [{
                        'type': 'key', 'id': 'keyboard', 'actions': [
                            {'type': 'keyDown', 'value': '\ue00c'},
                            {'type': 'keyUp', 'value': '\ue00c'}]}]})
                    assert js("return !document.getElementById('export-help').matches(':popover-open');")
                    assert js("return document.activeElement.classList.contains('export-help-trigger');")
                    js("document.querySelector('.export-help-trigger').click();")
                    js("document.querySelector('[popovertargetaction=hide]').click();")
                    assert js("return !document.getElementById('export-help').matches(':popover-open');")
                    js("document.querySelector('.export-help-trigger').click();")
                    command('WebDriver:PerformActions', {'actions': [{
                        'type': 'pointer', 'id': 'mouse', 'parameters': {'pointerType': 'mouse'},
                        'actions': [{'type': 'pointerMove', 'x': 2, 'y': 2, 'duration': 0},
                                    {'type': 'pointerDown', 'button': 0},
                                    {'type': 'pointerUp', 'button': 0}]}]})
                    assert js("return !document.getElementById('export-help').matches(':popover-open');")
                command('WebDriver:SetWindowRect', {'width': 1280, 'height': 850})
                assert js("return document.querySelectorAll('.question').length;") == 4
                # Two note fields and one AI-copy fallback per exercise, plus one written answer.
                assert js("return document.querySelectorAll('textarea').length;") == 13
                assert js("return document.getElementById('notes-after-0').disabled;") is True
                out = download()
                assert out['attempt']['first_graded_submission'] is None
                assert all(q['blank'] for q in out['attempt']['current_draft']['questions'])
                js("""
                  document.getElementById('notes-before-0').value = 'Unsicher';
                  document.querySelector('[name="question-0-statement-0"][value="true"]').click();
                  document.getElementById('written-3').value = 'Schriftliche Testantwort';
                  document.querySelector('button[type="submit"]').click();
                """)
                assert js("return document.getElementById('notes-before-0').readOnly;") is True
                assert js("return document.getElementById('notes-after-0').disabled;") is False
                assert js("return !document.getElementById('result').hidden;") is True
                out = download()
                first = out['attempt']['first_graded_submission']
                assert first['questions'][0]['answer'] == [True, None, None, None]
                assert first['questions'][0]['notes_before_grading'] == 'Unsicher'
                assert first['questions'][3]['answer'] == 'Schriftliche Testantwort'
                assert first['questions'][3]['points_awarded'] is None
                js("""
                  const after = document.getElementById('notes-after-0');
                  after.value = 'Reflexion';
                  after.dispatchEvent(new Event('input', {bubbles: true}));
                """)
                assert js("return !document.getElementById('result').hidden;") is True
                js("document.querySelector('[name=\"question-0-statement-0\"][value=\"false\"]').click();")
                assert js("return document.getElementById('result').hidden;") is True
                out = download()
                assert out['attempt']['first_graded_submission'] == first
                assert out['attempt']['current_draft']['questions'][0]['points_awarded'] is None
                assert out['attempt']['current_draft']['questions'][0]['notes_after_grading'] == 'Reflexion'
                js("document.querySelector('button[type=\"submit\"]').click();")
                out = download()
                assert out['attempt']['first_graded_submission'] == first
                assert out['attempt']['subsequent_submissions'][0]['questions'][0]['answer'][0] is False
                old_id = out['attempt']['id']
                # Avoid blocking the synchronous script command on the modal.
                js("setTimeout(() => document.getElementById('restart').click(), 0);")
                deadline = time.monotonic() + 5
                while True:
                    try:
                        command('WebDriver:AcceptAlert')
                        break
                    except RuntimeError as error:
                        if 'no such alert' not in str(error) or time.monotonic() >= deadline:
                            raise
                        time.sleep(.05)
                out = download()
                assert out['attempt']['id'] != old_id
                assert out['attempt']['first_graded_submission'] is None
                assert out['attempt']['subsequent_submissions'] == []
                assert js("return document.getElementById('notes-before-0').readOnly;") is False
                assert js("return document.getElementById('notes-after-0').disabled;") is True
                assert all(q['blank'] and not q['notes_before_grading'] and not q['notes_after_grading']
                           for q in out['attempt']['current_draft']['questions'])
                command('WebDriver:Refresh')
                assert download()['attempt']['id'] != out['attempt']['id']
                # Exercise the actual course sheets offline as well.
                for slug, count in [('sheet-10', 21), ('sheet-11', 30)]:
                    command('WebDriver:Navigate', {'url': (site / f'{slug}.html').as_uri()})
                    assert js("return document.querySelectorAll('.question').length;") == count
                    exported = download()
                    assert exported['exam']['id'] == slug
                    assert all(q['task_families'] and q['topics']
                               for q in exported['attempt']['current_draft']['questions'])
                print('Firefox file://: responsive Baumregeln and single-page A4 print, '
                      'stable desktop/mobile popover, dismissal, focus, '
                      'notes, locking, feedback, first submission, corrections, '
                      'real JSON downloads, reset, reload and both course sheets passed.')
            finally:
                if connection:
                    connection.close()
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


if __name__ == '__main__':
    check()
