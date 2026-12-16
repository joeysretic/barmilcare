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
   analytics.string="""(function(){
 if(location.hostname!=='barmilcareservices.com.au')return;
 var key='barmil_analytics_choice';
 function read(){try{return localStorage.getItem(key)}catch(e){return null}}
 function save(v){try{localStorage.setItem(key,v)}catch(e){}}
 function start(){
  if(window.__barmilAnalyticsStarted)return;
  window.__barmilAnalyticsStarted=true;
  window.dataLayer=window.dataLayer||[];
  function gtag(){window.dataLayer.push(arguments)}
  gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
  gtag('js',new Date());
  gtag('config','G-9NKJYHX79L',{send_page_view:false,allow_google_signals:false,allow_ad_personalization_signals:false,page_location:location.origin+'/',page_referrer:'',page_title:'Home'});
  gtag('event','page_view',{page_location:location.origin+'/',page_referrer:'',page_title:'Home'});
  var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=G-9NKJYHX79L';s.referrerPolicy='no-referrer';document.head.appendChild(s);
 }
 function init(){
  var panel=document.createElement('aside');panel.setAttribute('aria-label','Optional website analytics');panel.style.cssText='position:fixed;bottom:12px;left:12px;right:12px;max-width:480px;z-index:9999;background:white;color:#172033;border:1px solid #64748b;border-radius:8px;padding:16px;box-shadow:0 4px 20px #0002;font:16px/1.5 system-ui';
  var msg=document.createElement('p');msg.textContent='Optional Google Analytics measures visits to our homepage using cookies. It is not required to use this website. No enquiry form details are sent.';panel.appendChild(msg);
  function button(label,fn){var b=document.createElement('button');b.type='button';b.textContent=label;b.style.cssText='margin:4px;padding:8px 12px;border:1px solid #475569;border-radius:4px;background:white;color:#172033;cursor:pointer';b.addEventListener('click',fn);panel.appendChild(b)}
  button('Allow analytics',function(){save('yes');panel.remove();start()});
  button('Decline analytics',function(){save('no');panel.remove();if(window.__barmilAnalyticsStarted){window['ga-disable-G-9NKJYHX79L']=true;location.reload()}});
  var settings=document.createElement('button');settings.type='button';settings.textContent='Analytics preferences';settings.style.cssText='display:block;margin:12px auto;padding:8px;background:white;color:#172033;border:1px solid #475569;border-radius:4px';settings.addEventListener('click',function(){document.body.appendChild(panel)});document.body.appendChild(settings);
  if(read()==='yes')start();else if(read()!=='no')document.body.appendChild(panel);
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
