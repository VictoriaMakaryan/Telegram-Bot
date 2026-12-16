import io
import re
from collections import Counter
from pypdf import PdfReader


def parse(data):
    if len(data) > 10_000_000 or not data.startswith(b'%PDF'):
        raise ValueError('Use a PDF under 10 MB.')
    try:
        pdf = PdfReader(io.BytesIO(data))
        if pdf.is_encrypted or len(pdf.pages) > 120:
            raise ValueError
        chunks = {}
        for page, obj in enumerate(pdf.pages, 1):
            words = ' '.join(obj.extract_text().split())
            for start in range(0, len(words), 560):
                part = words[start:start+640]
                if len(part) >= 25:
                    chunks[f'p{page}.{start//560+1}'] = part
        if chunks:
            return chunks
    except Exception:
        pass
    raise ValueError('Need readable text in an unlocked PDF of up to 120 pages.')


def retrieve(chunks, topic):
    def terms(s):
        return set(re.findall(r'\w{3,}', s.lower()))
    freq = Counter(w for s in chunks.values() for w in terms(s))
    query = terms(topic) or set(dict(freq.most_common(10)))
    ranked = sorted(chunks, key=lambda k: -sum(1/freq[w] for w in query & terms(chunks[k])))
    selected = {}
    for key in ranked:
        a = terms(chunks[key])
        if all(len(a & b)/max(1,len(a | b)) < .78 for b in map(terms,selected.values())):
            selected[key] = chunks[key]
        if len(selected) == 7:
            break
    return selected
