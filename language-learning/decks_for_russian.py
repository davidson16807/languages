import time

start_time = time.time()

from tools.labels import TermLabelEditing
from tools.parsing import TermParsing
from tools.dictstores import DictSpace, UniformDictLookup, NestedDictLookup, DictLookup
from tools.regular import RegularInflectionFallbackLookup, RegularTagpointFallbackLookup
from tools.dictbundles import DictBundles
from tools.indexing import DictTupleIndexing
from tools.languages import Language
from tools.orthography import Orthography
from tools.nodemaps import (
    ListTools, ListGrammar, ListSemantics,
    RuleTools, RuleFormatting, RuleSyntax, 
)
from tools.cards import DeckGeneration
from tools.terms import (
    LanguageSpecificTextDemonstration, LanguageSpecificEmojiDemonstration, 
    card_formatting,
    tsv_parsing,
    noun_lemma_annotation, noun_lemma_population,
    verb_lemma_annotation, verb_lemma_population,
    finite_annotation,
    pronoun_annotation, lexical_noun_annotation, possessive_pronoun_annotation, 
    conjugation_population, declension_population, 
    case_usage_annotation, mood_usage_annotation, aspect_usage_annotation,
    case_usage_population, mood_usage_population, aspect_usage_population,
    terms_from_termaxis,
    tag_defaults, 
    parse_any,
    write, 
    emoji_casts,
    template_verb_whitelist,
    template_dummy_lookup,
    noun_gender_animacy_annotation, noun_gender_animacy_population,
    template_tree_lookup,
    noun_template_whitelist,
)
from languages.english import native_english_demonstration

label_editing = TermLabelEditing()
dict_bundles = DictBundles()
deck_generation = DeckGeneration()
list_tools = ListTools()
rule_tools = RuleTools()

# TERMS #

foreign_terms_from_termaxis = {
    **terms_from_termaxis,
    **parse_any.terms_from_termaxis('''
        gender :  masculine feminine neuter
        animacy:  animate inanimate
        number :  singular plural
        motion :  approached acquired associated departed leveraged surpassed
        progress: atelic
        tense  :  present past future
        voice  :  active
        mood   :  indicative imperative
        role   :  agent patient stimulus location possessor interior surface presence aid lack interest time company
        subjectivity: subject addressee direct-object adnominal indirect-object adverbial
    '''),
    **parse_any.tokens_from_token('''
        adjective: new blue tall good big
        noun : job bathhouse line movie writer hero comment building place sea bone mouse man
        verb : give eat live call go write read return draw spit dance be-able 
            bake carry lead sweep row steal convey climb wash beat wind 
            pour drink sew swim pass-for speak love catch sink feed ask pay forgive
    '''),
}

foreign_termaxis_from_term = dict_bundles.map_from_bundle(foreign_terms_from_termaxis)

parse = TermParsing(foreign_termaxis_from_term)

defaults = DictSpace(
    'defaults',
    DictTupleIndexing([]),
    {
        **tag_defaults,
        'noun':'man',
    }
)

# annotations whose blank cells stand only for the terms of this language,
# so that inflections are not indexed for every possible term
finite_annotation = finite_annotation.restrict(foreign_terms_from_termaxis)
pronoun_annotation = pronoun_annotation.restrict(foreign_terms_from_termaxis)
possessive_pronoun_annotation = possessive_pronoun_annotation.restrict(foreign_terms_from_termaxis)
lexical_noun_annotation = lexical_noun_annotation.restrict(foreign_terms_from_termaxis)

# LANGUAGES #

foreign_language = Language(
    ListSemantics(
        case_usage_population.index(
            case_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/slavic/russian/case-usage.tsv'))),
        mood_usage_population.index(
            mood_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/slavic/russian/mood-usage.tsv'))),
        aspect_usage_population.index(
            aspect_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/aspect-usage.tsv'))),
    ),
    ListGrammar(
        RegularInflectionFallbackLookup('verb',
            NestedDictLookup(
                DictLookup('verb lemmas', DictTupleIndexing(['script']), {
                    ('cyrillic',): verb_lemma_population.index(
                        verb_lemma_annotation.annotate(
                            tsv_parsing.rows('data/inflection/indo-european/slavic/russian/verb-lemmas.tsv'))),
                })),
            NestedDictLookup(
                conjugation_population.index([
                    *finite_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/slavic/russian/conjugations.tsv')),
                ])),
            DictLookup('verb patterns', DictTupleIndexing(['script']), {
                ('cyrillic',): [
                    (r'(.*)а́ть',   'read',    'чит'), # 1st conjugation
                    (r'(.*)ну́ть',  'return',  'вер'), # 1st conjugation
                    (r'(.*)ова́ть', 'draw',    'рис'), # 1st conjugation
                    (r'(.*)ева́ть', 'spit',    'пл'),  # 1st conjugation
                    (r'(.*)очь',   'spit',    'м'),   # 1st conjugation
                    (r'(.*)ечь',   'bake',    'п'),   # 1st conjugation
                    (r'(.*)сти́',   'carry',   'не'),  # 1st conjugation
                    (r'(.*)асть',  'steal',   'кр'),  # 1st conjugation
                    (r'(.*)зти́',   'convey',  'ве'),  # 1st conjugation
                    (r'(.*)зть',   'climb',   'ле'),  # 1st conjugation
                    (r'(.*)ыть',   'wash',    'м'),   # 1st conjugation
                    (r'(.*)ить',   'beat',    'б'),   # 1st conjugation
                    (r'(.*)лыть',  'swim',    'п'),   # 1st conjugation
                    (r'(.*)оси́ть', 'ask',     'пр'),  # 2nd conjugation
                    (r'(.*)зи́ть',  'convey',  'во'),  # 2nd conjugation
                    (r'(.*)ти́ть',  'pay',     'пла'), # 2nd conjugation
                    (r'(.*)ди́ть',  'go',      'хо'),  # 2nd conjugation
                    (r'(.*)сти́ть', 'forgive', 'про'), # 2nd conjugation
                ],
            })),
        RegularInflectionFallbackLookup('noun',
            NestedDictLookup(
                DictLookup('noun lemmas', DictTupleIndexing(['script']), {
                    ('cyrillic',): noun_lemma_population.index(
                        noun_lemma_annotation.annotate(
                            tsv_parsing.rows('data/inflection/indo-european/slavic/russian/noun-lemmas.tsv'))),
                })),
            NestedDictLookup(
                declension_population.index([
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/slavic/russian/lexical-noun-declensions.tsv')),
                    *pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/slavic/russian/pronoun-declensions.tsv')),
                ])),
            DictLookup('noun patterns', DictTupleIndexing(['script']), {
                ('cyrillic',): [
                    (r'(.*)а', 'work',      'рабо́т'), # 1st declension
                    (r'(.*)я', 'bathhouse', 'ба́н'),   # 1st declension
                    (r'(.*)о', 'place',     'ме́ст'),  # 2nd declension, neuter
                    (r'(.*)е', 'sea',       'мо́р'),   # 2nd declension, neuter
                    (r'(.*)ь', 'path',      'пут'),   # 3rd declension
                    (r'(.*[бвдзлмнпрстф])', 'movie', 'фи́льм'), # 2nd declension, masculine
                ],
            })),
        RegularInflectionFallbackLookup('noun',
            NestedDictLookup(
                DictLookup('adjective lemmas', DictTupleIndexing(['script']), {
                    ('cyrillic',): noun_lemma_population.index(
                        noun_lemma_annotation.annotate(
                            tsv_parsing.rows('data/inflection/indo-european/slavic/russian/adjective-lemmas.tsv'))),
                })),
            NestedDictLookup(
                declension_population.index([
                    *possessive_pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/slavic/russian/pronoun-possessives.tsv')),
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/slavic/russian/adjective-agreements.tsv')),
                ])),
            DictLookup('adjective patterns', DictTupleIndexing(['script']), {
                ('cyrillic',): [
                    (r'(.*)ый', 'new',  'но́в'),   
                    (r'(.*)ий', 'blue', 'си́н'),   
                    (r'(.*)о́й', 'big',  'больш'), 
                ],
            })),

    ),
    RuleSyntax(
        parse_any.tokens('adposition det adj n np clause'),
        parse_any.terms('subject verb direct-object indirect-object adverbial'),
    ),
    {'language-type':'foreign'},
    list_tools,
    rule_tools,
    RuleFormatting(),
    substitutions = []
)

# DEMONSTRATIONS #

contractions = [
    (r'\b(к|в) мне\b', r'\1о мне'),
    (r'\bо мне\b', 'обо мне'),
    (r'\bс мной\b', 'со мной'),
]

foreign_demonstration = LanguageSpecificTextDemonstration(
    Orthography('cyrillic', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_focus,
    [('∅',''), ('-',''), *contractions]
)

transliteration = parse_any.tokenpoints('''
    ае      aye
    ее      eye
    ёе      ёye
    ие      iye
    йе      yye
    ье      'ye
    ъе      "ye
    #^е     ye

    аё      ayё
    её      eyё
    ёё      ёyё
    иё      iyё
    йё      yyё
    ьё      'yё
    ъё      "yё
    #^ё     yё

    ай      аy·
    уй      уy·
    ый      ыy·
    эй      эy·

    аэ      ae
    еэ      ee
    ёэ      ёe
    иэ      ie
    йэ      ye
    ьэ      'e
    ъэ      "e

    ыа      y·а
    ыу      y·у
    ыы      y·ы
    ыэ      y·э

    аы      a·y
    еы      e·y
    ёы      ё·y
    иы      i·y
    йы      y·y
    ьы      '·y
    ъы      "·y

    а       a
    б       b
    в       v
    г       g
    д       d
    е       e
    ё       ё
    ж       zh
    з       z
    и       i
    й       y
    к       k
    л       l
    м       m
    н       n
    о       o
    п       p
    р       r
    с       s
    т       t
    у       u
    ф       f
    х       kh
    ц       ts
    ч       ch
    ш       sh
    щ       shch
    ъ       "
    ы       y
    ь       '
    э       ·e
    ю       yu
    я       ya
    тс      t·s
    шч      sh·ch

    ∅
    -
    ''')

transliterated_demonstration = LanguageSpecificTextDemonstration(
    Orthography('cyrillic', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_side_note,
    # [('∅',''), ('-','')]
    [*contractions, *transliteration]
)

emoji_demonstration = LanguageSpecificEmojiDemonstration(
    emoji_casts[2],
    card_formatting.emoji_focus,
)

demonstrations = [
    emoji_demonstration,
    foreign_demonstration,
    transliterated_demonstration,
    native_english_demonstration,
]

# TRAVERSALS #

axis = {
    axis: DictSpace(axis, DictTupleIndexing([axis]), {axis: tags})
    for (axis, tags) in foreign_terms_from_termaxis.items()
}

constant = {
    tag: DictSpace(tag, DictTupleIndexing([axis]), {axis: tag})
    for (tag, axis) in foreign_termaxis_from_term.items()
}


# stimuli are typically only subjects or direct-objects
subjectivity_role_blacklist = parse.termmask(
    'subjectivity_role_blacklist', 
    'subjectivity role',
    '''
    adverbial      stimulus
    ''')

subjectivity_valency_whitelist = parse.termmask(
    'subjectivity_valency_whitelist', 
    'valency subjectivity',
    '''
    intransitive  subject
    transitive    direct-object
    intransitive  addressee
    transitive    adnominal
    intransitive  adverbial
    ''')

subjectivity_motion_traversal = parse.termpath(
    'subjectivity_motion_traversal', 
    'subjectivity motion',
    '''
    subject       associated
    addressee     associated
    direct-object associated
    adnominal     associated
    adverbial     acquired
    adverbial     associated
    adverbial     departed
#    adverbial     surpassed
#    adverbial     leveraged
    ''')

conjugation_subject_traversal = parse.termpath(
    'conjugation_subject_traversal', 
    'person number gender',
    '''
    1  singular neuter
    2  singular feminine
    3  singular masculine
    1  plural   neuter
    2  plural   feminine
    3  plural   masculine
    ''')

mood_tense_whitelist = parse.termmask(
    'mood_tense_whitelist', 
    'mood tense',
    '''
    indicative   present
    indicative   past
    indicative   future
    imperative   present
    ''')

mood_person_whitelist = parse.termmask(
    'mood_person_whitelist', 
    'mood person',
    '''
    indicative   1
    indicative   2
    indicative   3
    imperative   2
    ''')

finite_tense_progress_traversal = parse.termpath(
    'finite_tense_progress_traversal', 
    'tense progress',
    '''
    present  atelic
    future   atelic
    #past     unfinished
    #past     finished
    ''')

pronoun_traversal = parse.tokenpath(
    'pronoun_traversal', 
    'noun person number gender',
    '''
    man    1 singular masculine   
    woman  1 singular feminine 
    snake  1 singular neuter 
    man    2 singular masculine   
    woman  2 singular feminine 
    snake  2 singular neuter 
    man    3 singular masculine
    woman  3 singular feminine 
    snake  3 singular neuter   
    man    1 plural masculine   
    woman  1 plural feminine 
    snake  1 plural neuter 
    man    2 plural masculine   
    woman  2 plural feminine 
    snake  2 plural neuter 
    man    3 plural masculine
    woman  3 plural feminine 
    snake  3 plural neuter   
    ''')

gender_agreement_traversal = parse.tokenpath(
    'gender_agreement_traversal', 
    'animacy gender noun',
    '''
    animate   masculine  man   
    animate   feminine   woman 
    animate   neuter     animal
    inanimate masculine  house   
    inanimate feminine   book
    inanimate neuter     building
    ''')

noun_gender_lookup = (
    noun_gender_animacy_population.index([
        *noun_gender_animacy_annotation.annotate(
            tsv_parsing.rows('data/inflection/indo-european/slavic/russian/genders.tsv')),
        # dummies that are not nouns, given the gender that their tag templates gave them previously
        *noun_gender_animacy_annotation.annotate([
            ['∅',      'masculine', 'inanimate'],
            ['big',    'masculine', 'inanimate'],
            ['strong', 'masculine', 'inanimate'],
        ]),
    ])
)

noun_lemma_lookup = (
    noun_lemma_population.index(
        noun_lemma_annotation.annotate(
            tsv_parsing.rows('data/inflection/indo-european/slavic/russian/noun-lemmas.tsv')))
)

# genders that are regularly associated with the ending of a lemma, for nouns that have no gender
noun_gender_patterns = [
    (r'.+[ая]\u0301?', {'gender':'feminine', 'animacy':'inanimate'}), # пчела́
    (r'.+[оеё]\u0301?', {'gender':'neuter', 'animacy':'inanimate'}), # сло́во
    (r'.+[бвгджзйклмнпрстфхцчшщ]', {'gender':'masculine', 'animacy':'inanimate'}), # го́род
]

# nouns without a gender are given one according to the ending of their lemma, or else one that cannot be found,
# so that they display as missing rather than being dropped
dummy_noun_gender_lookup = RegularTagpointFallbackLookup(
    label_editing.termpoint_from_termpoint(noun_gender_lookup, append='dummy'),
    label_editing.token_from_termpoint(noun_lemma_lookup, append='dummy'),
    [(pattern, label_editing.term_from_termaxis(tagpoint, append='dummy')) for (pattern, tagpoint) in noun_gender_patterns],
    {'dummy-gender':'genderless-dummy', 'dummy-animacy':'inanimate-dummy'})

possession_traversal = parse.tokenpath(
    'possession_traversal', 
    'animacy gender noun',
    '''
    animate   masculine  brother      
    animate   feminine   sister 
    animate   neuter     animal
    inanimate masculine  gift
    inanimate feminine   money
    inanimate neuter     name
    ''')

possessor_possession_whitelist = parse.tokenmask(
    'possessor_possession_whitelist', 
    'possessor-noun noun',
    '''
    man-possessor     brother
    man-possessor     sister
    man-possessor     animal
    man-possessor     gift
    man-possessor     size  
    man-possessor     name  
    woman-possessor   brother
    woman-possessor   sister
    woman-possessor   animal
    woman-possessor   gift
    woman-possessor   size  
    woman-possessor   name  
    animal-possessor  brother
    animal-possessor  sister
    animal-possessor  animal
    animal-possessor  gift
    animal-possessor  size  
    animal-possessor  name  
    ''')

possessor_pronoun_traversal = label_editing.termpath(
    parse.tokenpath(
        'possessor_pronoun_traversal', 
        'noun person number gender',
        '''
        man    1 singular neuter   
        woman  2 singular feminine 
        man    3 singular masculine
        woman  3 singular feminine 
        snake  3 singular neuter   
        man    1 plural   neuter   
        woman  2 plural   feminine 
        man    3 plural   masculine
        woman  3 plural   feminine 
        man    3 plural   neuter   
        '''), 
    'possessor')

#useful for debugging
def head(store):
    print(str(store)[:3000])

tense_progress_mood_voice_verb_traversal = (
    ((((
          axis['valency']
        * finite_tense_progress_traversal
        * axis['mood'])
        & mood_tense_whitelist)
        * axis['voice'])
        * axis['verb'])
) * constant['subject'] 

conjugation_traversal = dummy_noun_gender_lookup(template_dummy_lookup(tense_progress_mood_voice_verb_traversal))

roles = parse_any.termspace('role', 'role', 
    'role: stimulus possessor location interior surface presence aid lack interest time company')

subjectivity_motion_role_traversal = (
    (  subjectivity_motion_traversal
     * roles )
    - subjectivity_role_blacklist
)

valency_subjectivity_motion_role_traversal = (
      axis['valency'] 
    * subjectivity_motion_role_traversal
) & subjectivity_valency_whitelist

demonstration_verbs = parse_any.tokenspace('demonstration-verbs', 'verb',
    'verb: ∅ swim fly rest walk crawl flow direct work resemble eat endure warm ' +
        ' cool fall change occupy show see watch startle displease appear be')

declension_noun_traversal = (
    dummy_noun_gender_lookup(template_dummy_lookup(
        (demonstration_verbs
        * axis['template']
        * constant['active']
        * valency_subjectivity_motion_role_traversal)
        & template_verb_whitelist))
)

# DECK #

deck_path = 'flashcards/slavic/russian'
deck_format = 'html'

write(f'{deck_path}/finite-conjugation.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = UniformDictLookup(
                'clause [test [np n] [vp cloze v verb]] [dummy np [adposition] n]',)
        ) for demonstration in demonstrations],
        defaults.override(
              conjugation_subject_traversal 
            * conjugation_traversal
            & mood_person_whitelist
        ),
        tag_templates ={
            'test'    : parse.term_from_termaxis('personal associated agent subject'),
            'dummy'   : parse.term_from_termaxis('lexical 3 singular'),
        },
    ))

"""
write(f'{deck_path}/participle-declension.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = UniformDictLookup(
                '''clause test [
                    [np participle clause [np n] parentheses [vp cloze v verb] [dummy np [adposition] n]]
                    [vp active present atelic v appear]
                ]'''),
        ) for demonstration in demonstrations],
        defaults.override(
            (   conjugation_traversal
              & constant['indicative']
              & constant['atelic'])
        ),
        tag_templates ={
            'test'    : parse.term_from_termaxis('lexical definite associated agent subject'),
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'participle' : parse.term_from_termaxis('lexical definite participle subject'),
        },
    ))
"""

write(f'{deck_path}/adpositions.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [
                {'declined': list_tools.replace(['n'])},
                {'adposition': list_tools.wrap('cloze')},
            ],
        ) for demonstration in demonstrations],
        defaults.override(
            (declension_noun_traversal * constant['man'])
            & constant['adverbial']
            & noun_template_whitelist
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('personal definite'),
        },
    ))

write(f'{deck_path}/lexical-noun-declension.{deck_format}',
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace(['cloze', 'n'])}],
        ) for demonstration in demonstrations],
        defaults.override(
            RegularTagpointFallbackLookup(noun_gender_lookup, noun_lemma_lookup, noun_gender_patterns, {'gender':'genderless', 'animacy':'inanimate'})(
                (declension_noun_traversal * axis['number'] * axis['noun'])
                & noun_template_whitelist)
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('lexical definite'),
        },
    ))


write(f'{deck_path}/pronoun-declension.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace(['cloze', 'n'])}],
        ) for demonstration in demonstrations],
        defaults.override(
            ((pronoun_traversal * declension_noun_traversal * constant['personal'])
            & noun_template_whitelist)
            - constant['addressee']
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis(''),
        },
    ))

write(f'{deck_path}/adjective-agreement.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace([['cloze','adj','adjective'], ['n']])}],
        ) for demonstration in demonstrations], 
        defaults.override(
            ((  axis['number']
             * gender_agreement_traversal
             * declension_noun_traversal
             * axis['adjective'])
            & noun_template_whitelist) 
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('lexical definite'),
        },
    ))

write(f'{deck_path}/pronoun-possessives.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace([['cloze','det'], ['lexical', 'n']])}],
        ) for demonstration in demonstrations],
        defaults.override(
            (((  axis['number'] 
               * possession_traversal 
               * declension_noun_traversal 
               * possessor_pronoun_traversal)
              & possessor_possession_whitelist)
             * constant['exclusive-possessor']  
             * constant['familiar-possessor']
            )
            & noun_template_whitelist
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('personal-possessive adefinite'),
        },
    ))

end_time = time.time()
duration = end_time-start_time
print(f'runtime: {int(duration//60)}:{int(duration%60):02}')
