import logging
import os
import re
import secrets
import time
from pathlib import Path
import requests
from dotenv import load_dotenv
from agents.orchestrator import plan
from tools.slides import parse
from tools.web_search import search
from tools.email import send

HELP = """Upload one text PDF (10 MB, 120 pages maximum). Then try
/plan 50 | ML undergraduates | English | teacher@example.org | precision recall classification
Use minutes (10–180), audience, language, recipient and public search terms separated by |. Only search terms go to Wikipedia.
/research topic — search separately
/research — show plan sources
/status — file, stage and latest error
/send CODE — approve the preview and email it once
/start or /help — instructions
One private user, one job at a time. No OCR. Restart clears memory."""


class Session:
    def __init__(self):
        self.name = 'No upload'
        self.chunks = {}
        self.stage = 'Idle'
        self.error = ''
        self.package = self.code = None

    def handle(self, text, reply, file=None):
        def progress(stage):
            self.stage = stage
            logging.info(stage)
            reply(stage)
        cmd, _, args = text.strip().partition(' ')
        try:
            if file:
                self.__init__()
                name, data = file
                self.chunks = parse(data)
                self.name = Path(name).name
                progress(f'Ready • {len(self.chunks)} chunks. Use /plan or /help.')
            elif cmd in ('/start','/help'):
                reply('I turn lecture slides into a lesson and email it with your approval.\n'+HELP)
            elif cmd == '/status':
                reply(f'{self.name} | {self.stage} | {self.error or "No errors"}')
            elif cmd == '/research':
                if args:
                    resources = search(args)
                elif self.package:
                    reply(self.package['report'].split('## Web resources')[-1].split('## Slide evidence')[0])
                    return
                else:
                    raise ValueError('Use /research topic or create a plan.')
                reply('\n\n'.join(f'{k}\n{url}\n{excerpt}' for k,(url,excerpt) in resources.items()))
                self.error = ''
            elif cmd == '/plan':
                self.code = self.package = None
                self.stage = 'Checking inputs'
                if not self.chunks:
                    raise ValueError('Upload a lecture PDF first.')
                parts = [x.strip() for x in args.split('|')]
                if len(parts)!=5 or not all(parts) or max(map(len,parts))>150:
                    raise ValueError('Need minutes | audience | language | email | topic. See /help.')
                minutes, audience, language, self.to, topic = parts
                if not re.fullmatch(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',self.to):
                    raise ValueError('Supply one valid email address.')
                if not minutes.isdecimal() or not 10<=int(minutes)<=180:
                    raise ValueError('Choose 10–180 minutes.')
                self.package = p = plan(self.chunks,int(minutes),audience,language,topic,progress)
                reply(f"To: {self.to}\nSubject: {p['subject']}\n\n{p['body']}\n\nlesson.md\n{p['report']}")
                code = secrets.token_hex(4)
                progress('Awaiting approval')
                reply('Approve this email with /send '+code)
                self.code = code
                self.error = ''
            elif cmd == '/send':
                if not self.code or args != self.code:
                    raise ValueError('Use the approval code from the latest preview.')
                self.code = None
                progress('Sending')
                send(self.to,self.package)
                self.error = ''
                progress('Sent')
            else:
                reply(HELP)
        except Exception as exc:
            logging.warning('Failure in %s (%s)', self.stage,type(exc).__name__)
            self.error = str(exc) if type(exc) is ValueError else 'Check network, local model or service configuration.'
            if self.stage == 'Sending':
                self.error = 'Delivery uncertain. Check inbox before planning again.'
            if cmd == '/plan' or file or self.stage == 'Sending':
                self.stage = 'Failed'
            reply(self.error)


def main():
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    token = os.environ['TELEGRAM_TOKEN']
    owner = int(os.environ['TELEGRAM_USER_ID'])
    base = 'https://api.telegram.org/bot'+token+'/'
    session = Session()

    def api(method, **data):
        res = requests.post(base+method,json=data,timeout=40)
        res.raise_for_status()
        return res.json()['result']

    def reply(message):
        for i in range(0,len(message),2000):
            api('sendMessage',chat_id=owner,text=message[i:i+2000],
                link_preview_options={'is_disabled':True})

    offset = 0
    while True:
        try:
            for update in api('getUpdates',offset=offset,timeout=25):
                offset = update['update_id']+1
                m = update.get('message',{})
                if m.get('chat',{}).get('id') != owner or m.get('from',{}).get('id') != owner:
                    continue
                file = None
                if 'document' in m:
                    session = Session()
                    doc = m['document']
                    if doc.get('file_size',0)>10_000_000:
                        session.error = 'File exceeds 10 MB.'
                        reply(session.error)
                        continue
                    path = api('getFile',file_id=doc['file_id'])['file_path']
                    res = requests.get(f'https://api.telegram.org/file/bot{token}/{path}',timeout=30)
                    res.raise_for_status()
                    file = (doc.get('file_name','slides.pdf'),res.content)
                session.handle(m.get('text',''),reply,file)
        except Exception as exc:
            logging.warning('Telegram transport failure (%s)',type(exc).__name__)
            session.error = 'Telegram request failed. Retry.'
            time.sleep(4)


if __name__ == '__main__':
    main()
