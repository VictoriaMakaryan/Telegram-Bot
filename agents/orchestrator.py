from agents.metrics import refine
import json
import logging
import re
from llm_backend import generate
from agents.prompts import SYSTEM, REVIEW, FIELDS
from tools.web_search import search
from tools.slides import retrieve


def plan(chunks, minutes, audience, language, topic, progress=logging.info):
    evidence = retrieve(chunks, topic)
    if not evidence:
        raise ValueError('No usable text.')
    progress('Searching the web')
    resources = search(topic)
    context = dict(minutes=minutes, audience=audience, language=language,
                   focus=topic, slides=evidence, web={k:v[1] for k,v in resources.items()})
    messages = [dict(role='system',content=SYSTEM.replace('p7.1',next(iter(evidence)))+' Allowed keys: '+', '.join('['+k+']' for k in evidence)),
                dict(role='user',content=json.dumps(context,ensure_ascii=False))]
    progress('Drafting lesson')
    draft = generate(messages, fields=FIELDS)
    progress('Reviewing timing and evidence')
    messages += [dict(role='assistant',content=json.dumps(draft,ensure_ascii=False)),
                 dict(role='user',content=REVIEW)]
    d = generate(messages, fields=FIELDS)
    refine(d, evidence, language, topic)
    if len(d['exercise']) < 100:
        progress('Adding a worked practice task')
        d['exercise'] = generate([dict(role='user',content=f"Write a single short concrete classroom problem and its complete worked answer on {topic} in {language} for {audience}. Use simple numbers if appropriate. Under 100 words. No links.")],max_tokens=350)
    for i,(name,(_,excerpt)) in enumerate(resources.items(),1):
        key = f'resource{i}'
        if 'http' in d[key] or len(d[key])<20:
            d[key] = f'Compare this definition with the lesson during recap. “{excerpt.split(". ")[0]}”'
    if not re.search(r'\[p\d+\.\d+\]',d['summary']):
        terms = lambda t: set(re.findall(r'\w{4,}',t.lower()))
        top = sorted(evidence,key=lambda k:-len(terms(evidence[k]) & terms(d['summary'])))[:3]
        d['summary'] += ' Related slides ' + ' '.join(f'[{k}]' for k in top)
    d['email'] = d['email'].replace('[Your Name]','Teaching Assistant')
    refs = set(re.findall(r'\[(p\d+\.\d+)\]',str(d)))
    if not refs or not refs <= evidence.keys():
        raise ValueError('Slide references failed validation. Retry /plan.')
    lines = ['# '+d['title'], f'{audience} · {minutes} min · {language}']
    for k in FIELDS[1:5]:
        lines.extend(['## '+k.capitalize(),d[k]])
    lines.append('## Lesson sequence')
    start = 0
    for k,percent in zip(FIELDS[5:10],[10,35,55,90,100]):
        end = round(minutes*percent/100)
        lines.append(f'### {start}–{end} min · {k.capitalize()}\n{d[k]}')
        start = end
    lines.append('## Web resources')
    for i,(name,(url,_)) in enumerate(resources.items(),1):
        lines.append(f'{i}. [{name}]({url}) — '+d[f'resource{i}'])
    lines.append('## Slide evidence')
    lines.extend(f'- [{key}] {evidence[key][:180]}…' for key in sorted(refs))
    return dict(subject='Lesson plan — '+' '.join(d['title'].split()),
                body=d['email'], report='\n\n'.join(lines), resources=resources)
