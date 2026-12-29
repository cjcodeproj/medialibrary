#!/usr/bin/env python

#
# Copyright 2025 Chris Josephes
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

'''
Keywords module
'''

# pylint: disable=too-few-public-methods
# pylint: disable=consider-using-dict-items

from media.data.nouns import Art, Noun, PersonalName, Place, Group, Entity
from media.general.stringtools import StringTransform
from media.xml.namespaces import Namespaces


def _relevance(value):
    """Parse a keyword or group relevance score."""
    score = int(value)
    if not 1 <= score <= 5:
        raise ValueError('Keyword relevance must be between 1 and 5')
    return score


class Keywords():
    '''
    Main container object for a list of keyword objects
    Main container class is a hash table of arrays, which can get tricky.

    Keywords are either GenericKeyword or ProperNounKeyword objects.
    Invalid keywords are skipped individually, including within groups.

    Every keyword has an integer relevance value to signify importance.
    The values range from 1 (most important) to 5 (least important) with
    the default value being 3.

    All keywords are kept in an array of pools (known as collections
    in the XML schema.  If no collections is defined for a keyword,
    it goes in the 'generic' pool.

    Groups are a feature of the XML schema that allow multiple
    keyword objects to share the same relevance value, or the
    same collection value.
    '''
    def __init__(self, in_kw_element):
        '''Initialize keyword bundle'''
        self.pools = {}
        if in_kw_element is not None:
            self._process(in_kw_element)

    def all(self):
        '''Return all keywords in a sorted array'''
        out = []
        for pool_n in self.pools:
            out.extend(self.pools[pool_n])
        return sorted(out)

    def pool_list(self):
        '''Returns a list of keyword pools'''
        return self.pools.keys()

    def all_by_pools(self):
        '''Returns a dictionary of keywords, ordered by the pool name'''
        out_p = {}
        for pool_n in self.pools:
            out_p[pool_n] = sorted(self.pools[pool_n])
        return out_p

    def _process(self, in_kw_element):
        for child in in_kw_element:
            if Namespaces.ns_strip(child.tag) == 'group':
                self._add_group(child)
            else:
                self._add_keyword(child)

    def _add_keyword(self, child, pool=None, relevance=None):
        tname = Namespaces.ns_strip(child.tag)
        try:
            if tname == 'generic':
                keyword = GenericKeyword(child)
            elif tname == 'properNoun':
                keyword = ProperNounKeyword(child)
            else:
                return
        except ValueError:
            return
        if pool:
            keyword.pool = pool
        if relevance is not None:
            keyword.relevance = relevance
        self._add_to_pool(keyword)

    def _add_to_pool(self, kw_object):
        pool = kw_object.pool
        if pool in self.pools:
            self.pools[pool].append(kw_object)
        else:
            self.pools[pool] = [kw_object]

    def _add_group(self, group_element):
        pool = group_element.get('collection')
        relevance = None
        if 'relevance' in group_element.attrib:
            try:
                relevance = _relevance(group_element.get('relevance'))
            except ValueError:
                # Keep each keyword's own score if the override is invalid.
                pass
        for child in group_element:
            self._add_keyword(child, pool, relevance)


class AbstractKeyword():
    '''
    Parent class that both GenericKeyword and ProperNounKeyword inherit from
    '''
    def __init__(self, in_element):
        if in_element is None:
            raise ValueError('Missing keyword element')
        self.value = ''
        self.sort_value = ''
        self.type = ''
        self.relevance = 3
        self.synonym = None
        self.pool = 'generic'
        self.clarification = None
        self._process_attributes(in_element)

    def _process_attributes(self, in_element):
        if 'relevance' in in_element.attrib:
            self.relevance = _relevance(in_element.attrib['relevance'])
        if 'collection' in in_element.attrib:
            self.pool = in_element.attrib['collection']
        if 'clarification' in in_element.attrib:
            self.clarification = in_element.attrib['clarification']
        if 'synonym' in in_element.attrib:
            self.synonym = in_element.attrib['synonym']

    def detail(self):
        '''
        Return detailed data on the keyword
        '''
        return self.type + '/' + self.value

    def __hash__(self):
        return hash(self.value)

    def __lt__(self, other):
        '''
        Sorting for all keywords is tricier, becase
        the relevance value has to be accounted for. If
        the keyword "banana" has a lower relevance value than
        the keyword "apple", then "banana" comes first in the
        sort evaluation.

        All subclasses of AbstractKeyword should inherit
        this mechanism, and the subclasses should be
        able to compare themselves to one another.
        '''
        if self.relevance == other.relevance:
            return self.sort_value < other.sort_value
        return self.relevance < other.relevance

    def __gt__(self, other):
        if self.relevance == other.relevance:
            return self.sort_value > other.sort_value
        return self.relevance > other.relevance

    def __eq__(self, other):
        if self.relevance == other.relevance:
            return self.sort_value == other.sort_value
        return False


class GenericKeyword(AbstractKeyword):
    '''
    A generic keyword is a simple string that doesn't have any
    unique traits, compared to a ProperNounKeyword.  It's
    value could represent a common noun, or a verb, or
    almost anything.

    It has values for relevance, a synonym string, a
    clarification string, and a pool assignments.

    '''
    def __init__(self, in_element):
        super().__init__(in_element)
        self.value = (in_element.text or '').strip()
        if not self.value:
            raise ValueError('Missing generic keyword text')
        self.sort_value = self.value.casefold()
        self.type = 'generic'

    def __str__(self):
        return self.value


class ProperNounKeyword(AbstractKeyword):
    """A keyword containing a single proper noun."""

    _noun_types = {
        'thing': Noun, 'event': Noun, 'person': PersonalName, 'place': Place,
        'group': Group, 'entity': Entity, 'art': Art,
    }

    def __init__(self, in_element):
        super().__init__(in_element)
        self.type = 'properNoun'
        if len(in_element) != 1:
            raise ValueError('Expected a single proper noun')
        child = in_element[0]
        self.tagtype = Namespaces.ns_strip(child.tag)
        noun_type = self._noun_types.get(self.tagtype)
        if noun_type is None:
            raise ValueError(f'Unknown proper noun: {self.tagtype}')
        if noun_type in (PersonalName, Place):
            if any(not (part.text or '').strip() for part in child):
                raise ValueError('Empty proper noun component')
        elif noun_type in (Group, Entity):
            # These nouns need a word after punctuation is removed for sorting.
            if not StringTransform.no_punc(child.text).strip():
                raise ValueError('Missing sortable name')
        elif not (child.text or '').strip():
            raise ValueError('Missing proper noun text')

        self.value = noun_type(child)
        if not str(self.value).strip():
            raise ValueError('Empty proper noun')
        self.sort_value = self.value.sort_value.casefold()

    def detail(self):
        return self.type + '/' + self.tagtype + '/' + str(self.value)

    def __str__(self):
        return str(self.value)
