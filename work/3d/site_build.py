"""从离线成品生成在线双视图。站点包只含两个网页以及按需加载的预览图。"""
import os,base64,json,hashlib,re,sys,io
from pathlib import Path
from PIL import Image
src=Path(os.environ['OUT'])
dest=Path(sys.argv[1])
images=dest/'assets';images.mkdir(parents=True,exist_ok=True)
(dest/'model').mkdir(exist_ok=True)
def picture(data,tag):
    key=tag+'-'+hashlib.sha256(data).hexdigest()[:12]+'.jpg'
    (images/key).write_bytes(data)
    return '/assets/'+key
def readpage(name):
    h=(src/name).read_text()
    match=re.search(r'<script [^>]*id="assets"[^>]*>(.*?)</script>',h,re.S)
    data=json.loads(match[1])
    # 原图统一由模型图集提供，两边共用相同地址，有效利用手机浏览器缓存。
    for n,frame in enumerate(data['album'],9):
        f=(src/'室内视角'/('%02d.jpg'%n)).read_bytes()
        frame[1]=picture(f,'view-%02d'%n)
        buf=io.BytesIO()
        im=Image.open(io.BytesIO(f));im.thumbnail((272,170))
        im.save(buf,'JPEG',quality=80)
        frame[2]=base64.b64encode(buf.getvalue()).decode('ascii')
    assets=json.dumps(data,separators=(',',':'),ensure_ascii=False)
    return (h[:match.start(1)]+assets+h[match.end(1):]).replace('<head>', '<head><meta name="robots" content="noindex,nofollow,noarchive"><meta name="referrer" content="no-referrer">',1)
def write(html,path,css):
    icon='<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><rect width="64" height="64" rx="8" fill="#164d43"/><text fill="white" x="32" y="45" text-anchor="middle" font-family="sans-serif" font-weight="600" font-size="37">3F</text></svg>'
    html=html.replace('</head>','<link rel="icon" href="data:image/svg+xml;base64,'+base64.b64encode(icon.encode()).decode()+'"></head>',1)
    html=html.replace('</style>' ,css+'</style>',1)
    assert '@@' not in html and '/Users/' not in html
    (dest/path).write_text(html)
    print(path,round(len(html)/1024/1024,2),'MiB')
walk=readpage('三楼第一人称漫游.html')
walk=walk.replace('</header>','''<a id="modelLink" href="/model/" aria-label="打开整层三维模型"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><path d="m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10"/></svg>整层 3D</a></header>''',1)
write(walk,'index.html','''
#modelLink{position:absolute;left:0;top:76px;min-height:46px;display:flex;align-items:center;gap:8px;border-radius:7px;box-shadow:var(--shadow);background:var(--pine);color:white;text-decoration:none;font-weight:550;padding:0 14px;font-size:14px}
@media(max-width:660px),(max-height:500px){#modelLink{top:63px;font-size:13px;padding:0 11px}}
@media(max-height:420px){#modelLink{left:197px;top:4px}}
''')
model=readpage('三楼互动模型-37视角.html')
def fallback(m):
    f=io.BytesIO()
    thumb=Image.open(io.BytesIO(base64.b64decode(m.group(1))))
    thumb.thumbnail((720,820))
    bg=Image.new('RGB',thumb.size,'#f6f6f0')
    bg.paste(thumb,mask=thumb.getchannel('A') if thumb.mode=='RGBA' else None)
    bg.save(f,'JPEG',quality=85)
    return picture(f.getvalue(),'overview')
model=re.sub('data:image/png;base64,([a-zA-Z0-9+/=]{10000,})',fallback,model)
model=model.replace('<div class="actions">','<div class="actions"><a id="walkLink" href="/">进入漫游</a>',1)
write(model,'model/index.html','''
#photos button{max-width:148px;text-wrap:balance}#prev,#next{min-height:44px}
#walkLink{display:flex;align-items:center;justify-content:space-between;text-decoration:none;border:1px solid #cedbd2;padding:11px 12px;background:#edf2eb;color:#164d43;border-radius:4px;font-weight:550}
#walkLink:after{content:'↗';margin-left:6px}
@media(max-width:760px){.actions{gap:4px}#walkLink,.actions button{display:flex;align-items:center;justify-content:center;white-space:nowrap;font-size:12px;min-height:40px;padding:6px 5px!important;flex:auto}#galleryBtn:after,#locationBtn:after,#walkLink:after{display:none}}
''')
