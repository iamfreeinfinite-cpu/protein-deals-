import json,os,re,sys,time,smtplib,statistics
import urllib.request as U, urllib.parse as P
from email.message import EmailMessage
from concurrent.futures import ThreadPoolExecutor
S=json.load(open('config.json'));SP='data/state.json'
st=json.load(open(SP)) if os.path.exists(SP) else {}
for k,v in (('deals',[]),('hist',[]),('ph',{}),('alerted',{}),('last',0)):st.setdefault(k,v)
iv=int(S.get('interval_minutes',240))
if os.getenv('FORCE')!='1' and time.time()-st['last']<iv*60-120:print('Not due yet');sys.exit(0)
TF,GM=os.getenv('TINYFISH_API_KEY'),os.getenv('GEMINI_API_KEY')
if not(TF and GM):sys.exit('Missing TINYFISH_API_KEY or GEMINI_API_KEY secret')
if not S.get('products'):sys.exit('No products in config.json')
B0=['MuscleBlaze','HealthKart','Optimum Nutrition','MyProtein','Dymatize','MuscleTech','BSN','Cellucor','Isopure','Ghost','Scitec Nutrition','Universal Nutrition','Nutrex','Rule 1','Transparent Labs','Legion','Garden of Life','Orgain','Vega','Naked Nutrition','AS-IT-IS','Avvatar','Wellcore','Fastandup','Nutrabay','Oziva','Wellbeing Nutrition','The Whole Truth','Pintola','Alpino','Yoga Bar','RiteBite Max Protein','Quaker','Saffola','GNC','Bigmuscles Nutrition']+S.get('xb',[])
stores=S.get('stores') or ['Amazon','Flipkart','Flipkart Minutes','Blinkit','Zepto','Swiggy Instamart','BigBasket','Meesho','Brand websites']
brands='best selling brands' if S.get('all',True) or not S.get('brands') else ', '.join(S['brands'][:6])
def call(url,body=None,h=None):
    h=dict(h or {});d=None
    if body is not None:h['Content-Type']='application/json';d=json.dumps(body).encode()
    with U.urlopen(U.Request(url,data=d,headers=h),timeout=120) as r:return json.loads(r.read())
def search(p):
    try:
        d=call('https://api.search.tinyfish.ai?query='+P.quote(f"buy {p} {brands} price MRP % off {' '.join(stores[:5])} official India"),h={'X-API-Key':TF});print('search ok',p);return p,json.dumps(d)
    except Exception as e:print('search failed',p,e);return p,None
def gem(prompt):
    for i in range(4):
        try:return gem1(prompt)
        except Exception as e:
            if i==3 or not re.search(r'demand|overload|unavailable|429|503|500',str(e),re.I):raise
            print('Gemini busy, retrying');time.sleep(5*(i+1))
def gem1(prompt):
    r=call(f"https://generativelanguage.googleapis.com/v1beta/models/{S.get('model') or 'gemini-3.5-flash-lite'}:generateContent",{'contents':[{'parts':[{'text':prompt}]}],'generationConfig':{'responseMimeType':'application/json','temperature':.1}},{'x-goog-api-key':GM})
    return json.loads(re.sub(r'^```json|```$','',r['candidates'][0]['content']['parts'][0]['text'].strip()))
with ThreadPoolExecutor(3) as ex:res=[x for x in ex.map(search,S['products']) if x[1]]
data={p:j[:4500] for p,j in res};urls={p:list(dict.fromkeys(re.findall(r'https?://[^"\s\\]+',j)))[:4] for p,j in res}
found=[];ps=list(data)
for i in range(0,len(ps),4):
    try:
        out=gem('Search data from TinyFish, keyed by product query. Extract ONLY real current deals where a selling price AND an MRP/original price (or explicit % off) appear in the data. Never guess. Stores of interest: '+', '.join(stores)+'. Return a JSON array of {"q":"<the product query key>","product":"","brand":"","store":"","price":0,"mrp":0,"discount":0,"url":"<direct product link if present>","official":<true if the brand\'s own website>,"authorized":<true if sold or fulfilled by the brand store or an authorized seller>}. Return [] if none.\nDATA:'+json.dumps({p:data[p] for p in ps[i:i+4]}))
        for x in out if isinstance(out,list) else []:
            pc=float(x.get('discount') or 0);pr,mr=float(x.get('price') or 0),float(x.get('mrp') or 0)
            if pr>0 and mr>pr:pc=round((1-pr/mr)*100)
            if pc>=30 and x.get('product') and x.get('store'):found.append({**x,'pc':pc,'price':pr,'mrp':mr})
    except Exception as e:print('read failed',e)
def nk(x):return re.sub(r'[^a-z0-9]','',((x.get('brand') or '')+x['product']).lower())[:40]
m={}
for x in found:
    k=nk(x);e=m.setdefault(k,{'key':k,'product':x['product'],'brand':x.get('brand',''),'price':x['price'],'mrp':x['mrp'],'pct':x['pc'],'stores':[],'auth':False,'q':x.get('q'),'at':int(time.time()*1000)})
    if x['pc']>e['pct']:e.update(pct=x['pc'],price=x['price'],mrp=x['mrp'])
    if x.get('authorized'):e['auth']=True
    if not any(s['n']==x['store'] for s in e['stores']):e['stores'].append({'n':x['store'],'u':x.get('url',''),'official':bool(x.get('official'))})
def grade(e):
    w=[];s=0
    for c,n,t in ((any(z['official'] for z in e['stores']),3,'Sold on the brand’s official website'),(e['auth'],3,'Authorized or brand-fulfilled seller'),(len(e['stores'])>1,2,f"Listed on {len(e['stores'])} stores"),(e['pct']<=65,1,'Discount is believable (65% or less)'),(any(b.lower() in (e['brand'] or '').lower() for b in B0),1,'Brand is on the bestseller list')):
        if c:s+=n;w.append(t)
    e.update(score=s,how=w,ok=s>=6);return e
now=int(time.time()*1000);deals=[]
for e in m.values():
    e['src']=urls.get(e['q'],[]);a=st['ph'].get(e['key'],[]);last=a[-1]['price'] if a else None
    e['drop']=last-e['price'] if last and e['price']<last else 0
    a.append({'t':now,'price':e['price']});st['ph'][e['key']]=a[-400:]
    h=len(a)>=3;e['usual']=max(statistics.median(z['price'] for z in a) if h else e['mrp'],e['price']);e['us']='your tracked usual price' if h else 'MRP'
    deals.append(grade(e))
deals.sort(key=lambda d:-d['pct']);vis=[d for d in deals if d['ok']]
st['deals']=deals;st['hist']=(st['hist']+[{'t':now,'best':vis[0]['pct'] if vis else 0,'count':len(vis)}])[-500:];st['last']=int(time.time())
new=[d for d in vis if d['key'] not in st['alerted'] or d['price']<st['alerted'][d['key']]]
if new:
    body='\n\n'.join(f"{d['pct']}% off · {d['product']}\n{d['price']:.0f} (usual {d['usual']:.0f}) · verified {d['score']}/10\n"+'\n'.join(f"{s['n']}: {s.get('u') or ''}" for s in d['stores']) for d in new[:10]);sub=f'{len(new)} verified protein deals at 30%+ off'
    try:
        u,pw,to=os.getenv('GMAIL_USER'),os.getenv('GMAIL_APP_PASSWORD'),S.get('email_to')
        if u and pw and to:
            msg=EmailMessage();msg['Subject'],msg['From'],msg['To']=sub,u,to if isinstance(to,str) else ', '.join(to);msg.set_content(body)
            with smtplib.SMTP_SSL('smtp.gmail.com',465) as s:s.login(u,pw);s.send_message(msg)
            print('email sent')
        if os.getenv('TG_TOKEN') and os.getenv('TG_CHAT'):call(f"https://api.telegram.org/bot{os.getenv('TG_TOKEN')}/sendMessage",{'chat_id':os.getenv('TG_CHAT'),'text':sub+'\n\n'+body});print('telegram sent')
        for d in new:st['alerted'][d['key']]=d['price']
    except Exception as e:print('alert failed',e)
os.makedirs('data',exist_ok=True);json.dump(st,open(SP,'w'));print('done',len(vis),'verified deals')
