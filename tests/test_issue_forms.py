"""The issue form of the installation report keeps what the companion's link relies on.

The integration ha-weishaupt (report.py) and its notification open
`issues/new?template=installation-report.yml&title=...&summary=...`: the file name and the field id `summary` are
part of that link, so they cannot change without a release of the integration.

Run with:
  python3 -m unittest discover -s tests -v
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORM = os.path.join(ROOT, ".github", "ISSUE_TEMPLATE", "installation-report.yml")


class InstallationReportForm(unittest.TestCase):
    def setUp(self):
        with open(FORM, encoding="utf-8") as fh:
            self.text = fh.read()

    def test_fields_the_link_fills_in(self):
        ids = re.findall(r"^    id: (\S+)$", self.text, re.MULTILINE)
        self.assertIn("summary", ids)
        self.assertEqual(len(ids), len(set(ids)))

    def test_the_file_is_asked_for(self):
        self.assertIn("weishaupt-installation-report.json", self.text)
        self.assertRegex(self.text, r"id: attached\n(?:.*\n)*?\s+required: true")

    def test_form_header(self):
        for key in ("name: Installation report", "description:", "body:"):
            self.assertIn(key, self.text)
        self.assertNotRegex(self.text, r"\t")


if __name__ == "__main__":
    unittest.main()
