import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import requests
import lines
import main
import remote

url = 'https://example.com/list.txt'


def response(text, status=200):
    return mock.Mock(status_code=status, reason='reason', text=text)


class ParsingTest(unittest.TestCase):
    def test_local_names_and_invalid_entries_are_skipped(self):
        parsed = lines.strip([
            '127.0.0.1 localhost', '::1 ip6-localhost ip6-loopback', '0.0.0.0 0.0.0.0',
            '0.0.0.0 LocalHost.', '[Adblock Plus 2.0]', '||bad.com^$third-party',
            'local=/a.com/1.2.3.4', '0.0.0.0 ad_server.example.com', '||zip^'])
        self.assertEqual(['ad_server.example.com', 'zip'], parsed)


class DownloadTest(unittest.TestCase):
    def test_stdout_output_keeps_logs_on_stderr(self):
        with tempfile.TemporaryDirectory() as folder:
            blocklist = os.path.join(folder, 'blocklist.txt')
            with open(blocklist, 'w'):
                pass
            stdout = io.StringIO()
            stderr = io.StringIO()
            argv = ['manx', '--output', '-', blocklist]
            with mock.patch('sys.argv', argv), \
                    contextlib.redirect_stdout(stdout), \
                    contextlib.redirect_stderr(stderr):
                main.main()
            self.assertIn('# Manx v0.2', stdout.getvalue())
            self.assertIn(':: Initializing', stderr.getvalue())
            self.assertNotIn(':: Initializing', stdout.getvalue())

    def test_failed_downloads_use_last_good_copy(self):
        failures = [requests.ConnectionError(), requests.Timeout(), response('no', 503),
                    response(''), response('\n<!DOCTYPE html>')]
        with tempfile.TemporaryDirectory() as cache:
            with mock.patch('requests.get', return_value=response('a.com\r\nb.com')):
                good = remote.read(url, cache)
            for failure in failures:
                with mock.patch('requests.get', side_effect=[failure]):
                    cached = remote.read(url, cache)
                self.assertEqual(lines.strip(good), lines.strip(cached))

    def test_output_is_unchanged_when_nothing_can_be_loaded(self):
        with tempfile.TemporaryDirectory() as folder:
            blocklist = os.path.join(folder, 'blocklist.txt')
            output = os.path.join(folder, 'out.conf')
            with open(blocklist, 'w') as f:
                f.write(url + '\n')
            with open(output, 'w') as f:
                f.write('previous')
            argv = ['manx', '--cache', folder, '-o', output, blocklist]
            with mock.patch('sys.argv', argv), \
                    mock.patch('requests.get', side_effect=requests.ConnectionError()):
                with self.assertRaises(SystemExit) as stopped:
                    main.main()
            self.assertEqual(1, stopped.exception.code)
            with open(output) as f:
                self.assertEqual('previous', f.read())


if __name__ == '__main__':
    unittest.main()
