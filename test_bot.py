import unittest
from unittest.mock import patch
from bot import Session
from agents.prompts import FIELDS
from tools.slides import retrieve

CMD = '/plan 50 | students | English | a@example.org | recall'


class Tests(unittest.TestCase):
    def setUp(self):
        self.s = Session()
        self.s.chunks = {'p1.1':'recall and precision'}
        self.log = []

    def run_cmd(self, text):
        self.s.handle(text,self.log.append)

    def test_bad_file(self):
        self.s.code = 'old'
        self.s.handle('',self.log.append,('broken.pdf',b'bad'))
        self.assertFalse(self.s.code)
        self.assertIn('PDF',self.s.error)

    def test_no_email(self):
        self.run_cmd(CMD.replace('a@example.org',''))
        self.assertIn('email',self.s.error)

    @patch('agents.orchestrator.search',side_effect=TimeoutError)
    def test_outage(self, search):
        self.run_cmd(CMD)
        self.run_cmd('/status')
        self.assertIn('Failed',self.log[-1])
        self.assertIsNone(self.s.code)

    @patch('bot.send')
    @patch('agents.orchestrator.search',return_value={str(i):('url','excerpt') for i in range(3)})
    @patch('agents.orchestrator.generate',return_value=dict.fromkeys(FIELDS,'text [p1.1]'*12))
    def test_approval(self, generate, search, send):
        self.run_cmd(CMD)
        self.assertEqual(generate.call_count,2)
        self.assertIn('45–50 min',self.s.package['report'])
        valid = '/send '+self.s.code
        self.run_cmd('/send wrong')
        send.assert_not_called()
        self.run_cmd(valid)
        self.run_cmd(valid)
        send.assert_called_once_with('a@example.org',self.s.package)

    def test_duplicate(self):
        self.assertEqual(len(retrieve({'p1.1':'one two three','p2.1':'one two three'},'one')),1)
