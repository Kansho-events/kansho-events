"""Generate indexable HTML pages from the CMS JSON files. Python standard library only."""
import json, re, shutil, os
from pathlib import Path
from html import escape
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml_escape
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'site'
D={p.stem:json.loads(p.read_text(encoding='utf-8')) for p in (ROOT/'content').glob('*.json')}
def e(v): return escape(str(v or ''),quote=True)
def https(v):
 p=urlparse(str(v or ''))
 if p.scheme!='https' or not p.netloc or p.username or p.password: raise ValueError(f'Lien HTTPS non valide : {v}')
 return str(v)
def image(v):
 v=str(v or '').lstrip('/')
 if not v.startswith('assets/') or '..' in Path(v).parts or not (ROOT/'public'/v).is_file(): raise ValueError(f'Image introuvable : {v}')
 return v
S=D['settings']; C=D['current']
for key in ('booking','facebook','facebook_reviews','instagram'): S[key]=https(S[key])
for x,k in [(S,'logo'),(C,'image')]:x[k]=image(x[k])
if not re.fullmatch(r'[A-Za-z0-9._+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',S['email']):raise ValueError('Adresse e-mail invalide')
if not re.fullmatch(r'\+?[0-9]{7,16}',S['phone']):raise ValueError('Téléphone invalide')
base=S.get('site_url','').strip() or os.environ.get('URL','').strip()
if base:
 base=https(base).rstrip('/')
 p=urlparse(base)
 if p.path or p.query or p.fragment:raise ValueError('Adresse du site : indiquer seulement https://domaine')
extra={}
extra['DETAILS']=''.join(f'<li>{e(x["text"])}</li>' for x in C['details'])
extra['ACTIVITIES']=''.join(f'<article><span aria-hidden="true" class="about-index">{i+1:02d}.</span><h2>{e(x["title"])}</h2><p>{e(x["description"])}</p></article>' for i,x in enumerate(D['about']['activities']))
items=D['events'].get('items') or []
def event(x):
 title=e(x['title']); cover=f'<img class="event-cover" src="{e(image(x["image"]))}" alt="Affiche : {title}" loading="lazy" decoding="async">' if x.get('image') else f'<div class="event-cover event-art" aria-hidden="true"><span>{title}</span></div>'
 link=f'<a class="event-link" href="{e(https(x["link"]))}" target="_blank" rel="noopener noreferrer">Retrouver la présentation originale</a>' if x.get('link') else ''
 return f'<article class="event-card">{cover}<div class="event-copy"><span class="event-date">{e(x["date"])}</span><h3 class="event-title">{title}</h3><p>{e(x["description"])}</p>{link}</div></article>'
extra['EVENTS']=''.join(map(event,items))
def review(x):
 author=e(x['author']); comment=e(x['comment']); n=int(x.get('rating') or 0)
 if not 0<=n<=5:raise ValueError('Note hors limites')
 stars=f'<span class="published-stars" aria-label="{n} sur 5">{"★"*n}{"☆"*(5-n)}</span>' if n else ''
 evt=f'<p class="published-event">{e(x["event"])}</p>' if x.get('event') else ''
 if x.get('image'):
  return f'<figure class="review-photo"><img src="{e(image(x["image"]))}" alt="Capture du témoignage de {author}" loading="lazy" decoding="async"><figcaption><span class="review-source">{author}</span>{stars}{evt}<blockquote class="review-transcript">{comment}</blockquote></figcaption></figure>'
 return f'<article class="published-review"><h3>{author}</h3>{stars}{evt}<blockquote>{comment}</blockquote></article>'
extra['REVIEWS']=''.join(map(review,D['reviews'].get('items') or []))
options=list(dict.fromkeys([C['title']]+[x['title'] for x in items]+['Autre événement Kansho Events']))
extra['EVENT_OPTIONS']='<option value="" disabled selected>Choisir une aventure</option>'+''.join(f'<option>{e(t)}</option>' for t in options)
org={'@context':'https://schema.org','@type':'Organization','name':'Kansho Events','description':'Création et organisation d’expériences immersives : escape games, chasses au trésor et murder parties.','email':S['email'],'telephone':S['phone'],'sameAs':[S['instagram'],S['facebook']],'areaServed':{'@type':'AdministrativeArea','name':'Yonne, France'}}
if base:org.update(url=base+'/',logo=base+'/'+S['logo'])
extra['ORG_JSON']=json.dumps(org,ensure_ascii=False).replace('<','\\u003c')
# Render fully before replacing generated files, so an invalid edit fails safely.
outputs={}; urls=[]
for template in sorted((ROOT/'templates').glob('*.html')):
 path='/' if template.name=='index.html' else '/'+template.name
 url=base+path if base else ''
 extra['HEAD_EXTRA']=f'<link rel="canonical" href="{e(url)}"><meta property="og:url" content="{e(url)}"><meta property="og:image" content="{e(base+"/"+C["image"])}">' if base else ''
 def resolve(m):
  k=m.group(1)
  if k in extra:return extra[k]
  g,f=k.split('.',1);return e(D[g][f])
 outputs[template.name]=re.sub(r'\{\{([\w.-]+)\}\}',resolve,template.read_text(encoding='utf-8'))
 if url:urls.append(url)
if OUT.exists():shutil.rmtree(OUT)
shutil.copytree(ROOT/'public',OUT)
for name,html in outputs.items():(OUT/name).write_text(html,encoding='utf-8')
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /admin/\n'+(f'Sitemap: {base}/sitemap.xml\n' if base else ''),encoding='utf-8')
if urls:(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{xml_escape(u)}</loc></url>\n' for u in urls)+'</urlset>\n',encoding='utf-8')
print(f'{len(outputs)} pages générées. Sitemap : {"oui" if urls else "adresse à renseigner"}.')
