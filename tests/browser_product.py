from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'OPEN-DEMO.html').read_text(encoding='utf-8')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'],headless=True)
    page=b.new_page(viewport={'width':1440,'height':1050},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);page.wait_for_timeout(500)
    btn=lambda name:page.get_by_role('button',name=name,exact=True)
    assert page.locator('.quote-text').is_visible();assert 'MAJOR PROJECT' not in page.locator('body').inner_text().upper();assert 'LNCT' not in page.locator('body').inner_text();page.screenshot(path=str(ROOT/'docs/desktop-preview.png'),full_page=True,animations='disabled');print('PASS product home, no academic labels')
    btn('Find courage').click();assert btn('Find courage').get_attribute('aria-pressed')=='true';assert 'Matches find courage' in page.locator('.recommended-panel').inner_text();print('PASS intention recommendation')
    page.get_by_role('combobox',name='Reading language').select_option('Urdu');btn('Find calm').click();assert page.locator('.quote-text').get_attribute('lang')=='ur-PK';print('PASS Urdu recommendation')
    btn('Create listening session').click();assert page.locator('.queue-row').count()==5;assert 'urdu' in page.locator('.listen-copy').inner_text().lower();btn('Next').click();assert '2 / 5' in page.locator('.listen-copy').inner_text();page.locator('.listen-settings select').last.select_option('1.2');assert page.locator('.listen-settings select').last.input_value()=='1.2';page.get_by_role('checkbox',name='Continue automatically').check();page.screenshot(path=str(ROOT/'docs/listening-preview.png'),full_page=True,animations='disabled');print('PASS listening queue, navigation and speed control (no live speech)')
    btn('Explore').click();page.get_by_role('textbox',name='Search quotes').fill('Kabir');assert page.locator('.tile').count()>=3;page.get_by_role('textbox',name='Search quotes').fill('zzzzabcdef');assert page.locator('.tile').count()==0;page.get_by_role('textbox',name='Search quotes').fill('peace');assert page.locator('.tile').count()>3;page.screenshot(path=str(ROOT/'docs/library-preview.png'),animations='disabled');print('PASS ranked search, alias, empty state')
    btn('Contribute').click();btn('Add quote').click();page.locator('#quote-input').fill('आज का नया विचार।');page.locator('#author-input').fill('Test author');btn('Save quote').click();assert page.locator('.quote-text').inner_text()=='आज का नया विचार।';btn('Like quote').click();btn('Save').click();page.locator('.nav button').filter(has_text='Saved').click();assert page.get_by_text('आज का नया विचार।',exact=True).is_visible();print('PASS create, like, save')
    btn('Contribute').click();page.get_by_role('textbox',name='Search quotes').fill('Test author');assert page.locator('.tile').count()==1;btn('Edit').click();page.locator('#quote-input').fill('Edited quote test');btn('Save quote').click();assert page.locator('.quote-text').inner_text()=='Edited quote test';
    btn('Poster').click()
    with page.expect_download() as d: btn('Download PNG').click()
    btn('Close').click()
    assert d.value.suggested_filename.endswith('.png');print('PASS edit and poster PNG export')
    btn('Contribute').click();page.get_by_role('textbox',name='Search quotes').fill('Test author');btn('Delete').click();btn('Delete quote').click();assert page.locator('.tile').count()==0;print('PASS delete')
    btn('Discover').click();btn('Focus mode').click();assert not page.locator('.sidebar').is_visible();page.screenshot(path=str(ROOT/'docs/focus-preview.png'),full_page=True,animations='disabled');btn('Exit focus').click();print('PASS focus mode')
    btn('Journal').click();page.locator('#note-text').fill('A thought worth keeping.');btn('Save reflection').click();assert page.get_by_text('A thought worth keeping.',exact=True).is_visible();page.screenshot(path=str(ROOT/'docs/journal-preview.png'),full_page=True,animations='disabled')
    with page.expect_download() as d:btn('Export').click()
    assert d.value.suggested_filename=='saar-reflections.json';page.on('dialog',lambda x:x.accept());btn('Delete reflection').click();assert page.get_by_text('A thought worth keeping.',exact=True).count()==0;print('PASS reflection save, export, delete')
    for width in [360,390,768,1024,1440]:
        mobile=b.new_page(viewport={'width':width,'height':844});mobile.set_content(html);mobile.wait_for_timeout(350);assert mobile.evaluate('document.documentElement.scrollWidth===innerWidth'),width
        if width==390:
            assert mobile.locator('.sidebar').is_hidden();mobile.get_by_role('button',name='Menu',exact=True).click();assert mobile.locator('.sidebar').is_visible();mobile.get_by_role('button',name='Discover',exact=True).click();mobile.wait_for_timeout(350);assert mobile.locator('.sidebar').is_hidden();mobile.screenshot(path=str(ROOT/'docs/mobile-preview.png'),full_page=True,animations='disabled')
        mobile.close()
    assert not errors,errors;print('PASS widths 360, 390, 768, 1024, 1440 and mobile menu; no JavaScript exceptions');b.close()
