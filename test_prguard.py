import contextlib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import prguard as p


class Tests(unittest.TestCase):
    def test_hunks(self):
        self.assertEqual(p.added('+++ b/x.py\n@@ -1 +1,2 @@\n-a\n+b\n+c\n@@ -7 +8 @@\n z\n+d'), {1, 2, 9})

    def test_unchanged(self):
        self.assertFalse(list(p.inspect_source('def f(a=[]):\n    return a', {2})))

    def test_mutable(self):
        self.assertEqual(next(p.inspect_source('def f(*, a={}): pass', {1}))[1], 'Shared default')

    def test_sort(self):
        self.assertFalse(list(p.inspect_source('items.sort()', {1})))
        self.assertTrue(list(p.inspect_source('x = items.sort()', {1})))

    def test_none(self):
        self.assertFalse(list(p.inspect_source('x is None', {1})))
        self.assertTrue(list(p.inspect_source('x is 10', {1})))

    def test_division(self):
        self.assertEqual(next(p.inspect_source('x = 30 / 0', {1}))[1], 'Zero divisor')

    def test_syntax(self):
        self.assertEqual(next(p.inspect_source('def f(', {1}))[1], 'Syntax')

    def test_ai(self):
        with patch.dict(os.environ, PRGUARD_ENDPOINT='https://example.invalid/chat', PRGUARD_MODEL='demo'), \
                patch('urllib.request.urlopen') as post:
            items = [dict(line=n, issue='check', fix='change', test='verify') for n in (1, 2, 99)]
            message = dict(content=json.dumps(dict(findings=items)))
            post.return_value.__enter__.return_value.read.return_value = json.dumps(dict(choices=[dict(message=message)]))
            report = p.review([('a.py', 'a=1\nb=2', {2})], p.ask)
            self.assertEqual([f['line'] for f in report['findings']], [2])
            self.assertNotIn('a=1', post.call_args.args[0].data.decode())

    def test_fallback(self):
        def offline(batch):
            raise TimeoutError()
        report = p.review([('x.py', 'x=3/0', {1})], offline)
        self.assertTrue(report['notes'])
        self.assertEqual(len(report['findings']), 1)

    def test_real_diff(self):
        with tempfile.TemporaryDirectory() as root, contextlib.chdir(root):
            def git(*args):
                subprocess.run(['git','-c','user.name=Test','-c','user.email=test@example.invalid',*args],check=True)
            git('init','-q')
            path = Path('test file.py')
            path.write_text('def f(a=[]):\n    return a\n')
            git('add','.')
            git('commit','-qm','base')
            path.write_text('def f(a=[]):\n    return a.sort()\n')
            git('commit','-qam','change')
            report = p.review(p.changes('HEAD~1','HEAD'))
            self.assertEqual([f['line'] for f in report['findings']], [2])
