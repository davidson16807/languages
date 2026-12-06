import time

start_time = time.time()

from tools.labels import TermLabelEditing
from tools.parsing import TermParsing
from tools.dictstores import DictSpace, UniformDictLookup, NestedDictLookup
from tools.dictbundles import DictBundles
from tools.indexing import DictTupleIndexing
from tools.languages import Language
from tools.orthography import Orthography
from tools.nodemaps import (
    ListTools, ListGrammar, ListSemantics,
    RuleTools, RuleFormatting, RuleSyntax
)
from tools.cards import DeckGeneration
from tools.terms import (
    LanguageSpecificTextDemonstration, LanguageSpecificEmojiDemonstration,
    card_formatting,
    tsv_parsing,
    finite_annotation, 
    pronoun_annotation, lexical_noun_annotation, possessive_pronoun_annotation, 
    conjugation_population, declension_population, 
    case_usage_annotation, mood_usage_annotation, aspect_usage_annotation,
    case_usage_population, mood_usage_population, aspect_usage_population,
    noun_gender_annotation, noun_gender_population,
    terms_from_termaxis,
    tag_defaults, 
    parse_any,
    write, 
    emoji_casts,
    template_verb_whitelist,
    template_dummy_lookup,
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
        number :  singular dual plural
        motion :  approached acquired associated departed leveraged surpassed
        progress: atelic unfinished finished
        tense  :  present past future
        voice  :  active middle passive
        mood   :  indicative subjunctive imperative optative
        role   :  agent patient stimulus location possessor interior surface presence aid lack interest time company
        subjectivity: subject addressee direct-object adnominal indirect-object adverbial
    '''),
    **parse_any.tokens_from_token('''
        verb : release be go
        noun : young-man soldier polity village person street gift 
         circumnavigation bone hero fish oak city axe town 
         master cow old-woman echo Clio crow vulture rug
         giant tooth old-man property Greek winter Titan
         light-ray shepherd guide neighbor ichor chaff
         orator father man Demeter Socrates Pericles arrow
         foundation shame Ares woman Thales Oedipus fire
         Apollo knee wood Zeus liver dog ship ear water hand
        # adjective:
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

def definiteness(machine, tree, memory):
    '''creates articles when necessary to express definiteness'''
    definiteness = memory['definiteness'] if 'definiteness' in memory else 'indefinite'
    subjectivity = memory['subjectivity']
    nounform = memory['noun-form']
    if definiteness == 'definite' and subjectivity != 'addressee' and nounform != 'personal': 
        return [['det','the'], tree]
    else:
        return tree

foreign_language = Language(
    ListSemantics(
        case_usage_population.index(
            case_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/greek/attic/case-usage.tsv'))),
        mood_usage_population.index(
            mood_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/greek/attic/mood-usage.tsv'))),
        aspect_usage_population.index(
            aspect_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/aspect-usage.tsv'))),
    ),
    ListGrammar(
        NestedDictLookup(
            conjugation_population.index([
                *finite_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/greek/attic/finite-conjugations.tsv')),
                # *nonfinite_annotation.annotate(
                #     tsv_parsing.rows('data/inflection/indo-european/greek/attic/nonfinite-conjugations.tsv')),
            ])),
        NestedDictLookup(
            declension_population.index([
                *lexical_noun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/greek/attic/lexical-noun-declensions.tsv')),
                *lexical_noun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/greek/attic/adjective-agreements.tsv')),
                *pronoun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/greek/attic/pronoun-declensions.tsv')),
            ])),
        NestedDictLookup(
            declension_population.index([
                *possessive_pronoun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/greek/attic/pronoun-possessives.tsv')),
                *lexical_noun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/greek/attic/adjective-agreements.tsv')),
            ])),
    ),
    RuleSyntax(
        parse_any.tokens('adposition det adj n np clause'),
        parse_any.terms('subject verb direct-object indirect-object adverbial'), 
    ),
    {'language-type':'foreign'},
    list_tools,
    rule_tools,
    RuleFormatting(),
    substitutions = [
        # {'n': definiteness}, 
        # sources stress that the language had no definite articles,
        # though Gothic had a demonstrative that could function as one
    ]
)

# DEMONSTRATIONS #

transliteration = parse_any.tokenpoints('''
    αι  ae
    αυ  au
    ευ  eu
    ηυ  iu
    ου  ou
    υι  ui
    ωυ  ou
    οι  oe
    υι  ui
    ει  ei
    γγ  ng
    γκ  nk
    γξ  nx
    γχ  nch
 #\\bρ  rh

    ά   á
    ὰ   à
    ᾶ   ã
    ἀ   a
    ἄ   á
    ἂ   à
    ἆ   ã
    ἁ   ha
    ἅ   há
    ἃ   hà
    ἇ   hã
    ᾱ   ā
    ᾰ   ă
    ᾳ   a
    ᾴ   á
    ᾲ   à
    ᾷ   ã
    ᾀ   a
    ᾄ   á
    ᾂ   à
    ᾆ   ã
    ᾁ   ha
    ᾅ   há
    ᾃ   hà
    ᾇ   hã
    έ   é
    ὲ   è
    ἐ   e
    ἔ   é
    ἒ   è
    ἑ   he
    ἕ   hé
    ἓ   hè
    ή   é
    ὴ   è
    ῆ   ẽ
    ἠ   e
    ἤ   é
    ἢ   è
    ἦ   ẽ
    ἡ   he
    ἥ   hé
    ἣ   hè
    ἧ   hẽ
    ῃ   e
    ῄ   é
    ῂ   è
    ῇ   ẽ
    ᾐ   e
    ᾔ   é
    ᾒ   è
    ᾖ   ẽ
    ᾑ   hē
    ᾕ   hé
    ᾓ   hè
    ᾗ   hẽ
    ί   í
    ὶ   ì
    ῖ   ĩ
    ἰ   i
    ἴ   í
    ἲ   ì
    ἶ   ĩ
    ἱ   hi
    ἵ   hí
    ἳ   hì
    ἷ   hĩ
    ϊ   i
    ΐ   í
    ῒ   ì
    ῗ   ĩ
    ῑ   ī
    ῐ   ĭ
    ό   ó
    ὸ   ò
    ὀ   o
    ὄ   ó
    ὂ   ò
    ὁ   o
    ὅ   ó
    ὃ   ò
    ῤ   r
    ῥ   rh
    ῠ̔   hy̆
    ῡ̔   hȳ
    ύ   ý
    ὺ   ỳ
    ῦ   ỹ
    ὐ   y
    ὔ   ý
    ὒ   ỳ
    ὖ   ỹ
    ὑ   hy
    ὕ   hý
    ὓ   hỳ
    ὗ   hỹ
    ϋ   y
    ΰ   ý
    ῢ   ỳ
    ῧ   ỹ
    ῡ   ȳ
    ῠ   y̆
    ώ   ó
    ὼ   ò
    ῶ   õ
    ὠ   o
    ὤ   ó
    ὢ   ò
    ὦ   õ
    ὡ   ho
    ὥ   hó
    ὣ   hò
    ὧ   hõ
    ῳ   o
    ῴ   ó
    ῲ   ò
    ῷ   õ
    ᾠ   o
    ᾤ   ó
    ᾢ   ò
    ᾦ   õ
    ᾡ   ho
    ᾥ   hó
    ᾣ   hò
    ᾧ   hõ

    α   a
    β   b
    γ   g
    δ   d
    ε   e
    ζ   z
    η   e
    θ   th
    ι   i
    κ   c
    λ   l
    μ   m
    ν   n
    ξ   x
    ο   o
    π   p
    ρ   r
    σ   s
    ς   s
    τ   t
    υ   y
    φ   ph
    χ   ch
    ψ   ps
    ω   o
    ∅
    -
    ''')

contractions = [
    # ἐκ becomes ἐξ before vowels, which bear a breathing when initial
    (r'\bἐκ (?=[αεηιουωᾰᾱῐῑῠῡ\u1f00-\u1f6f\u1f80-\u1faf])', 'ἐξ '),
]

foreign_demonstration = LanguageSpecificTextDemonstration(
    Orthography('greek', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_focus,
    [('∅',''), ('-',''), *contractions]
)

transliterated_demonstration = LanguageSpecificTextDemonstration(
    Orthography('greek', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_side_note,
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

finite_tense_progress_traversal = parse.termpath(
    'finite_tense_progress_traversal', 
    'tense progress',
    '''
    present  atelic
    future   atelic
    past     unfinished
    past     finished
    ''')

mood_aspect_tense_whitelist = parse.termmask(
    'mood_aspect_tense_whitelist', 
    'tense   progress        mood',
    '''
     present  atelic      indicative
     present  atelic      subjunctive
     present  atelic      optative
     present  atelic      imperative
     past     unfinished  indicative
     past     atelic      indicative
     past     atelic      subjunctive
     past     atelic      optative
     past     atelic      imperative
     present  finished    indicative
     present  finished    subjunctive
     present  finished    optative
     present  finished    imperative
     past     finished    indicative
     future   atelic      indicative
     future   atelic      optative
     future   finished    indicative
     future   finished    optative
    ''')

pronoun_traversal = parse.tokenpath(
    'pronoun_traversal', 
    'noun person number gender',
    '''
    man    1 singular neuter   
    woman  2 singular feminine 
    man    3 singular masculine
    woman  3 singular feminine 
    snake  3 singular neuter   
    man    3 dual     masculine 
    woman  3 dual     feminine  
    man    3 dual     neuter    
    man    1 plural   neuter   
    woman  2 plural   feminine 
    man    3 plural   masculine
    woman  3 plural   feminine 
    man    3 plural   neuter   
    ''')

gender_agreement_traversal = parse.tokenpath(
    'gender_agreement_traversal', 
    'gender noun',
    '''
    masculine  man   
    feminine   woman 
    neuter     animal
    ''')

noun_gender_lookup = (
    noun_gender_population.index([
        *noun_gender_annotation.annotate(
            tsv_parsing.rows('data/inflection/indo-european/greek/attic/genders.tsv')),
        # dummies that are not nouns, given the gender that their tag templates gave them previously
        *noun_gender_annotation.annotate([
            ['∅',      'masculine'],
            ['big',    'masculine'],
            ['strong', 'masculine'],
        ]),
    ])
)

# nouns without a gender are given one that cannot be found, so that they display as missing rather than being dropped
dummy_noun_gender_lookup = (
    label_editing.termpoint_from_termpoint(noun_gender_lookup, append='dummy')
        .fallback(UniformDictLookup({'dummy-gender':'genderless-dummy'})))

possession_traversal = parse.tokenpath(
    'possession_traversal', 
    'gender noun',
    '''
    masculine  brother      
    feminine   sister 
    neuter     gift
    ''')

possessor_possession_whitelist = parse.tokenmask(
    'possessor_possession_whitelist', 
    'possessor-noun noun',
    '''
    man-possessor     brother
    man-possessor     sister
    man-possessor     gift
    woman-possessor   brother
    woman-possessor   sister
    woman-possessor   gift
    animal-possessor  brother
    animal-possessor  sister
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

verb_voice_blacklist = parse.termmask(
    'verb_voice_blacklist', 
    'verb  voice',
    '''
    be       middle
    go       middle
    go       passive
    ''')

verb_progress_blacklist = parse.termmask(
    'verb_progress_blacklist', 
    'verb progress',
    '''
    be       finished
    ''')

tense_progress_mood_voice_verb_traversal = (
    ((((
          axis['valency']
        * finite_tense_progress_traversal
        * axis['mood'])
        & mood_aspect_tense_whitelist)
        * axis['voice'])
        * axis['verb'])
    - verb_voice_blacklist
    - verb_progress_blacklist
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

write('flashcards/ancient-greek/finite-conjugation.html', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = UniformDictLookup(
                'clause [test [np n] [vp cloze v verb]] [dummy np [adposition] n]',)
        ) for demonstration in demonstrations],
        defaults.override(
              conjugation_subject_traversal 
            * conjugation_traversal
        ),
        tag_templates ={
            'test'    : parse.term_from_termaxis('personal associated agent subject'),
            'dummy'   : parse.term_from_termaxis('lexical 3 singular'),
        },
    ))

"""
write('flashcards/ancient-greek/participle-declension.html', 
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

write('flashcards/ancient-greek/adpositions.html', 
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

write('flashcards/ancient-greek/lexical-noun-declension.html',
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace(['cloze', 'n'])}],
        ) for demonstration in demonstrations],
        defaults.override(
            noun_gender_lookup.fallback(UniformDictLookup({'gender':'genderless'}))(
                (declension_noun_traversal * axis['number'] * axis['noun'])
                & noun_template_whitelist)
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('lexical definite'),
        },
    ))


write('flashcards/ancient-greek/pronoun-declension.html', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace(['cloze', 'n'])}],
        ) for demonstration in demonstrations],
        defaults.override(
            ((pronoun_traversal * declension_noun_traversal * constant['personal'])
            & noun_template_whitelist)
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis(''),
        },
    ))

# write('flashcards/ancient-greek/adjective-agreement.html', 
#     deck_generation.generate(
#         [demonstration.generator(
#             tree_lookup = template_tree_lookup,
#             substitutions = [{'declined': list_tools.replace([['cloze','adj','adjective'], ['n']])}],
#         ) for demonstration in demonstrations], 
#         defaults.override(
#             ((  axis['number']
#              * gender_agreement_traversal
#              * declension_noun_traversal
#              * axis['adjective'])
#             & noun_template_whitelist) 
#         ),
#         tag_templates ={
#             'dummy'      : parse.term_from_termaxis('lexical 3 singular masculine'),
#             'test'       : parse.term_from_termaxis('lexical definite'),
#         },
#     ))

write('flashcards/ancient-greek/pronoun-possessives.html', 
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
