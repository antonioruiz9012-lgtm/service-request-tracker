"""Run only on a fresh, seeded local demo. Adds two records."""
from playwright.sync_api import sync_playwright
import csv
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
    assert post(title='   ')==422
    assert post(title='test',token='wrong')==403
    assert post(action='update',id='1',status='unknown')==422
    page.reload()
    assert rows.count()==4
    print('PASS invalid title, CSRF and state rejected, still four records')
    title='Revisión, zona "Niño"'
    page.fill('[name=title]',title)
    page.fill('[name=zone]','Niño')
    page.click('.new button')
    assert rows.count()==5 and rows.first.locator('h3').inner_text()==title
    ident=rows.first.get_attribute('data-id')
    rows.first.locator('select').select_option('closed')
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
    page.click('.filters button')
    visible=[[r.get_attribute('data-id'),r.locator('h3').inner_text(),r.locator('.zone').inner_text(),
              r.locator('option:checked').inner_text()] for r in rows.all()]
    assert len(visible)==2 and visible[0]==[ident,title,'Niño','Cerrada']
    assert all(r[3]=='Cerrada' for r in visible) and visible==export()
    print('PASS CSV equals closed screen',visible)
    page.fill('[name=q]','Niño')
    page.click('.filters button')
    assert rows.count()==1 and export()==visible[:1]
    assert post(title='=1+2',zone='<b>Taller</b>')==200
    page.goto(url)
    assert rows.first.locator('.zone').inner_text()=='<b>Taller</b>'
    assert export()[0][1]=="'=1+2"
    print('PASS combined search, escaped markup and CSV formula prefix')
    browser.close()
