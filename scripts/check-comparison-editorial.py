#!/usr/bin/env python3
"""Release guard for commercial attribution and the reviewed pricing cohort."""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[1] if len(sys.argv)>1 else 'public')
class MainText(HTMLParser):
 def __init__(self):
  super().__init__();self.stack=[];self.words=[]
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs);parent=self.stack[-1] if self.stack else (False,False)
  main=parent[0] or tag=='main'
  excluded=parent[1] or tag in ('script','style','nav') or 'page-header' in attrs.get('class','') or 'center-text' in attrs.get('class','')
  if tag not in ('meta','link','img','input','br','hr','source','wbr','area','base','col','embed','param','track'):
   self.stack.append((main,excluded))
 def handle_endtag(self,tag):
  if self.stack:self.stack.pop()
 def handle_data(self,text):
  if self.stack and self.stack[-1][0] and not self.stack[-1][1]:self.words.extend(re.findall(r"\b[\w'-]+\b",text))

errors=[];counts={}
for f in (OUT/'compare').rglob('index.html'):
 t=f.read_text()
 if re.search(r'AE Tax Advisors, CPA, leads|This independent comparison uses|responsible for this independent comparison',t):errors.append(str(f)+': misleading editorial attribution')
data=json.loads((ROOT/'content/competitor-pricing-20261130.json').read_text())
for slug,d in data['providers'].items():
 f=OUT/'compare'/(slug+'-pricing-vs-ae-tax')/'index.html';t=f.read_text();p=MainText();p.feed(t)
 counts[slug]=len(p.words)
 if len(p.words)<2000:errors.append(str(f)+': fewer than 2,000 main-content words')
 if 'href="/case-studies/'+d['case']+'/"' not in t:errors.append(str(f)+': missing relevant planning-story link')
 if 'pricing-depth-20261130:start' not in t:errors.append(str(f)+': reviewed expansion missing')
print(json.dumps({'reviewed_pricing_main_words':counts,'errors':errors}))
sys.exit(bool(errors))
