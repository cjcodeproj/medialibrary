"""Regression tests for media reports containing audio albums."""

import unittest
import xml.etree.ElementTree as ET

from media.data.media import Media
from media.fmt.text.media import BriefEntry
from media.validation.core.status import MediaStatus


ALBUM = """
<album xmlns="http://vectortron.com/xml/media/audio">
    <title>Soundtrack</title>
    <catalog><copyright><year>1996</year></copyright></catalog>
</album>
"""
MOVIE = """
<movie xmlns="http://vectortron.com/xml/media/movie">
    <title>Feature</title>
    <catalog><copyright><year>1996</year></copyright></catalog>
</movie>
"""


def make_media(contents):
    """Parse a disc with the supplied content elements."""
    return Media(ET.fromstring(f"""
        <media xmlns="http://vectortron.com/xml/media/media">
            <title><main>Disc</main></title>
            <medium/>
            <contents>{contents}</contents>
        </media>
    """))


class TestMediaReports(unittest.TestCase):
    """Keep album and movie output distinct."""

    def test_album_only(self):
        entry = BriefEntry(make_media(ALBUM))
        self.assertEqual(entry.contents_rep(), '')

    def test_mixed_contents(self):
        movies = BriefEntry(make_media(MOVIE)).contents_rep()
        self.assertIn('Contents > Movies', movies)
        self.assertIn('Feature', movies)
        mixed = BriefEntry(make_media(ALBUM + MOVIE))
        self.assertEqual(mixed.contents_rep(), movies)

    def test_validation_labels(self):
        report = MediaStatus(make_media(ALBUM + MOVIE), 1)._report_content_objects()
        self.assertRegex(report, r'Content: Soundtrack +\(Album\)')
        self.assertRegex(report, r'Content: Feature +\(Movie\)')
