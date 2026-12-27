# SPDX-License-Identifier: MIT

'''Tests for discovering and loading XML media files.'''

import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from media.fileops.filenames import FilenameMatches
from media.fileops.repo import Repo
from media.xml.namespaces import Namespaces
from media.xml.parser import Parser


class TestRepoCase(unittest.TestCase):
    '''Check filename filtering and parsing in a media repository.'''

    def test_media_patterns(self):
        '''The gzip suffix must not change which media types match.'''
        for suffix in ('.xml', '.xml.gz'):
            movie = 'film-dvd-2' + suffix
            music = 'album-audiocd' + suffix
            with self.subTest(suffix=suffix):
                self.assertRegex(movie, FilenameMatches.Movie_Media)
                self.assertNotRegex(music, FilenameMatches.Movie_Media)
                self.assertRegex(music, FilenameMatches.Music_Media)
                self.assertNotRegex(movie, FilenameMatches.Music_Media)
                self.assertRegex('info' + suffix, FilenameMatches.All_Xml)
                self.assertNotRegex('info' + suffix, FilenameMatches.All_Media)
        self.assertNotRegex('film-dvd.gz', FilenameMatches.All_Xml)
        self.assertNotRegex('film-dvd.xml.gz.bak', FilenameMatches.All_Media)

    def test_mixed_repository(self):
        '''Load plain and gzipped XML together, respecting XML encoding.'''
        xml = ('<?xml version="1.0" encoding="iso-8859-1"?>'
               f'<library xmlns="{Namespaces.ns["media"]}">'
               '<media><title><main>{}</main></title></media></library>')
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'film-dvd.xml').write_bytes(
                xml.format('Film').encode('latin-1'))
            (root / 'album-record.xml.gz').write_bytes(
                gzip.compress(xml.format('Café').encode('latin-1')))
            (root / 'notes.txt.gz').write_bytes(b'not media')
            repo = Repo(directory)
            repo.scan()
            repo.load()
            self.assertCountEqual([str(item) for item in repo.media],
                                  ['Film', 'Café'])

    def test_gzip_relative_include(self):
        '''Resolve XInclude paths relative to the gzipped document.'''
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'item.xml').write_text(
                f'<media xmlns="{Namespaces.ns["media"]}"/>', encoding='utf-8')
            source = root / 'film-dvd.xml.gz'
            source.write_bytes(gzip.compress(
                b'<library xmlns:xi="http://www.w3.org/2001/XInclude">'
                b'<xi:include href="item.xml"/></library>'))
            parser = Parser()
            self.assertEqual(len(parser.load_file(source)), 1)
            self.assertEqual(parser.file_count, 1)
            self.assertEqual(parser.object_count, 1)


if __name__ == '__main__':
    unittest.main()
