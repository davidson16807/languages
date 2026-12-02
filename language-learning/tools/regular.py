import re

from .dictstores import DictLookup

'''
`regular` expands upon `dictstores` to provide `DictLookup`s 
that fall back to regular patterns of language when a value is missing. 
'''

class RegularInflectionFallbackLookup:
    '''
    `RegularInflection` is a lookup for inflections that falls back to inflecting the lemma of a lexeme
    using inflection of a representative word that shares the same inflection pattern.

    `patterns_for_tags` is a lookup that maps tags to a list of (pattern, representative, replaced) tuples where:
    * `pattern` is a regular expression that must fully match the lemma,
       whose first group captures the portion of the lemma that replaces `replaced`,
    * `representative` is a word with an inflection in `inflection_for_tags`, and
    * `replaced` is the portion of the representative's inflection that is replaced.
    Patterns are attempted in order until an inflection is found.

    `patterns_for_tags` may be a `UniformDictLookup` if the same patterns apply to all tags,
    or a `DictLookup` if patterns only apply to certain tags, such as a script or the gender of a noun.

    `missing` displays in place of the word when no lemma is found. The suggested value is '...'.

    `unmatched` displays before the word when fallback fails when needed. Suggested 
    * superscript ! 'ꜝ'
    * superscript x 'ˣ'

    `inferred` displays before the word when the fallback is used. Suggested values include:
    * asterisk '*' 
    * upper dot '˙'
    * zero-width space '\u200b'
    * the empty string ''
    '''
    def __init__(self, part_of_speech, lemma_for_tags, inflection_for_tags, patterns_for_tags, 
            missing='...', unmatched='ꜝ', inferred='˙'):
        self.part_of_speech = part_of_speech
        self.lemma_for_tags = lemma_for_tags
        self.inflection_for_tags = inflection_for_tags
        self.patterns_for_tags = patterns_for_tags
        self.missing = missing
        self.unmatched = unmatched
        self.inferred = inferred
    def __getitem__(self, tags):
        if tags in self.inflection_for_tags:
            return self.inflection_for_tags[tags]
        elif (tags in self.lemma_for_tags and 
              tags.get('noun-form', 'lexical') not in set('personal interrogative demonstrative'.split())):
            lemma = self.lemma_for_tags[tags]
            patterns = self.patterns_for_tags[tags] if tags in self.patterns_for_tags else []
            for pattern, representative, replaced in patterns:
                match = re.fullmatch(pattern, lemma)
                if match:
                    representative_tags = {**tags, self.part_of_speech: representative}
                    if representative_tags in self.inflection_for_tags:
                        representative_inflection = self.inflection_for_tags[representative_tags]
                        inflection = re.sub(replaced, match.group(1), representative_inflection)
                        return self.inferred + inflection if inflection != lemma else inflection
            return self.unmatched + lemma
        return self.missing
    def __contains__(self, tags):
        return self[tags] != self.missing

class RegularTagpointFallbackLookup:
    '''
    `RegularTagpointFallbackLookup` is a lookup for tagpoints, such as the gender of a noun,
    that returns a tagpoint that is regularly associated with the lemma of a lexeme, such as its ending.
    It returns the value of `tag_lookup` where one exists, and can be composed in place of it.

    `patterns` is a list of (pattern, tagpoint) tuples where:
    * `pattern` is a regular expression that must fully match the lemma, and
    * `tagpoint` is a dictionary of tags that is returned when it does.
    Patterns are attempted in order until one matches.

    `missing` is the tagpoint that is returned when no pattern matches or no lemma is found,
    such as {'gender':'genderless'}, which is chosen so that anything that depends on it displays as missing.
    '''
    def __init__(self, tag_lookup, lemma_for_tags, patterns, missing, unmatched=None):
        self.tag_lookup = tag_lookup
        self.lemma_for_tags = lemma_for_tags
        self.patterns = patterns
        self.missing = missing
        self.unmatched = unmatched if unmatched is not None else missing
    @property
    def name(self):
        return self.tag_lookup.name
    def __call__(self, other):
        '''
        Return the composition of `self` with `other`, as with `DictLookup`,
        except no point of `other` is dropped, since `self` returns a tagpoint for any tags.
        '''
        return DictLookup.__call__(self, other)
    def __getitem__(self, tags):
        if tags in self.tag_lookup:
            return self.tag_lookup[tags]
        elif tags in self.lemma_for_tags:
            lemma = self.lemma_for_tags[tags]
            return next((tagpoint 
                for pattern, tagpoint in self.patterns 
                if re.fullmatch(pattern, lemma)), self.unmatched)
        return self.missing
    def __contains__(self, tags):
        return True

'''
# example:
RegularInflection('verb', 
    {'swim':'nadar'},
    conjugation_lookup,
    UniformDictLookup([
        (r'(.+)gar',         'arrive',   'lle'),        # llegar → llegué
        (r'(.+)zar',         'throw',    'lan'),        # lanzar → lancé
        (r'(.+)zar',         'startle',  'atemori'),
        (r'(.*[^cgziu])ar',  'speak',    'habl'),       # hablar → hablé
        (r'(.*[^cgziu])ar',  'work',     'trabaj'),
        (r'(.+)ger',         'protect',  'prote'),      # proteger → protejo
        (r'(.*[^cgaeo])er',  'eat',      'com'),        # comer → como
        (r'(.*[^cgaeo])er',  'learn',    'aprend'),
        (r'(.*[^cgu])ir',    'suffer',   'sufr'),       # sufrir → sufro
        (r'(.*[^cgu])ir',    'part',     'part'),
    ]),
)
# example where patterns only apply to certain tags:
RegularInflection('noun',
    {('latin','wolf'):'loup', ('ipa','wolf'):'lu'},
    declension_lookup,
    DictLookup('patterns', DictTupleIndexing(['script']), {
        ('latin',): [(r'(.*[^sxz])', 'book', 'livre')], # loup → loups
        ('ipa',):   [(r'(.+)',       'book', 'livʁ')],  # lu   → lu
    }),
)
# example of a gender that falls back to the ending of a lemma:
RegularTagpointFallbackLookup(
    noun_gender_lookup,
    {'wolf':'lupus'},
    [
        (r'.+a',  {'gender':'feminine'}),  # fēmina
        (r'.+us', {'gender':'masculine'}), # lupus
        (r'.+um', {'gender':'neuter'}),    # bellum
    ],
    {'gender':'genderless'},
)
'''
