"""Run real parsing, search and inference with simulated chat and mail transport."""
import os
import sys
import time
from pathlib import Path
from unittest.mock import patch
from bot import Session

if __name__ == '__main__':
    start = time.monotonic()
    s = Session()
    pdf = Path(sys.argv[1])
    print('Upload •',pdf.name)
    s.handle('',print,(pdf.name,pdf.read_bytes()))
    command = '/plan 50 | ML undergraduates | English | teacher@example.org | precision recall classification'
    print(command)
    s.handle(command,print)
    assert s.code, s.error
    print('/research')
    s.handle('/research',print)
    with patch.dict(os.environ,SMTP_USER='assistant@example.org',SMTP_PASSWORD='demo',SMTP_HOST='localhost'), patch('tools.email.smtplib.SMTP_SSL') as smtp:
        print('/send',s.code)
        s.handle('/send '+s.code,print)
        outbox = smtp.return_value.__enter__.return_value.send_message
        outbox.assert_called_once()
        msg = outbox.call_args.args[0]
        assert next(msg.iter_attachments()).get_payload(decode=True).decode()==s.package['report']
        print('Simulated outbox •',msg['To'],msg['Subject'],'+ lesson.md')
    Path('demo_output.md').write_text(s.package['report']+'\n\n## Email\n\n'+s.package['body'])
    print('Seconds',round(time.monotonic()-start,2))
