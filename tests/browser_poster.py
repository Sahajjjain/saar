from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
html=(Path(__file__).resolve().parents[1]/'OPEN-DEMO.html').read_text()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'],headless=True)
    page=b.new_page(viewport={'width':1440,'height':960},accept_downloads=True); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);btn=lambda n:page.get_by_role('button',name=n,exact=True)
    assert page.get_by_role('combobox',name='Narrator voice').input_value()=='female'
    btn('Contribute').click();btn('Add quote').click();page.locator('#quote-input').fill('Small steps make remarkable journeys.');page.locator('#author-input').fill('Community Writer');btn('Save quote').click();assert page.locator('.quote-text').inner_text()=='Small steps make remarkable journeys.'
    btn('Poster').click();page.get_by_role('img',name='Preview of your quote poster').wait_for();page.get_by_role('combobox',name='Poster design').select_option('sunset');page.get_by_role('combobox',name='Poster format').select_option('story');page.screenshot(path=str(Path(__file__).resolve().parents[1]/'docs'/'poster-studio-preview.png'),animations='disabled');
    with page.expect_download() as dl:btn('Download PNG').click()
    assert Image.open(dl.value.path()).size==(1080,1920)
    btn('Close').click();btn('Explore').click();page.get_by_role('textbox',name='Search quotes').fill('Community Writer');assert page.locator('.tile').count()==1;page.locator('.tile').get_by_role('button',name='Poster',exact=True).click();page.get_by_role('combobox',name='Poster design').select_option('paper');page.get_by_role('combobox',name='Poster format').select_option('portrait');
    with page.expect_download() as dl:btn('Download PNG').click()
    assert Image.open(dl.value.path()).size==(1080,1350)
    btn('Close').click();page.locator('.tile').get_by_role('button',name='Save',exact=True).click();page.locator('.nav button').filter(has_text='Saved').click();page.locator('.tile').get_by_role('button',name='Poster',exact=True).click();
    with page.expect_download() as dl:btn('Download PNG').click()
    assert Image.open(dl.value.path()).size==(1080,1080)
    btn('Close').click();btn('Listen').click();btn('Create listening session').click();btn('Poster').click();page.get_by_role('img',name='Preview of your quote poster').wait_for();btn('Close').click();page.get_by_role('combobox',name='Narrator voice').select_option('male');assert page.get_by_role('combobox',name='Narrator voice').input_value()=='male'
    mobile=b.new_page(viewport={'width':390,'height':844});mobile.set_content(html);mobile.get_by_role('button',name='Poster',exact=True).click();mobile.get_by_role('combobox',name='Poster format').select_option('story');assert mobile.evaluate('document.documentElement.scrollWidth === innerWidth');assert mobile.get_by_role('button',name='Download PNG',exact=True).is_visible();assert not errors,errors
    print('PASS standalone: contributions, all 4 poster entry points, 3 PNG dimensions, voice selection and mobile width; no desktop JS errors.');b.close()
