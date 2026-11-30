#!/usr/bin/env python3
"""Apply the sourced pricing expansion and editorial corrections to this release."""
import html
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import site_template as T
DATE='2026-11-30'
data=json.loads((ROOT/'content/competitor-pricing-20261130.json').read_text())
E=html.escape
changed=set()
def p(text):return ''.join('<p>'+E(x)+'</p>' for x in text.split('\n\n'))
def a(url,label):return '<a href="'+E(url,quote=True)+'">'+E(label)+'</a>'
def write(file,text):
 if text==file.read_text():return
 text='\n'.join(x.rstrip() for x in text.splitlines())+'\n'
 if text!=file.read_text():
  file.write_text(text);changed.add('/'+str(file.relative_to(ROOT).parent)+'/')

# Correct the source as well as the build-time transformation. A provider-authored
# commercial comparison must not present itself as an independent assessment.
for f in (ROOT/'compare').rglob('index.html'):
 text=f.read_text()
 text=text.replace('This independent comparison uses','This commercial comparison, published by AE Tax Advisors, uses')
 text=text.replace('AE Tax Advisors is responsible for this independent comparison','AE Tax Advisors publishes this commercial comparison and also offers competing services')
 text=re.sub(r'<aside\b[^>]*aria-label="Editorial accountability"[^>]*>.*?</aside>','<aside class="disclosure" aria-label="Editorial accountability"><strong>Editorial accountability:</strong> AE Tax Advisors publishes this guide and competes for advisory work. <a href="/bios/">Review the firm and advisory team</a>. Confirm current scope with each provider.</aside>',text,flags=re.S)
 text=text.replace('Rainwater CPA (James Rainwater CPA LLC)','Rainwater CPA')
 write(f,text)

# Do not carry an unverified legal-name alias into datasets or future generators.
for f in list((ROOT/'content').rglob('*.json'))+[ROOT/'compare/competitor-pricing/prices.json']:
 text=f.read_text()
 if 'Rainwater CPA (James Rainwater CPA LLC)' in text:
  f.write_text(text.replace('Rainwater CPA (James Rainwater CPA LLC)','Rainwater CPA'))

for slug,d in data['providers'].items():
 route='/compare/'+slug+'-pricing-vs-ae-tax/'
 f=ROOT/route.strip('/')/'index.html';text=f.read_text()
 marker='pricing-depth-20261130'
 text=re.sub(r'<!-- '+marker+r':start -->.*?<!-- '+marker+r':end -->','',text,flags=re.S)
 content=T.section('Current source review and how to use this fee guide',p('Official provider service and engagement sources were reviewed November 30, 2026. A numeric provider fee was not established from the sources used for this guide. Any separately labeled AE comparable-work estimate above is a budgeting aid, not this provider’s quote or a verified price comparison.')+'<ul>'+''.join('<li>'+a(url,label)+'</li>' for url,label in d['sources'])+'</ul>')
 for heading,body in d['sections']:content+=T.section(E(heading),p(body))
 for heading,body in data['common']:content+=T.section(E(heading),p(body))
 content+=T.section('Read the planning work behind the proposal',p(d['case_note'])+'<p>'+a('/case-studies/'+d['case']+'/','Read the documented AE planning story and its limitations')+'</p>')
 block='<!-- '+marker+':start -->'+content+'<!-- '+marker+':end -->'
 # Keep the extended decision guide before the existing related links and CTA.
 anchor=re.search(r'<section\b[^>]*>\s*<div class="container narrow">\s*<h2>Related Reading</h2>',text)
 assert anchor,route
 text=text[:anchor.start()]+block+text[anchor.start():]
 # One guide-navigation landmark is enough; remove the older duplicate research nav.
 text=re.sub(r'<nav class="container narrow" aria-label="[^"]+ research".*?</nav>','',text,count=1,flags=re.S)
 write(f,text)

 # Contextual evidence links on all three buyer intents, without inventing results.
 for suffix in ['alternatives','vs-ae-tax']:
  f=ROOT/'compare'/(slug+'-'+suffix)/'index.html';text=f.read_text();marker='case-evidence-20261130'
  text=re.sub(r'<!-- '+marker+r':start -->.*?<!-- '+marker+r':end -->','',text,flags=re.S)
  block='<!-- '+marker+':start -->'+T.section('Evaluate the work using a relevant planning story',p(d['case_note'])+'<p>'+a('/case-studies/'+d['case']+'/','Read the AE planning story')+' · '+a(route,d['name']+' pricing and complete-cost questions')+'</p>')+'<!-- '+marker+':end -->'
  anchor=T.CTA_BLOCK if T.CTA_BLOCK in text else '</main>'
  write(f,text.replace(anchor,block+anchor,1))

links=[('/compare/'+s+'-pricing-vs-ae-tax/',d['name']+' fee evidence and quote checklist') for s,d in data['providers'].items()]
for route in ['/compare/best-proactive-tax-advisory-firms/','/compare/competitor-pricing/','/case-studies/business-owner-retirement-cash-flow-planning/','/case-studies/dental-practice-business-rental-tax-roadmap/']:
 f=ROOT/route.strip('/')/'index.html';text=f.read_text();marker='scope-priced-shortlist-20261130'
 text=re.sub(r'<!-- '+marker+r':start -->.*?<!-- '+marker+r':end -->','',text,flags=re.S)
 chosen=links if not route.startswith('/case-studies/') else ([links[-1]] if 'dental' in route else links[:3])
 block='<!-- '+marker+':start -->'+T.section('Compare the fee for the work you need',p('Use the planning decisions and records in these guides to request matched proposals. Separate advisory, implementation, preparation and continuing support; a fee estimate is not a provider quote.')+'<ul>'+''.join('<li>'+a(u,l)+'</li>' for u,l in chosen)+'</ul>')+'<!-- '+marker+':end -->'
 anchor=T.CTA_BLOCK if T.CTA_BLOCK in text else '</main>'
 write(f,text.replace(anchor,block+anchor,1))

dates_file=ROOT/'content/reviewed-content-lastmod.json'
dates=json.loads(dates_file.read_text());dates.update({r:DATE for r in changed});dates_file.write_text(json.dumps(dates,indent=2)+'\n')
# Substantive pricing expansions receive a supported modification date in schema.
for slug in data['providers']:
 f=ROOT/'compare'/(slug+'-pricing-vs-ae-tax')/'index.html';t=f.read_text()
 t=re.sub(r'("dateModified"\s*:\s*")[^"]+',lambda m:m[1]+DATE,t)
 t=re.sub(r'(<meta property="article:modified_time" content=")[^"]+',lambda m:m[1]+DATE+'T00:00:00Z',t)
 write(f,t)
(ROOT/'content/competitor-buying-guide-release-20261130.json').write_text(json.dumps({'date':DATE,'pricing_pages':['/compare/'+s+'-pricing-vs-ae-tax/' for s in data['providers']],'changed_pages':sorted(changed)},indent=2)+'\n')
print(json.dumps({'changed_pages':len(changed),'expanded_pricing_guides':len(data['providers'])}))
