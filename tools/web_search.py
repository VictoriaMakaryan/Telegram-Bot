import requests
from urllib.parse import quote

API = 'https://en.wikipedia.org/w/api.php'


def search(topic):
    params = dict(action='query', generator='search', gsrsearch=topic,
                  gsrlimit=8, prop='extracts', exintro=1, explaintext=1,
                  exsentences=2, format='json', formatversion=2)
    r = requests.get(API, params=params, timeout=12,
                     headers={'User-Agent':'AUA-LessonPlanner/1.0 (educational research)'})
    r.raise_for_status()
    pages = sorted(r.json()['query']['pages'], key=lambda p:p['index'])
    results = {}
    for page in pages:
        excerpt = ' '.join(page.get('extract','').split())
        if len(excerpt)>50 and 'may refer to' not in excerpt:
            url = 'https://en.wikipedia.org/wiki/'+quote(page['title'].replace(' ','_'))
            results[page['title']] = (url, excerpt[:400])
    if len(results)<3:
        raise ValueError('Too few sources. Try another topic.')
    return dict(list(results.items())[:3])
