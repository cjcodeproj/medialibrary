"""Exercise the media list command with both medium XML formats."""

import contextlib
import io
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from media.general.sorting.organizer import Organizer


LIBRARY = """<library xmlns="http://vectortron.com/xml/media/media">
  <media>
    <title><main>First</main></title>
    <medium><ultrahd/></medium>
  </media>
  <media>
    <title><main>Second</main></title>
    <medium><release><type><ultrahd/></type></release></medium>
  </media>
  <media>
    <title><main>Third</main></title>
    <medium><dvd/></medium>
  </media>
</library>"""


@unittest.skipUnless(hasattr(contextlib, 'chdir'),
                     'The XML parser requires contextlib.chdir')
class TestMediaList(unittest.TestCase):
    """Filter individual records even when they share a file."""

    def list_titles(self, *options):
        """Run the command and extract titles below the two header lines."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, 'collection-dvd.xml')
            path.write_text(LIBRARY, encoding='utf-8')
            output = io.StringIO()
            argv = ['list', '--mediapath', directory, *options]
            with patch('sys.argv', argv), contextlib.redirect_stdout(output):
                runpy.run_module('media.tools.media.list', run_name='__main__')
        return [line.split()[0] for line in output.getvalue().splitlines()[2:]]

    def test_all_media(self):
        """Omitting the option keeps all records."""
        self.assertEqual(self.list_titles(), ['First', 'Second', 'Third'])

    def test_medium(self):
        """Match both XML formats and leave an empty result for no match."""
        self.assertEqual(self.list_titles('--medium', 'UltraHD'),
                         ['First', 'Second'])
        self.assertEqual(self.list_titles('--medium', 'bluray'), [])

    @patch.object(Organizer, 'get_random_sample',
                  side_effect=lambda items, count: items[:count])
    def test_filter_before_sampling(self, sample):
        """Sample the matching records only."""
        self.assertEqual(self.list_titles('--medium', 'dvd', '--random', '1'),
                         ['Third'])
        sample.assert_called_once()
