"""Run only on a fresh, seeded local demo. Adds two records."""
from playwright.sync_api import sync_playwright
import csv
from pathlib import Path
from io import StringIO
import os
from urllib.parse import urljoin

url = 'http://127.0.0.1:8080/'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv('CHROMIUM_BIN'))
    page = browser.new_page(viewport={'width':1280,'height':940})
    page.goto(url)
    rows = page.locator('article')
    assert rows.count()==4, page.inner_text('body')
    token = page.locator('.new input[name=token]').input_value()
    def post(**fields):
        return page.request.post(url,form={'token':token,'action':'create','zone':'Taller',**fields}).status
    assert post(title='')==422
    assert post(title='   ')==422
    assert post(title='test',token='wrong')==403
    assert post(action='update',id='1',status='unknown')==422
    page.reload()
    assert rows.count()==4
    print('PASS invalid title, CSRF and state rejected, still four records')
    title='Revisión, zona "Niño"'
    page.fill('[name=title]',title)
    page.fill('[name=zone]','Niño')
    with page.expect_navigation():
        page.click('.new button')
    assert rows.count()==5 and rows.first.locator('h3').inner_text()==title
    ident=rows.first.get_attribute('data-id')
    rows.first.locator('select').select_option('closed')
    with page.expect_navigation():
        rows.first.locator('button').click()
    page.reload()
    assert rows.first.get_attribute('data-status')=='closed'
    assert rows.first.locator('select').input_value()=='closed'
    for w in (1280,390):
        page.set_viewport_size({'width':w,'height':900})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=f'board-{w}.png',full_page=True)
    print('PASS creation, close, reload and layout at 1280 and 390 px')
    def export():
        response=page.request.get(urljoin(page.url,page.locator('#csv').get_attribute('href')))
        assert response.ok
        return list(csv.reader(response.body().decode('utf-8-sig').splitlines()))[1:]
    page.select_option('.filters select','closed')
    with page.expect_navigation():
        page.click('.filters button')
    visible=[[r.get_attribute('data-id'),r.locator('h3').inner_text(),r.locator('.zone').inner_text(),
              r.locator('option:checked').inner_text()] for r in rows.all()]
    assert len(visible)==2 and visible[0]==[ident,title,'Niño','Cerrada']
    assert all(r[3]=='Cerrada' for r in visible) and visible==export()
    assert visible[1]==['2','Calibrar báscula','Almacén','Cerrada']
    page.set_viewport_size({'width':1280,'height':900})
    page.screenshot(path='closed-desktop.png',full_page=True)
    with page.expect_download() as downloaded:
        page.locator('#csv').click()
    downloaded.value.save_as('closed.csv')
    raw = Path('closed.csv').read_bytes()
    parsed = list(csv.reader(StringIO(raw.decode('utf-8-sig'))))
    assert parsed == [['ID','Título','Zona','Estado'],*visible]
    print('PASS downloaded CSV equals closed screen',visible)
    mobile = browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    mobile.goto(url)
    mobile.locator('.filters select').select_option('closed')
    mobile.locator('.filters button').tap()
    mobile.wait_for_url('**/*status=closed')
    assert mobile.evaluate('navigator.maxTouchPoints>0 && document.documentElement.scrollWidth<=innerWidth')
    assert [r.get_attribute('data-id') for r in mobile.locator('article').all()]==[ident,'2']
    mobile.screenshot(path='closed-mobile.png',full_page=True)
    with mobile.expect_download() as tapped:
        mobile.locator('#csv').tap()
    assert tapped.value.path().read_bytes()==raw
    mobile.close()
    print('PASS mobile tap filter and byte-identical CSV at 390 x 844')
    page.fill('[name=q]','Niño')
    with page.expect_navigation():
        page.click('.filters button')
    assert rows.count()==1 and export()==visible[:1]
    page.fill('[name=q]','Taller')
    with page.expect_navigation():
        page.click('.filters button')
    assert rows.count()==0 and export()==[]
    assert post(title='=1+2',zone='<b>Taller</b>')==200
    page.goto(url)
    assert rows.first.locator('.zone').inner_text()=='<b>Taller</b>'
    assert export()[0][1]=="'=1+2"
    print('PASS combined search, escaped markup and CSV formula prefix')
    browser.close()
