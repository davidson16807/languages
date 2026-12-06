import time

start_time = time.time()

from tools.labels import TermLabelEditing
from tools.parsing import TermParsing
from tools.dictstores import DictSpace, UniformDictLookup, NestedDictLookup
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
    verb_lemma_annotation, noun_lemma_annotation,
    verb_lemma_population, noun_lemma_population,
    finite_annotation, nonfinite_annotation,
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
    noun_gender_annotation, noun_gender_population,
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
        subjectivity: subject addressee direct-object adnominal indirect-object adverbial

        gender :  masculine feminine neuter
        number :  singular dual plural
        motion :  approached acquired associated departed leveraged surpassed
        role   :  agent patient stimulus location possessor interior surface presence aid lack interest time
        degree :  positive

        progress: atelic
        tense  :  present past
        voice  :  active passive
        mood   :  indicative subjunctive imperative
    '''),
    **parse_any.tokens_from_token('''
        verb : wait fight fall lead shut run walk break carry step find request eat see ask grow create stand rule hang call sleep boast dance cry blow
        noun : day word gift stranger son wealth bread head army herdsman kin shackle doctrine man heart water name tongue wisdom sister friend king city
        adjective: blind wild clean hard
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
nonfinite_annotation = nonfinite_annotation.restrict(foreign_terms_from_termaxis)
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
                tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/case-usage.tsv'))),
        mood_usage_population.index(
            mood_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/mood-usage.tsv'))),
        aspect_usage_population.index(
            aspect_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/aspect-usage.tsv'))),
    ),
    ListGrammar(
        NestedDictLookup(
            conjugation_population.index([
                *finite_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/conjugations.tsv')),
            ])),
        NestedDictLookup(
            declension_population.index([
                *lexical_noun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/lexical-noun-declensions.tsv')),
                *pronoun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/pronoun-declensions.tsv')),
                *lexical_noun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/adjective-agreements.tsv')),
            ])),
        NestedDictLookup(
            declension_population.index([
                *lexical_noun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/adjective-agreements.tsv')),
                *possessive_pronoun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/pronoun-possessives.tsv')),
            ])),
    ),
    RuleSyntax(
        parse_any.tokens('adposition det adj n np clause'),
        parse_any.terms('subject direct-object verb indirect-object adverbial'),
        parse_any.terms('interrogative subject verb adverbial indirect-object direct-object'),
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
    𐌰   a
    𐌱   b
    𐌲   g
    𐌳   d
    𐌴   e
    𐌵   q
    𐌶   z
    𐌷   h
    𐌸   þ
    𐌹   i
    𐌺   k
    𐌻   l
    𐌼   m
    𐌽   n
    𐌾   j
    𐌿   u
    𐍀   p
    𐍁   
    𐍂   r
    𐍃   s
    𐍄   t
    𐍅   w
    𐍆   f
    𐍇   x
    𐍈   ƕ
    𐍉   o
    𐍊   
    ∅
    -
    ''')

foreign_demonstration = LanguageSpecificTextDemonstration(
    Orthography('gothic', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_focus,
    [('∅',''), ('-',''), ]
)

transliterated_demonstration = LanguageSpecificTextDemonstration(
    Orthography('latin', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_side_note,
    [('∅',''), ('-',''), ]
    # [*transliteration]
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
    1  dual     neuter
    2  dual     feminine
    1  plural   neuter
    2  plural   feminine
    3  plural   masculine
    ''')

finite_tense_progress_traversal = parse.termpath(
    'finite_tense_progress_traversal', 
    'tense progress',
    '''
    present  atelic
    past     atelic
    ''')

mood_aspect_tense_voice_whitelist = parse.termmask(
    'mood_aspect_tense_voice_whitelist', 
    'tense   progress  voice  mood',
    '''
     present  atelic  active   indicative
     past     atelic  active   indicative
     present  atelic  active   imperative
     present  atelic  active   subjunctive
     past     atelic  active   subjunctive
     present  atelic  passive  indicative
     present  atelic  passive  subjunctive
    ''')

person_mood_blacklist = parse.termmask(
    'mood_aspect_tense_blacklist', 
    'person   mood',
    '''
     1  imperative
    ''')

person_number_blacklist = parse.termmask(
    'mood_aspect_tense_blacklist', 
    'person   number',
    '''
     1        dual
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
    man    1 dual     neuter   
    woman  2 dual     feminine 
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

# adjectives take the weak declension when definite and the strong declension otherwise
# (adefinite has no entry, so it is dropped from anything that this lookup is composed with)
definiteness_strength_lookup = parse.termpoint_from_termpoint(
    'definiteness_strength_lookup', 
    'definiteness : strength',
    '''
    definite    weak
    indefinite  strong
    ''')

noun_gender_lookup = (
    noun_gender_population.index([
        *noun_gender_annotation.annotate(
            tsv_parsing.rows('data/inflection/indo-european/germanic/gothic/genders.tsv')),
        # dummies that are not nouns, given the gender that their tag templates gave them previously
        *noun_gender_annotation.annotate([
            ['∅',     'masculine'],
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
        man    1 dual     neuter   
        woman  2 dual     feminine 
        man    1 plural   neuter   
        woman  2 plural   feminine 
        man    3 plural   masculine
        woman  3 plural   feminine 
        man    3 plural   neuter   
        '''), 
    'possessor')

tense_progress_mood_voice_verb_traversal = (
    ((((
          axis['valency']
        * finite_tense_progress_traversal
        * axis['mood']
        * axis['voice'])
        & mood_aspect_tense_voice_whitelist))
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

deck_path = 'flashcards/germanic/gothic'
deck_format = 'html'

write(f'{deck_path}/finite-conjugation.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = UniformDictLookup(
                'clause [test [np n] [vp cloze v verb]] [dummy np [adposition] n]',)
        ) for demonstration in demonstrations],
        defaults.override((
              conjugation_subject_traversal 
            * conjugation_traversal) 
            - person_mood_blacklist
            - person_number_blacklist),
        tag_templates ={
            'test'    : parse.term_from_termaxis('personal associated agent subject'),
            'dummy'   : parse.term_from_termaxis('lexical 3 singular'),
        },
    ))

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
            ((declension_noun_traversal * axis['number'] * axis['noun'])
            & noun_template_whitelist)
            - constant['dual']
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
             * definiteness_strength_lookup(axis['definiteness'])
             * axis['degree']
             * axis['adjective'])
            & noun_template_whitelist)
            - constant['dual']
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('lexical'),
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
             - constant['dual']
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
