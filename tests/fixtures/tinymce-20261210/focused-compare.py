"""Compare labelled Moodle-saved source against the immutable fixture baseline."""
from pathlib import Path
from collections import Counter
import argparse,json,re,tempfile
from bs4 import BeautifulSoup,Comment,NavigableString
ROOT=Path(__file__).resolve().parent
MARK=re.compile(r'<p\b[^>]*>\s*(BEGIN|END)\s+CASE\s+(TP\d{4})\b.*?</p\s*>',re.I|re.S)
def extract(text):
 result={};opened=None;errors=[]
 for m in MARK.finditer(text):
  kind,cid=m.group(1).upper(),m.group(2).upper()
  if kind=='BEGIN':
   if opened:errors.append('Missing end for '+opened[0])
   if cid in result:errors.append('Duplicate case '+cid)
   opened=(cid,m.end())
  else:
   if not opened or opened[0]!=cid:errors.append('Unmatched end '+cid);continue
   result[cid]=text[opened[1]:m.start()].strip();opened=None
 if opened:errors.append('Missing final end '+opened[0])
 return result,errors

def view(html):
 soup=BeautifulSoup(html,'html.parser')
 def tree(n,pre=False):
  if isinstance(n,Comment):return None
  if isinstance(n,NavigableString):
   text=str(n)
   if not pre and not text.strip(' \t\r\n'):return None
   return ['text',text if pre else re.sub(r'[ \t\r\n]+',' ',text)]
  kids=[v for child in n.children if (v:=tree(child,pre or n.name in ['pre','code'])) is not None]
  return [n.name,sorted((k,sorted(v) if isinstance(v,list) else v) for k,v in n.attrs.items()),kids]
 tags=soup.find_all(True);ids=[n['id'] for n in tags if n.has_attr('id')]
 refs=[]
 for n in tags:
  for attr in ['href','data-target','data-bs-target','aria-controls','aria-labelledby','aria-describedby','for','data-parent','data-bs-parent']:
   if n.has_attr(attr):refs.append([n.name,attr,n[attr]])
 text=re.sub(r'[ \t\r\n]+',' ',soup.get_text()).strip(' \t\r\n')
 return dict(tree=[x for n in soup.contents if (x:=tree(n)) is not None],tags=dict(Counter(n.name for n in tags)),ids=sorted(ids),duplicates=sorted(k for k,v in Counter(ids).items() if v>1),classes=dict(Counter(c for n in tags for c in n.get('class',[]))),references=refs,text=text,nbsp=text.count('\xa0'),zwsp=text.count('\u200b'),comments=len(soup.find_all(string=lambda t:isinstance(t,Comment))))
def compare(baseline,saved):
 before,be=extract(baseline);after,ae=extract(saved);results=[]
 for cid,source in before.items():
  if cid not in after:results.append(dict(id=cid,state='missing-case'));continue
  a,b=view(source),view(after[cid]);changes={}
  for key in ['tags','ids','classes','references','text','nbsp','zwsp','comments']:
   if a[key]!=b[key]:changes[key]={'before':a[key],'after':b[key]}
  if a['tree']!=b['tree'] and not changes:changes['structure_or_attributes']='Changed; inspect raw before/after'
  results.append(dict(id=cid,state='changed' if changes else 'unchanged',changes=changes))
 return dict(summary=dict(baseline_cases=len(before),saved_cases=len(after),unchanged=sum(x['state']=='unchanged' for x in results),changed=sum(x['state']=='changed' for x in results),missing=sum(x['state']=='missing-case' for x in results),unexpected_cases=sorted(set(after)-set(before)),marker_errors=be+ae),cases=results)
def self_test():
 baseline=(ROOT/'00-all-fixtures.html').read_text();r=compare(baseline,baseline)
 assert not r['summary']['changed'] and not r['summary']['missing'] and not r['summary']['marker_errors']
 cases,_=extract(baseline);cid=next(k for k,v in cases.items() if '<span class="gt-icon"></span>' in v)
 changed=baseline.replace(cases[cid],cases[cid].replace('<span class="gt-icon"></span>','',1),1)
 r=compare(baseline,changed);assert next(x for x in r['cases'] if x['id']==cid)['state']=='changed'
 assert r['summary']['changed']==1 and r['summary']['missing']==0
 # Missing marker pairs and ARIA/target changes must also be reported.
 altered=baseline.replace('END CASE '+cid,'END LOST '+cid,1);r=compare(baseline,altered);assert r['summary']['marker_errors']
 refcid=next(k for k,v in cases.items() if 'aria-controls=' in v)
 altered=baseline.replace(cases[refcid],cases[refcid].replace('aria-controls="','aria-controls="changed-',1),1)
 r=compare(baseline,altered);assert 'references' in next(x for x in r['cases'] if x['id']==refcid)['changes']
 print('Comparator verified: self baseline unchanged; empty-tag loss, broken markers and changed ARIA targets detected.')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('saved',nargs='?',type=Path);p.add_argument('--baseline',type=Path,default=ROOT/'00-all-fixtures.html');p.add_argument('--output',type=Path);p.add_argument('--self-test',action='store_true');a=p.parse_args()
 if a.self_test:self_test();return
 if not a.saved:p.error('Supply Moodle saved HTML as a UTF-8 file, or use --self-test')
 result=compare(a.baseline.read_text(),a.saved.read_text());out=a.output or a.saved.with_name(a.saved.stem+'-comparison.json');out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 md=out.with_suffix('.md');lines=['# TinyMCE source comparison','',json.dumps(result['summary'],ensure_ascii=False),'','Differences are observations, not automatic failures. Baseline IDs/ARIA, empty-tag loss, guards, text and comments are reported separately. Indentation-only text and attribute ordering are ignored; PRE/CODE text is retained.','', '| Case | State | Changed areas |','|---|---|---|']
 for row in result['cases']:
  if row['state']!='unchanged':lines.append('| '+row['id']+' | '+row['state']+' | '+', '.join(row.get('changes',{}))+' |')
 md.write_text('\n'.join(lines)+'\n');print(json.dumps(result['summary'],indent=2));print('Reports:',out,md)
 if result['summary']['marker_errors'] or result['summary']['missing']:raise SystemExit(2)
if __name__=='__main__':main()
