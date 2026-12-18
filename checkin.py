import json, time, sys
from playwright.sync_api import sync_playwright

import os
email = os.environ['SEAS_EMAIL']
password = os.environ['SEAS_PASSWORD']

with sync_playwright() as p:
    b = p.chromium.launch(headless=False, args=['--no-first-run','--disable-blink-features=AutomationControlled'])
    ctx = b.new_context(viewport={'width':1920,'height':1080}, locale='en-US', timezone_id='Asia/Jakarta',
        user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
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
    print('TEXT_MODAL', ' | '.join(pg.inner_text('body').split('\n'))[-900:], flush=True)
    try:
        pg.get_by_role('button', name='Open gift').click(timeout=10000)
        print('OPEN_GIFT_1', flush=True)
    except Exception as e:
        print('open gift err', str(e)[:200], flush=True)
    # poll auto-verify 120s, second Open gift at 60s if still there
    for i in range(24):
        pg.wait_for_timeout(5000)
        txt = pg.inner_text('body')
        if 'day streak' in txt.lower() or 'STREAK' in txt:
            tail = ' | '.join(txt.split('\n'))[-700:]
            print(f'POLL {i*5+5}s', tail, flush=True)
        if "couldn't confirm" in txt or 'Verify you are human' in txt:
            print(f'PERSON_CHECK at {i*5+5}s', flush=True)
        if i == 11:
            try:
                pg.get_by_role('button', name='Open gift').click(timeout=5000)
                print('OPEN_GIFT_2', flush=True)
            except Exception:
                pass
        # success heuristic: streak >=1 or balance >0
        import re
        m = re.search(r'(\d+)\s*\|\s*DAY\s*\|\s*STREAK', ' | '.join(txt.split('\n')))
        if m and int(m.group(1)) >= 1:
            print('SUCCESS_STREAK', m.group(1), flush=True)
            break
    pg.screenshot(path='seas_result.png')
    print('FINAL', ' | '.join(pg.inner_text('body').split('\n'))[-900:], flush=True)
    b.close()
print('DONE')
