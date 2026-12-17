from pathlib import Path
import json,re,shutil
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parent.parent
out=root/'dist'; source=root/'.audit-production'
manifest=json.loads((out/'.vite/manifest.json').read_text())
entry=manifest['index.html']['file']
for file in source.rglob('*'):
 if not file.is_file():continue
 rel=file.relative_to(source)
 if file.suffix=='.html':
  if file.name=='netlify-forms.html':continue
  soup=BeautifulSoup(file.read_text(encoding='utf-8'),'html.parser')
  if not soup.body:continue
  scripts=[str(s) for s in soup.body.find_all('script')]
  for s in soup.body.find_all('script'):s.extract()
  body=''.join(str(c) for c in soup.body.contents)
  soup.body.clear()
  wrapper=soup.new_tag('div',id='root')
  child=soup.new_tag('div',attrs={'class':'site-page'})
  child.append(BeautifulSoup(body,'html.parser'))
  wrapper.append(child)
  soup.body.append(wrapper)
  # Original interactive behaviors (mobile navigation, form submission) remain intact.
  for script in scripts:soup.body.append(BeautifulSoup(script,'html.parser'))
  entry_tag=soup.new_tag('script',type='module',src='/'+entry)
  soup.body.append(entry_tag)
  # Analytics is deliberately limited to the public homepage and explicit opt-in.
  if str(rel)=='index.html':
   analytics=soup.new_tag('script')
   # Prevent referral headers from exposing homepage URL parameters.
   referrer=soup.new_tag('meta',attrs={'name':'referrer','content':'no-referrer'})
   soup.head.append(referrer)
   analytics.string="""(function(){
 'use strict';
 var production=location.protocol==='https:'&&location.hostname==='barmilcareservices.com.au';
 var preview=location.protocol==='https:'&&location.hostname==='ga4-privacy-safe-preview.barmilcare.pages.dev';
 var productionTrackingEnabled=false; // Enable only after documented business privacy approval.
 if((production&&!productionTrackingEnabled)||(!production&&!preview)||location.pathname!=='/')return;
 var key='barmil_analytics_choice_v2',id='G-9NKJYHX79L',started=false;
 function read(){try{return localStorage.getItem(key)}catch(e){return null}}
 function save(v){try{localStorage.setItem(key,v);return localStorage.getItem(key)===v}catch(e){return false}}
 function cleanVisit(){return location.pathname==='/'&&!location.search&&!location.hash&&(!document.referrer||document.referrer===location.origin+'/')}
 function clearCookies(){
  document.cookie.split(';').forEach(function(pair){
   var name=pair.trim().split('=')[0];
   if(!/^_ga(?:_|$)/.test(name))return;
   ['',location.hostname,'.'+location.hostname].forEach(function(domain){
    document.cookie=name+'=; Max-Age=0; Path=/; Secure; SameSite=Lax'+(domain?'; Domain='+domain:'');
   });
  });
 }
 function disable(){if(production)window['ga-disable-'+id]=true;clearCookies()}
 function stop(){disable();if(started)location.reload()}
 function start(){
  if(started||read()!=='yes'||!cleanVisit())return;
  started=true;
  var queue=preview?[]:(window.dataLayer=window.dataLayer||[]);
  var target=preview?'PREVIEW-NO-NETWORK':id;
  function gtag(){queue.push(arguments)}
  if(production)window['ga-disable-'+id]=false;
  gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
  gtag('js',new Date());
  var page={page_location:location.origin+'/',page_referrer:'',page_title:'Home'};
  gtag('config',target,Object.assign({send_page_view:false,allow_google_signals:false,allow_ad_personalization_signals:false,cookie_expires:7776000,cookie_update:false},page));
  gtag('event','page_view',page);
  if(preview){
   var log=document.createElement('script');log.type='application/json';log.id='barmil-preview-analytics-log';log.textContent=JSON.stringify(queue.map(function(a){return Array.from(a)}));document.body.appendChild(log);
  }else{
   var script=document.createElement('script');script.async=true;script.src='https://www.googletagmanager.com/gtag/js?id='+id;script.referrerPolicy='no-referrer';document.head.appendChild(script);
  }
 }
 function init(){
  var style=document.createElement('style');
  style.textContent='#barmil-analytics-panel{position:fixed;bottom:12px;left:12px;right:12px;max-width:480px;max-height:calc(100% - 96px);overflow:auto;z-index:9999;background:white;color:#172033;border:1px solid #64748b;border-radius:8px;padding:16px;box-shadow:0 4px 20px #0002;font:16px/1.5 system-ui} #barmil-analytics-panel button,#barmil-analytics-settings{margin:4px;padding:8px 12px;border:1px solid #475569;border-radius:4px;background:white;color:#172033;cursor:pointer;font:inherit} #barmil-analytics-settings{display:block;margin:12px auto} @media(max-width:850px){#barmil-analytics-panel{bottom:76px}#barmil-analytics-settings{margin-bottom:84px}}';
  document.head.appendChild(style);
  var panel=document.createElement('aside');panel.id='barmil-analytics-panel';panel.setAttribute('aria-label','Optional website analytics');
  var msg=document.createElement('p');msg.textContent='Optional Google Analytics measures eligible homepage visits using cookies and device information. A visit to a disability support website may suggest an interest in these services. Google may process data outside Australia. Declining will not affect your access to services.';panel.appendChild(msg);
  var more=document.createElement('a');more.href='/privacy';more.textContent='Privacy information';panel.appendChild(more);
  var status=document.createElement('p');status.setAttribute('role','status');panel.appendChild(status);
  if(preview){var note=document.createElement('p');note.textContent='Preview test only — no data is sent to Google.';panel.appendChild(note)}
  function button(label,fn){var b=document.createElement('button');b.type='button';b.textContent=label;b.addEventListener('click',fn);panel.appendChild(b)}
  var settings=document.createElement('button');settings.type='button';settings.id='barmil-analytics-settings';settings.textContent='Analytics preferences';
  function close(){panel.remove();settings.setAttribute('aria-expanded','false')}
  function open(){status.textContent=read()==='yes'?'Current choice: allowed.':read()==='no'?'Current choice: declined.':'';document.body.appendChild(panel);settings.setAttribute('aria-expanded','true')}
  button('Allow analytics',function(){if(save('yes')){close();start();settings.focus()}else{status.textContent='Your browser could not save your choice. Analytics remains off.'}});
  button('Decline analytics',function(){if(!save('no')){status.textContent='Your browser could not save your choice. Analytics is disabled for this visit.';disable();return}close();stop();settings.focus()});
  settings.setAttribute('aria-expanded','false');settings.addEventListener('click',function(){if(panel.isConnected)close();else open()});document.body.appendChild(settings);
  if(read()==='yes')start();else{disable();if(read()!=='no')open()}
  window.addEventListener('storage',function(e){if((e.key===key||e.key===null)&&read()!=='yes'){close();stop()}});
  window.addEventListener('pageshow',function(e){if(e.persisted&&read()!=='yes')stop()});
  window.addEventListener('hashchange',function(){if(started&&!cleanVisit())stop()});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();"""
   soup.body.append(analytics)
  dest=out/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  dest.write_text(str(soup),encoding='utf-8')
 else:
  dest=out/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(file,dest)
# Vite's hashed CSS bundle contains the original stylesheet imported in React.
# Also retain original /styles.css, which is referenced by pre-rendered pages.
print('Finished production prerender with',len(list(out.rglob('index.html'))),'index routes; Vite bundle:',entry)
