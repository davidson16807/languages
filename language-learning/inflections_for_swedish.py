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
        gender :  masculine feminine neuter
        number :  singular plural
        definiteness: definite indefinite
        motion :  approached acquired associated departed leveraged surpassed
        progress: atelic
        tense  :  present past
        voice  :  active passive
        mood   :  indicative subjunctive imperative
        role   :  agent patient stimulus location possessor interior surface presence aid lack interest time company
        subjectivity: subject addressee direct-object adnominal indirect-object adverbial
    '''),
    **parse_any.tokens_from_token('''
        verb : be go call close read sew strike
        noun : girl rose dog mother evening enemy book bee eye animal man
        adjective: strong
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

def contains(tree, opcode):
    '''returns whether a node with the given opcode occurs within tree, without looking into nested noun phrases'''
    return (isinstance(tree, list) and len(tree) > 0 and
        (contains(tree[0], opcode) or contains(tree[1:], opcode) if isinstance(tree[0], list)
         else tree[0] == opcode or (tree[0] != 'np' and contains(tree[1:], opcode))))

def noun_phrase_definiteness(machine, tree, memory):
    '''renders definite article for noun phrases that feature adjectives and possessives'''
    definiteness = memory['definiteness'] if 'definiteness' in memory else 'indefinite'
    content = machine.map(tree[1:], memory)
    if definiteness == 'definite' and contains(content, 'det'): 
        return [tree[0], *[['indefinite', node] if contains(node, 'n') and not contains(node, 'adj') else node 
                           for node in content]]
    if definiteness == 'definite' and contains(content, 'adj'): 
        return [tree[0], ['det','the'], *content]
    return [tree[0], *content]

def noun_definiteness(machine, tree, memory):
    '''creates articles when necessary to express definiteness'''
    definiteness = memory['definiteness'] if 'definiteness' in memory else 'indefinite'
    subjectivity = memory['subjectivity']
    number = memory['number']
    nounform = memory['noun-form']
    if (definiteness, number) == ('indefinite', 'singular') and subjectivity != 'addressee' and nounform != 'personal': 
        return [['det','a'], tree]
    if definiteness == 'adefinite': 
        return ['indefinite', tree]
    else:
        return tree

foreign_language = Language(
    ListSemantics(
        case_usage_population.index(
            case_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/case-usage.tsv'))),
        mood_usage_population.index(
            mood_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/mood-usage.tsv'))),
        aspect_usage_population.index(
            aspect_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/aspect-usage.tsv'))),
    ),
    ListGrammar(
        RegularInflectionFallbackLookup('verb',
            verb_lemma_population.index(
                verb_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/verb-lemmas.tsv'))),
            NestedDictLookup(
                conjugation_population.index([
                    *finite_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/conjugations.tsv')),
                ])),
            UniformDictLookup([
                (r'(.+er)a', 'call',   'kall'),   # 1
                (r'(.+k)a',  'read',   'läs'),   # 2b
                (r'(.+d)a',  'close',  'stäng'), # 2a
                (r'(.+v)a',  'close',  'stäng'), # 2a
                (r'(.+m)a',  'strike', 'stryk'), # 4
                (r'(.+nn)a', 'strike', 'stryk'), # 4
                (r'(.+)a',   'call',   'kall'),  # 1
            ])),
        RegularInflectionFallbackLookup('noun',
            noun_lemma_population.index(
                noun_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/noun-lemmas.tsv'))),
            NestedDictLookup(
                declension_population.index([
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/lexical-noun-declensions.tsv')),
                    *pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/pronoun-declensions.tsv')),
                ])),
            DictLookup('noun patterns', DictTupleIndexing(['gender']), {
                ('masculine',): [
                    (r'(.+)a',             'bottle',  'flask'), # 1st declension, common
                    (r'(.+)e',             'baker',   'bagar'), # 5th declension, common
                    (r'(.+)(ing|dom|lek|el|en|er)', 'chair', 'stol'), # 2nd declension, common
                    (r'(.+)(het|nad|tion|else|ie|je)',    'thing', 'sak'),  # 3rd declension, common
                    (r'(.+[^aeiouyåäö])',  'thing', 'sak'),   # 3rd declension, common
                ],
                ('feminine',): [
                    (r'(.+)a',             'bottle',  'flask'), # 1st declension, common
                    (r'(.+)e',             'baker',   'bagar'), # 5th declension, common
                    (r'(.+)(ing|dom|lek|el|en|er)', 'chair', 'stol'), # 2nd declension, common
                    (r'(.+)(het|nad|tion|else|ie|je)',    'thing', 'sak'),  # 3rd declension, common
                    (r'(.+[^aeiouyåäö])',  'thing', 'sak'),   # 3rd declension, common
                ],
                ('neuter',): [
                    (r'(.+)(i|eum|ium)',   'political-party', 'part'),   # 3rd declension, common
                    (r'(.+[aeiouyåäö])',   'heart', 'hjärt'),  # 4th declension, neuter
                    (r'(.+[^aeiouyåäö])',  'horn',  'horn'),   # 5th declension, neuter
                ],
            })),
        RegularInflectionFallbackLookup('noun',
            noun_lemma_population.index(
                noun_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/adjective-lemmas.tsv'))),
            NestedDictLookup(
                declension_population.index([
                    *possessive_pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/pronoun-possessives.tsv')),
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/adjective-agreements.tsv')),
                ])),
            DictLookup('adjective patterns', DictTupleIndexing(['degree']), {
                ('positive',): [
                    (r'(.+[^aeiouyåäötd])', 'strong',  'stark'), # stark → starkt, starka
                ],
            })),

    ),
    RuleSyntax(
        parse_any.tokens('adposition det adj np n clause'),
        parse_any.terms('subject verb direct-object indirect-object adverbial'),
    ),
    # TODO: this should technically be SOV, but V2 ordering applies to main clauses which mainly produces SVO
    {'language-type':'foreign'},
    list_tools,
    rule_tools,
    RuleFormatting(),
    substitutions = [
        {'n': noun_definiteness, 'np': noun_phrase_definiteness}, # needs annotations to simplify the definition of articles
    ]
)

# DEMONSTRATIONS #

foreign_demonstration = LanguageSpecificTextDemonstration(
    Orthography('latin', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_focus,
    [('∅','')]
)

emoji_demonstration = LanguageSpecificEmojiDemonstration(
    emoji_casts[2],
    card_formatting.emoji_focus,
)

demonstrations = [
    emoji_demonstration,
    foreign_demonstration,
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
    intransitive  adverbial
    ''')

subjectivity_motion_traversal = parse.termpath(
    'subjectivity_motion_traversal', 
    'subjectivity motion',
    '''
    subject       associated
    direct-object associated
    adverbial     acquired
    adverbial     associated
    adverbial     departed
#    adverbial     surpassed
#    adverbial     leveraged
    ''')

# we assign each person a gender to make them easier to distinguish
conjugation_subject_traversal = parse.termpath(
    'conjugation_subject_traversal', 
    'person number gender',
    '''
    1  singular neuter
    2  singular feminine
    3  singular masculine
    1  plural   neuter
    2  plural   feminine
    3  plural   neuter
    ''')


mood_tense_polarity_whitelist = parse.termmask(
    'mood_tense_whitelist', 
    'mood tense polarity',
    '''
    indicative   present affirmative
    indicative   past    affirmative
    subjunctive  present affirmative
    subjunctive  past    affirmative
    imperative   present affirmative
    imperative   present negative
    ''')

finite_tense_progress_traversal = parse.termpath(
    'finite_tense_progress_traversal', 
    'tense progress',
    '''
    present  atelic
    past     atelic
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
    man    1 plural   neuter
    woman  2 plural   feminine
    man    3 plural   masculine
    man    3 plural   neuter   
    ''')

gender_agreement_traversal = parse.tokenpath(
    'gender_agreement_traversal', 
    'gender noun',
    '''
    masculine man
    feminine  woman
    neuter    animal
    ''')

noun_gender_lookup = (
    noun_gender_population.index([
        *noun_gender_annotation.annotate(
            tsv_parsing.rows('data/inflection/indo-european/germanic/swedish/modern/genders.tsv')),
        # dummies that are not nouns, given the gender that their tag templates gave them previously
        *noun_gender_annotation.annotate([
            ['∅',      'masculine'],
            ['big',    'masculine'],
            ['strong', 'masculine'],
        ]),
    ])
)

noun_lemma_lookup = (
    noun_lemma_population.index(
        noun_lemma_annotation.annotate(
            tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/noun-lemmas.tsv')))
)

# genders that are regularly associated with the ending of a lemma, for nouns that have no gender
noun_gender_patterns = [
    (r'.+het', {'gender':'masculine'}),
    (r'.+ning', {'gender':'masculine'}),
    (r'.+else', {'gender':'masculine'}),
    (r'.+skap', {'gender':'masculine'}),
    (r'.+dom', {'gender':'masculine'}),
    (r'.+lek', {'gender':'masculine'}),
    (r'.+ist', {'gender':'masculine'}),
    (r'.+ör', {'gender':'masculine'}),
    (r'.+ion', {'gender':'masculine'}),
    (r'.+[ae]nde', {'gender':'neuter'}),
    (r'.+eri', {'gender':'neuter'}), 
    (r'.+[ue]m', {'gender':'neuter'}), 
    (r'.+gram', {'gender':'neuter'}), 
]

# nouns without a gender are given one according to the ending of their lemma, or else one that cannot be found,
# so that they display as missing rather than being dropped
dummy_noun_gender_lookup = RegularTagpointFallbackLookup(
    label_editing.termpoint_from_termpoint(noun_gender_lookup, append='dummy'),
    label_editing.token_from_termpoint(noun_lemma_lookup, append='dummy'),
    [(pattern, label_editing.term_from_termaxis(tagpoint, append='dummy')) for (pattern, tagpoint) in noun_gender_patterns],
    {'dummy-gender':'masculine-dummy'})

possession_traversal = parse.tokenpath(
    'possession_traversal', 
    'gender noun',
    '''
    masculine brother
    neuter    house
    ''')

possessor_possession_whitelist = parse.tokenmask(
    'possessor_possession_whitelist', 
    'possessor-noun noun',
    '''
    man-possessor    brother
    man-possessor    house
    snake-possessor  brother
    snake-possessor  name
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
        man    1 plural   masculine
        woman  2 plural   feminine 
        man    3 plural   neuter   
        '''), 
    'possessor')

#useful for debugging
def head(store, n=3000):
    print(str(store)[:n])

tense_progress_mood_voice_verb_traversal = ((
    ((((
          axis['valency']
        * finite_tense_progress_traversal
        * axis['mood']
        * axis['polarity'])
        & mood_tense_polarity_whitelist)
        * axis['voice'])
        * axis['verb'])
) * constant['subject'])

conjugation_traversal = dummy_noun_gender_lookup(template_dummy_lookup(tense_progress_mood_voice_verb_traversal))

roles = parse_any.termspace('role', 'role', 
    'role: stimulus possessor location interior surface subsurface presence aid lack interest time company')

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

adposition_noun_traversal = (
    dummy_noun_gender_lookup(template_dummy_lookup(
        (demonstration_verbs
        * axis['template']
        * constant['active']
        * valency_subjectivity_motion_role_traversal)
        & template_verb_whitelist))
)

declension_noun_traversal = (
    adposition_noun_traversal
    & parse.termspace('declension-subjectivity', 'subjectivity', 
        'subjectivity: subject direct-object')
)


# DECK #

deck_path = 'flashcards/germanic/swedish'
deck_format = 'tsv'

write(f'{deck_path}/finite-conjugation.{deck_format}', 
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
            (adposition_noun_traversal * constant['man'])
            & constant['adverbial']
            & noun_template_whitelist
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('personal definite'),
        },
    ))

write(f'{deck_path}/lexical-noun-{deck_format}.tsv',
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace(['cloze', 'n'])}],
        ) for demonstration in demonstrations],
        defaults.override(
            (declension_noun_traversal * axis['definiteness'] * axis['number'] * axis['noun'])
                & noun_template_whitelist
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('lexical'),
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
            'test'       : parse.term_from_termaxis('personal-possessive masculine'),
        },
    ))

end_time = time.time()
duration = end_time-start_time
print(f'runtime: {int(duration//60)}:{int(duration%60):02}')
 