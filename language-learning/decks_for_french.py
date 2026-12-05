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
    RuleTools, RuleFormatting, 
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
from languages.romance import definiteness, ModernRomanceRuleSyntax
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
        formality: familiar formal
        motion :  approached acquired associated departed leveraged surpassed
        progress: atelic unfinished finished
        tense  :  present past future
        voice  :  active
        mood   :  indicative conditional subjunctive imperative
        role   :  agent patient stimulus location possessor interior surface presence aid lack interest time company
        subjectivity: subject addressee direct-object adnominal indirect-object adverbial adnominal
        degree :  positive comparative
    '''),
    **parse_any.tokens_from_token('''
        adjective: good bad small
        verb : be have go speak choose loose receive
        noun : man woman
    '''),
}

foreign_termaxis_from_term = dict_bundles.map_from_bundle(foreign_terms_from_termaxis)

parse = TermParsing(foreign_termaxis_from_term)

defaults = DictSpace(
    'defaults',
    DictTupleIndexing([]),
    {
        **tag_defaults,
        'formality':'familiar',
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
                tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/case-usage.tsv'))),
        mood_usage_population.index(
            mood_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/mood-usage.tsv'))),
        aspect_usage_population.index(
            aspect_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/aspect-usage.tsv'))),
    ),
    ListGrammar(
        RegularInflectionFallbackLookup('verb',
            NestedDictLookup(
                DictLookup('verb lemmas', DictTupleIndexing(['script']), {
                    ('latin',): verb_lemma_population.index(
                        verb_lemma_annotation.annotate(
                            tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/verb-lemmas.tsv'))),
                })),
            NestedDictLookup(
                conjugation_population.index([
                    *finite_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/finite-conjugations.tsv')),
                    # *nonfinite_annotation.annotate(
                    #     tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/nonfinite-conjugations.tsv')),
                ])),
            DictLookup('verb patterns', DictTupleIndexing(['script']), {
                ('latin',): [
                    (r'(.+)ger',  'eat',    'man'),    # manger → mangeons
                    (r'(.+)er',   'speak',  'parl'),   # parler → parlons, but not jeter, lever, or préférer
                    (r'(.+)ir',   'heal',   'guér'),   # guérir → guérirons
                    (r'(.+re)',   'loose',  'perd'),   # perdre → perdons, but not prendre
                ],
            })),
        RegularInflectionFallbackLookup('noun',
            NestedDictLookup(
                DictLookup('noun lemmas', DictTupleIndexing(['script']), {
                    ('latin',): noun_lemma_population.index(
                        noun_lemma_annotation.annotate(
                            tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/noun-lemmas.tsv'))),
                    ('ipa',): noun_lemma_population.index(
                        noun_lemma_annotation.annotate(
                            tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/noun-ipa-lemmas.tsv'))),
                })),
            NestedDictLookup(
                declension_population.index([
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/lexical-noun-declensions.tsv')),
                    *pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/pronoun-declensions.tsv')),
                ])),
            DictLookup('noun patterns', DictTupleIndexing(['script']), {
                ('latin',): [
                    (r'(.+)al',  'horse', 'chev'),  # cheval → chevaux
                    (r'(.+)ail', 'work',  'trav'),  # travail→ travaux
                    (r'(.+)au',  'bird',  'oise'),  # oiseau → oiseaux
                    (r'(.+)eu',  'fire',  'f'),     # feu    → feaux
                    (r'(.+)ou',  'knee',  'gen'),   # genou  → genoux
                    (r'(.+)',    'book',  'livre'), # livre  → livres
                ],
                ('ipa',): [
                    (r'(.*)al',  'horse', 'ʃə.v'),   # ʃə.val  → ʃə.vo
                    (r'(.*)aj',  'work',  'tʁa.v'),  # tʁa.vaj → tʁa.vo
                    (r'(.*)œf',  'cattle','b'),      # bœf     → bø
                    (r'(.+)',    'book',  'livʁ'),   # livʁ    → livʁ
                ],
            })),
        NestedDictLookup(
            declension_population.index([
                *possessive_pronoun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/pronoun-possessives.tsv')),
                *lexical_noun_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/adjective-agreements.tsv')),
            ])),

    ),
    ModernRomanceRuleSyntax(
        parse_any.tokens('adposition det adj n np clause'),
        'subject personal-indirect-object personal-direct-object verb common-direct-object common-indirect-object adverbial'.split(), 
    ),
    {'language-type':'foreign'},
    list_tools,
    rule_tools,
    RuleFormatting(),
    substitutions = [
        {'n': definiteness}, # needs annotations to simplify the definition of articles
    ]
)

# DEMONSTRATIONS #

pronunciation_demonstration = LanguageSpecificTextDemonstration(
    Orthography('ipa', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_side_note,
    [('∅',''), 
     ('-',''),]
)

foreign_demonstration = LanguageSpecificTextDemonstration(
    Orthography('latin', foreign_language),
    lambda tags, text: text,
    card_formatting.foreign_focus,
    [('∅',''), 
     ('-',''),]
)

emoji_demonstration = LanguageSpecificEmojiDemonstration(
    emoji_casts[2],
    card_formatting.emoji_focus,
)

demonstrations = [
    emoji_demonstration,
    foreign_demonstration,
    pronunciation_demonstration,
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

# vocatives for pronouns are not known
subjectivity_nounform_blacklist = parse.termmask(
    'subjectivity_nounform_blacklist', 
    'subjectivity noun-form',
    '''
    addressee  personal
    addressee  demonstrative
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

mood_tense_polarity_whitelist = parse.termmask(
    'mood_tense_whitelist', 
    'mood tense progress',
    '''
    indicative   present  atelic
    indicative   past     unfinished
    indicative   past     finished
    indicative   future   atelic
    #conditional  present  atelic
    subjunctive  present  atelic
    subjunctive  past     unfinished
    imperative   present  atelic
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

pronoun_traversal = parse.tokenpath(
    'pronoun_traversal', 
    'noun person number gender',
    '''
    man    1 singular neuter   
    woman  2 singular feminine 
    man    3 singular masculine
    woman  3 singular feminine 
    man    1 plural   neuter   
    woman  2 plural   feminine 
    man    3 plural   masculine
    woman  3 plural   feminine 
    ''')

gender_agreement_traversal = parse.tokenpath(
    'gender_agreement_traversal', 
    'gender noun',
    '''
    masculine  man   
    feminine   woman 
    ''')

noun_gender_lookup = (
    noun_gender_population.index([
        *noun_gender_annotation.annotate(
            tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/genders.tsv')),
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
            tsv_parsing.rows('data/inflection/indo-european/romance/french/modern/noun-lemmas.tsv')))
)

# genders that are regularly associated with the ending of a lemma, for nouns that have no gender
noun_gender_patterns = [
    (r'.+ade', {'gender':'feminine'}),
    (r'.+aie', {'gender':'feminine'}),
    (r'.+ine', {'gender':'feminine'}),
    (r'.+[ao]ison', {'gender':'feminine'}),
    (r'.+[ae]nce', {'gender':'feminine'}),
    (r'.+ande', {'gender':'feminine'}),
    (r'.+ette', {'gender':'feminine'}),
    (r'.+[eo]sse', {'gender':'feminine'}),
    (r'.+ise', {'gender':'feminine'}),
    (r'.+ille', {'gender':'feminine'}),
    (r'.+ure', {'gender':'feminine'}),
    (r'.+[gnstx]ion', {'gender':'feminine'}),

    (r'.+[aèiou]ge', {'gender':'masculine'}),
    (r'.+ail', {'gender':'masculine'}),
    (r'.+euil', {'gender':'masculine'}),
    (r'.+ain', {'gender':'masculine'}),
    (r'.+al', {'gender':'masculine'}),
    (r'.+ment', {'gender':'masculine'}),
    (r'.+ard', {'gender':'masculine'}),
    (r'.+eau', {'gender':'masculine'}),
    (r'.+ou', {'gender':'masculine'}),
    (r'.+el', {'gender':'masculine'}),
    (r'.+er', {'gender':'masculine'}),
    (r'.+ier', {'gender':'masculine'}),
    (r'.+ien', {'gender':'masculine'}),
    (r'.+illon', {'gender':'masculine'}),
    (r'.+in', {'gender':'masculine'}),
    (r'.+is', {'gender':'masculine'}),
    (r'.+isme', {'gender':'masculine'}),
    (r'.+oi[rn]', {'gender':'masculine'}),
    (r'.+phone', {'gender':'masculine'}),
    (r'.+scope', {'gender':'masculine'}),
    (r'.+(è|ô|au)me', {'gender':'masculine'}),
    (r'.+[ai][ck]', {'gender':'masculine'}),
    (r'.+ng', {'gender':'masculine'}),
    (r'.+ours', {'gender':'masculine'}),
    (r'.+us', {'gender':'masculine'}),
    (r'.+xe', {'gender':'masculine'}),
]

# nouns without a gender are given one according to the ending of their lemma, or else one that cannot be found,
# so that they display as missing rather than being dropped
dummy_noun_gender_lookup = RegularTagpointFallbackLookup(
    label_editing.termpoint_from_termpoint(noun_gender_lookup, append='dummy'),
    label_editing.token_from_termpoint(noun_lemma_lookup, append='dummy'),
    [(pattern, label_editing.term_from_termaxis(tagpoint, append='dummy')) for (pattern, tagpoint) in noun_gender_patterns],
    {'dummy-gender':'genderless-dummy'})

possession_traversal = parse.tokenpath(
    'possession_traversal', 
    'gender noun',
    '''
    masculine  brother      
    feminine   sister 
    ''')

possessor_possession_whitelist = parse.tokenmask(
    'possessor_possession_whitelist', 
    'possessor-noun noun',
    '''
    man-possessor    brother
    man-possessor    sister
    woman-possessor  brother
    woman-possessor  sister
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
        man    1 plural   neuter   
        woman  2 plural   feminine 
        man    3 plural   masculine
        woman  3 plural   feminine 
        '''), 
    'possessor')

agreement_roles = parse.termmask(
    'agreement_roles', 
    'role subjectivity',
    '''
    stimulus subject
    stimulus direct-object
    ''')

#useful for debugging
def head(store):
    print(str(store)[:3000])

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

deck_path = 'flashcards/romance/french'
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

write(f'{deck_path}/pronoun-declension.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace(['cloze', 'n'])}],
        ) for demonstration in demonstrations],
        defaults.override(
            ((pronoun_traversal * declension_noun_traversal * constant['personal'])
            & noun_template_whitelist)
            - subjectivity_nounform_blacklist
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
             * axis['degree']
             * axis['adjective'])
            & noun_template_whitelist
            & agreement_roles) 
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
