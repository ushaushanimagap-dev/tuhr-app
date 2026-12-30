"""Calendar recovery and PIN persistence, with simulated Capacitor Preferences."""
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
main = 'hayz-kd-v1'
bak = main+'-bak'
seed = dict(prof=dict(onb=True,ism='Demo',H=2),log=[dict(id='old',a='2026-01-01T00:00',b=None,c='qizil')])
good = json.dumps(seed)
bad = json.dumps(dict(seed,log=None))
errors = []


def start(local, prefs=None, route='kundalik', block=False):
    page = browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
    page.set_default_timeout(5000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""(([local,prefs,block])=>{
      if(!sessionStorage.seeded){
        sessionStorage.seeded='1';
        localStorage.setItem('hayz-tour','1');
        Object.entries(local).forEach(([k,v])=>localStorage.setItem(k,v));
        if(prefs) sessionStorage.prefs=JSON.stringify(prefs);
      }
      if(block){
        const set=Storage.prototype.setItem;
        Storage.prototype.setItem=function(k,v){
          if(k.includes('-corrupt-')) throw Error('quota');
          return set.call(this,k,v);
        };
      }
      if(prefs){
        const data=JSON.parse(sessionStorage.prefs);
        const save=()=>sessionStorage.prefs=JSON.stringify(data);
        window.Capacitor={isNativePlatform:()=>true,Plugins:{Preferences:{
          keys:async()=>({keys:Object.keys(data)}),
          get:async({key})=>({value:data[key]??null}),
          set:async({key,value})=>{
            if(window.diskError&&key==='hayz-pin') throw Error('disk');
            data[key]=value; save();
          },
          remove:async({key})=>{delete data[key]; save();}
        }}};
      }
    })(%s)"""%json.dumps([local,prefs,block]))
    page.goto(html.resolve().as_uri()+'#'+route,wait_until='domcontentloaded')
    if prefs is not None:
        page.wait_for_function('window.TuhrPrefs && !TuhrPrefs.pending')
    page.evaluate("document.querySelector('#opening')?.click()")
    return page


def digits(code):
    for n in code:
        pg.click(f'#tuhrLock [data-d="{n}"]')
    pg.wait_for_function("!document.querySelector('#tuhrLock .lkdots i.on')")


with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    for local,prefs,raw in [
        ({main:bad,bak:good},None,bad),
        ({main:bad,bak:good},{main:json.dumps(dict(seed,log=[]))},bad),
        ({},{main:bad,bak:good},bad),
        ({main:good,bak:'{"log":[null]}'},None,'{"log":[null]}'),
        ({main:bad,bak:'{"notes":[null]}'},{main:good,bak:bad},'{"notes":[null]}'),
    ]:
        pg=start(local,prefs)
        data=pg.evaluate('({...localStorage})')
        assert raw in [v for k,v in data.items() if '-corrupt-' in k],data.keys()
        cal=json.loads(data[main])
        assert cal['log'][0]['id']=='old' and cal['prof']['H']==2
        pg.close()
    pin=json.dumps(dict(s='salt',h='test'))
    pg=start({bak:good},{main:bad,'hayz-pin':pin})
    expect(pg.locator('#tuhrLock')).to_be_visible()
    assert pg.evaluate("localStorage.getItem('hayz-pin')")==pin
    pg.close()
    pg=start({main:bad,bak:good},block=True)
    assert pg.evaluate('k=>localStorage.getItem(k)',main)==bad
    for broken in [{'notes':[None]},{'births':{}},{'prof':[]},{'qz':{'ign':None}},{'log':[{}]}]:
        assert pg.evaluate("""o=>{try{TuhrReadCalendar(JSON.stringify(o));return false;}catch(e){return true}}""",broken)
    pg.close()
    print('OK local and native fallback, damaged snapshots, legacy profile and archive quota')

    for prefs in [None,{main:good}]:
        pg=start({main:good},prefs,'sozlama/xavfsizlik')
        if prefs is None:
            pg.evaluate("""()=>{
              const set=Storage.prototype.setItem, del=Storage.prototype.removeItem;
              Storage.prototype.setItem=function(k,v){
                if(window.diskError&&k==='hayz-pin') throw new DOMException('quota','QuotaExceededError');
                return set.call(this,k,v);
              };
              Storage.prototype.removeItem=function(k){if(!window.diskError||k!=='hayz-pin') del.call(this,k);};
            }""")
        pg.evaluate("window.diskError=true")
        pg.click('[data-p=on]')
        digits('1234')
        digits('1234')
        expect(pg.locator('#tzMsg.bad')).to_contain_text('Ҳимоя ёқилмади')
        assert pg.evaluate("localStorage.getItem('hayz-pin')") is None
        pg.evaluate("window.diskError=false")
        pg.click('[data-p=on]')
        digits('1234')
        digits('1234')
        old=pg.evaluate("localStorage.getItem('hayz-pin')")
        assert old
        pg.evaluate("window.diskError=true")
        pg.click('[data-p=chg]')
        digits('1234')
        digits('5678')
        digits('5678')
        expect(pg.locator('#tzMsg.bad')).to_contain_text('сақланмади')
        assert pg.evaluate("localStorage.getItem('hayz-pin')")==old
        if prefs is not None:
            assert pg.evaluate("JSON.parse(sessionStorage.prefs)['hayz-pin']")==old
        else:
            pg.click('[data-p=off]')
            digits('1234')
            expect(pg.locator('#tzMsg.bad')).to_contain_text('ўчириб бўлмади')
            assert pg.evaluate("localStorage.getItem('hayz-pin')")==old
        pg.close()
    browser.close()
    assert not errors,errors
    print('OK PIN setup, change, deletion failure and native rollback')
