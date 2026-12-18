import json, time, sys
from playwright.sync_api import sync_playwright

import os
email = os.environ['SEAS_EMAIL']
password = os.environ['SEAS_PASSWORD']

with sync_playwright() as p:
    channel = os.environ.get('BROWSER_CHANNEL','chromium')
    print('VARIANT', os.environ.get('RUNNER_OS'), channel, flush=True)
    kw = dict(headless=False, args=['--no-first-run','--disable-blink-features=AutomationControlled'])
    if channel == 'chrome':
        kw['channel'] = 'chrome'
    b = p.chromium.launch(**kw)
    ctx = b.new_context(viewport={'width':1920,'height':1080}, locale='en-US')
    pg = ctx.new_page()
    pg.goto('https://os.seasonsprotocol.com/', wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_timeout(8000)
    print('TEXT1', ' | '.join(pg.inner_text('body').split('\n'))[:600], flush=True)
    # sign in
    try:
        pg.get_by_role('button', name='Sign in').first.click(timeout=8000)
        pg.wait_for_timeout(3000)
    except Exception as e:
        print('signin btn', e, flush=True)
    # email fields
    try:
        pg.locator('input[type=email], input[name=email], input[placeholder*=mail i]').first.fill(email, timeout=8000)
        pg.locator('input[type=password]').first.fill(password, timeout=8000)
        pg.get_by_role('button', name='Sign in with email').click(timeout=8000)
        print('EMAIL_SIGNIN_CLICKED', flush=True)
    except Exception as e:
        print('email form err', str(e)[:300], flush=True)
    pg.wait_for_timeout(10000)
    print('TEXT2', ' | '.join(pg.inner_text('body').split('\n'))[:800], flush=True)
    # browse naturally
    pg.mouse.move(400,300); pg.wait_for_timeout(1500); pg.mouse.wheel(0,600); pg.wait_for_timeout(3000); pg.mouse.wheel(0,-600); pg.wait_for_timeout(2000)
    # check in
    try:
        pg.get_by_role('button', name='Check in').first.click(timeout=10000)
        print('CHECKIN_CLICKED', flush=True)
    except Exception as e:
        print('checkin btn err', str(e)[:200], flush=True)
    pg.wait_for_timeout(5000)
    try:
        pg.get_by_role('button', name='Got it').click(timeout=5000)
        print('COOKIE_GOT_IT', flush=True)
    except Exception:
        pass
    print('TEXT_MODAL', ' | '.join(pg.inner_text('body').split('\n'))[-900:], flush=True)
    import re
    for attempt in range(2):
        try:
            pg.get_by_role('button', name='Open gift').click(timeout=10000)
            print(f'OPEN_GIFT_{attempt+1}', flush=True)
        except Exception as e:
            print('open gift err', str(e)[:200], flush=True)
        for i in range(30):
            pg.wait_for_timeout(5000)
            txt = pg.inner_text('body')
            flat = ' | '.join(txt.split('\n'))
            m = re.search(r'(\d+)\s*\|\s*DAY\s*\|\s*STREAK', flat)
            if m and int(m.group(1)) >= 1:
                print('SUCCESS_STREAK', m.group(1), flush=True)
                attempt = 99
                break
            if "didn't finish in time" in txt or "couldn't confirm" in txt:
                print(f'RETRY_AFTER_TIMEOUT attempt {attempt+1} at {i*5+5}s', flush=True)
                break
            if i % 6 == 5:
                print(f'POLL attempt{attempt+1} {i*5+5}s', flat[-500:], flush=True)
        if attempt == 99:
            break
        pg.wait_for_timeout(10000)
    pg.screenshot(path='seas_result.png')
    print('FINAL', ' | '.join(pg.inner_text('body').split('\n'))[-900:], flush=True)
    b.close()
print('DONE')
