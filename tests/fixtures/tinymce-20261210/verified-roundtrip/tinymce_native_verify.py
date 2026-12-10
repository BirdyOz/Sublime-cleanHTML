import sublime, sys, importlib.util, json, platform
from pathlib import Path
from bs4 import BeautifulSoup
C=Path(sublime.packages_path())/'CleanHTML';M=Path(sublime.packages_path())/'MD-to-HTML'
clean=sys.modules['CleanHTML.GB-clean-HTML']; md=sys.modules['MD-to-HTML.MD-to-HTML']
spec=importlib.util.spec_from_file_location('tinymce_native_cases', C/'tests/clean_html_cases.py');cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
count=0
for case in cases.CASES:
 if any(k in case for k in ('disable','enable','extra_rules','protect')):continue
 v=sublime.active_window().new_file();v.set_scratch(True);v.run_command('append',{'characters':case['source']})
 v.run_command('clean_html',{'type':case.get('mode','normal'),'no_prettify':True})
 out=v.substr(sublime.Region(0,v.size()))
 assert str(BeautifulSoup(out,'html.parser'))==str(BeautifulSoup(case['expected'],'html.parser')),case['name']
 v.run_command('clean_html',{'type':case.get('mode','normal'),'no_prettify':True})
 assert v.substr(sublime.Region(0,v.size()))==out,case['name']
 v.close();count+=1
source=(C/'tests/fixtures/tinymce-20261210/02-sublime-connected.html').read_text()
v=sublime.active_window().new_file();v.set_scratch(True);v.run_command('append',{'characters':source});v.run_command('clean_html',{'type':'normal','no_prettify':True})
out=v.substr(sublime.Region(0,v.size()));soup=BeautifulSoup(out,'html.parser');assert len(soup.select('[role="tabpanel"][tabindex="0"]'))==3
assert len(soup.select('i'))==5 and soup.get_text().count('\xa0')==6
Path('/tmp/tinymce-native-cleaned-quiz.html').write_text(out);v.close()
settings=sublime.load_settings('MD-to-HTML.sublime-settings').get('mdtohtml')['Bootstrap']
for name in ('Quote-Fancy-Box','Quote-Fancy-Box-LargeText','Interactive-Question'):
 base=dict(settings[name.split('-')[0]]);base.update(base[name]);base.update(name=name,date='10/12/26',year='2026')
 ctx=dict(settings=settings,prefs=settings.get('Prefs',{}),style=name.split('-')[0],framework='Bootstrap',template=base['template'],target=base['splitter'],base_item=base)
 src='> First quotation.\n\nFirst attribution.\n\n> Second quotation.\n\nSecond attribution.' if name.startswith('Quote') else '### Question\n\nChoose.\n\n### Wrong\n\nTry again.\n\n### =Correct\n\nWell done.'
 out=md.render_selection_output(src,ctx);soup=BeautifulSoup(out,'html.parser')
 if name.startswith('Quote'):assert len(soup.select('.gb-bs-content > div.small.text-muted'))==2 and not soup.select('span p')
 else:
  ids=[x['id'] for x in soup.select('[id]')];assert len(ids)==len(set(ids))
 Path('/tmp/tinymce-native-'+name+'.html').write_text(out)
report=dict(sublime_build=sublime.version(),python=platform.python_version(),fixture_commands_twice=count,bridge_quiz=True,native_renderer=['Quote-Fancy-Box','Quote-Fancy-Box-LargeText','Interactive-Question'])
Path('/tmp/tinymce-native-report.json').write_text(json.dumps(report,indent=2));print('TINYMCE NATIVE PASS',report)
