"""Run on a freshly seeded local demo instead of smoke.py."""
from urllib.request import build_opener, HTTPCookieProcessor
from urllib.parse import urlencode
from urllib.error import HTTPError
import csv, html, re

client=build_opener(HTTPCookieProcessor())
url='http://127.0.0.1:8080/'
def get(path='',data=None):
    with client.open(url+path,data) as response:
        return response.read().decode('utf-8-sig')
def rows(page):
    return [(i,s,html.unescape(t)) for i,s,t in re.findall(
        r'<article data-id="(\d+)" data-status="(\w+)">.*?<h3>(.*?)</h3>',page,re.S)]
home=get()
token=re.search('name="token" value="(.*?)"',home)[1]
def post(code=200,**args):
    data=dict(token=token,action='create',zone='Niño')
    data.update(args)
    try:
        result=get('',urlencode(data).encode())
    except HTTPError as exc:
        assert exc.code==code,exc.code
        return
    assert code==200
    return result

assert len(rows(home))==4
post(422,title=' ')
post(403,title='test',token='bad')
post(422,action='update',id=1,status='unknown')
assert rows(get())==rows(home)
title='Revisión, zona "Niño"'
created=rows(post(title=title))
assert len(created)==5 and created[0][1:]==('pending',title)
key=created[0][0]
post(action='update',id=key,status='closed')
assert rows(get())[0]==(key,'closed',title)
closed=rows(get('?status=closed'))
export=list(csv.reader(get('?status=closed&csv=1').splitlines()))[1:]
assert len(closed)==2 and all(s=='closed' for _,s,_ in closed)
assert [(i,t) for i,s,t in closed]==[(r[0],r[1]) for r in export]
assert export[0]==[key,title,'Niño','Cerrada']
assert rows(get('?'+urlencode(dict(status='closed',q='Niño'))))==closed[:1]
assert '&lt;b&gt;Zona&lt;/b&gt;' in post(title='=1+2',zone='<b>Zona</b>')
assert list(csv.reader(get('?csv=1').splitlines()))[1][1]=="'=1+2"
print('PASS HTTP validation, CSRF, create, close, reload, search, escaping and CSV',export)
