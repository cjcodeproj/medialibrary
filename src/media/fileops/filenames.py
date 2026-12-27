#!/usr/bin/env python

#
# Copyright 2024 Chris Josephes
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
#

'''Filename matching for the directory walker'''

# pylint: disable=too-few-public-methods

import re


class FilenameMatches():
    '''Static data on filename matches'''
    _XML_SUFFIX = r"\.xml(?:\.gz)?$"
    _MEDIA_SUFFIX = r"(-[\d+])?" + _XML_SUFFIX
    Movie_Media = re.compile("-(dvd|bluray|bluray3d|ultrahd|vhs)" +
                             _MEDIA_SUFFIX)
    Music_Media = re.compile("-(audiocd|record)" + _MEDIA_SUFFIX)
    All_Media = re.compile("-(dvd|bluray|bluray3d|ultrahd|vhs|" +
                           "audiocd|record)" + _MEDIA_SUFFIX)
    All_Xml = re.compile(_XML_SUFFIX)
