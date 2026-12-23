import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import file
import lines


def build(whitelist, blacklist, omit):
    wl = file.read_whitelist(io.StringIO(whitelist))
    out = io.StringIO()
    file.write(lines.add_syntax(lines.strip(blacklist), wl, omit, 0), out, True, '%Y')
    return out.getvalue().splitlines()


class WhitelistTest(unittest.TestCase):
    blacklist = ['0.0.0.0 patch.com\r', '0.0.0.0 ads.patch.com # inline',
                 '127.0.0.1\tExample.ORG.', '0.0.0.0 notpatch.com']
    whitelist = '  # comment\r\n\r\nPatch.com \r\nexample.org. # inline\r\n'

    def test_w_comments_matches_and_counts_only_active_entries(self):
        out = build(self.whitelist, self.blacklist, False)
        self.assertEqual('# Unique Entries: 1', out[2])
        self.assertEqual(['#local=/patch.com/', '#local=/ads.patch.com/',
                          '#local=/example.org/', 'local=/notpatch.com/'], out[3:])

    def test_W_omits_matches(self):
        out = build(self.whitelist, self.blacklist, True)
        self.assertEqual(['local=/notpatch.com/'], out[3:])

    def test_every_name_on_a_hosts_line_is_checked(self):
        out = build('b.com\n', ['0.0.0.0 a.com  b.com'], True)
        self.assertEqual(['local=/a.com/'], out[3:])


if __name__ == '__main__':
    unittest.main()
