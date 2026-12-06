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
        degree :  positive comparative

        progress: atelic
        tense  :  present past
        voice  :  active middle
        mood   :  indicative subjunctive imperative optative
    '''),
    **parse_any.tokens_from_token('''
        verb : be become carry leave work do ask stretch know set protect be-red set-down want-to-see renew say point-out
        noun : man mare animal enemy seed father water cow sea fight cloud stone woman brother sister
        adjective: young old upset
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

foreign_language = Language(
    ListSemantics(
        case_usage_population.index(
            case_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/case-usage.tsv'))),
        mood_usage_population.index(
            mood_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/mood-usage.tsv'))),
        aspect_usage_population.index(
            aspect_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/aspect-usage.tsv'))),
    ),
    ListGrammar(
        RegularInflectionFallbackLookup('verb',
            verb_lemma_population.index(
                verb_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/verb-lemmas.tsv'))),
            NestedDictLookup(
                conjugation_population.index([
                    *finite_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/finite-conjugations.tsv')),
                    *nonfinite_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/nonfinite-conjugations.tsv')),
                ])),
            UniformDictLookup([
                (r'(.*)-',   'carry', 'bʰér'), # sérpeti → sérpoh₂
                (r'(.*)eti', 'carry', 'bʰér'), # sérpeti → sérpoh₂
                # (r'(.*)ti',  'eat',   'h₁éd'), # h₁édti  → h₁édmi
            ])),
        RegularInflectionFallbackLookup('noun',
            noun_lemma_population.index(
                noun_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/noun-lemmas.tsv'))),
            NestedDictLookup(
                declension_population.index([
                    *pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/pronoun-declensions.tsv')),
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/lexical-noun-declensions.tsv')),
                ])),
            UniformDictLookup([
                (r'(.*)-',   'wolf',   'wĺ̥kʷ'),   # wĺ̥kʷos    → wĺ̥kʷosyo
                (r'(.*)os',  'wolf',   'wĺ̥kʷ'),   # wĺ̥kʷos    → wĺ̥kʷosyo
                (r'(.*)ós',  'nest',   'nisd'),   # h₁rudʰrós → h₁rudʰrósyo
                (r'(.*)éh₂', 'nest',   'h₁éḱw'),  # h₁éḱwéh₂  → h₁éḱwéh₂s
                (r'(.*)om',  'gift',   'déh₃n'),  # déh₃nom   → déh₃nosyo
                (r'(.*)óm',  'egg',    'h₂ōwy'),  # h₂ōwyóm   → h₂ōwyósyo
                (r'(.*)r',   'star',   'h₂stḗ'),  # h₂stḗr    → h₂strés
                (r'(.*)us',  'boat',   'néh₂'),   # néh₂us    → neh₂wéh₁ 
                (r'(.*)us',  'tree',   'dór'),    # dóru      → dréws 
                # (r'(.*)n̥', 'seed',   'ǵénh₁m'), # ǵénh₁mn̥   → ǵn̥h₁méns
                # (r'(.*)is','thought','mént'),   # h₂éwis    → mn̥téys 
            ])),
        RegularInflectionFallbackLookup('noun',
            noun_lemma_population.index(
                noun_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/adjective-lemmas.tsv'))),
            NestedDictLookup(
                declension_population.index([
                    *possessive_pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/pronoun-possessives.tsv')),
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/adjective-agreements.tsv')),
                ])),
            UniformDictLookup([
                (r'(.*)-',   'young', 'h₂yuHn̥ḱ'), # h₂yuHn̥ḱós → h₂yuHn̥ḱéh₂
                (r'(.*)ós',  'young', 'h₂yuHn̥ḱ'), # h₂yuHn̥ḱós → h₂yuHn̥ḱéh₂
                # (r'(.*)nts', 'old',   'ǵérh₂o' ), # ǵérh₂onts → ǵr̥h₂éntih₂
                # (r'(.*)is',  'upset', 'tréyst' ), # tréystis  → tristéys
            ])),
    ),
    RuleSyntax(
        parse_any.tokens('adposition det adj n np clause'),
        parse_any.terms('subject adverbial indirect-object direct-object verb'), 
    ),
    {'language-type':'foreign'},
    list_tools,
    rule_tools,
    RuleFormatting(),
    substitutions = []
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
    3  plural   masculine
    ''')

mood_tense_whitelist = parse.termmask(
    'mood_tense_whitelist',
    'mood tense',
    '''
    indicative   present
    indicative   past
    subjunctive  present
    imperative   present
    optative     present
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
            tsv_parsing.rows('data/inflection/indo-european/proto-indo-european/sihler/genders.tsv')),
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
    (r'.+[eé]h₂', {'gender':'feminine'}), # *gʷénh₂
    (r'.+[oó]s', {'gender':'masculine'}), # *wĺ̥kʷos
    (r'.+[oó]m', {'gender':'neuter'}), # *yugóm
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
    neuter     gift
    ''')

possessor_possession_whitelist = parse.tokenmask(
    'possessor_possession_whitelist', 
    'possessor-noun noun',
    '''
    man-possessor    brother
    man-possessor    sister
    man-possessor    house
    woman-possessor  brother
    woman-possessor  sister
    woman-possessor  house
    ''')

possessor_pronoun_traversal = label_editing.termpath(
    parse.tokenpath(
        'possessor_pronoun_traversal', 
        'noun person number gender',
        '''
        man    1 singular neuter   
        woman  2 singular feminine 
        man    1 plural   neuter   
        woman  2 plural   feminine 
        '''), 
    'possessor')

verb_voice_blacklist = parse.termmask(
    'verb_voice_blacklist', 
    'verb  voice',
    '''
    know     middle
    ''')

#useful for debugging
def head(store, n=3000):
    print(str(store)[:n])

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
    'role: stimulus possessor location interior surface presence aid lack interest time')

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

write('flashcards/proto-indo-european/finite-conjugation.html', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = UniformDictLookup(
                'clause [test [np n] [vp cloze v verb]] [dummy np [adposition] n]',)
        ) for demonstration in demonstrations],
        defaults.override((
              conjugation_subject_traversal 
            * conjugation_traversal) 
            - verb_voice_blacklist
        ),
        tag_templates ={
            'test'    : parse.term_from_termaxis('personal associated agent subject'),
            'dummy'   : parse.term_from_termaxis('lexical 3 singular'),
        },
    ))

"""
write('flashcards/proto-indo-european/participle-declension.html', 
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

deck_path = 'flashcards/proto-indo-european'
deck_format = 'html'

write(f'flashcards/{foreign_folder}/adpositions.{deck_format}', 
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

write(f'flashcards/{foreign_folder}/lexical-noun-declension.{deck_format}',
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace(['cloze', 'n'])}],
        ) for demonstration in demonstrations],
        defaults.override(
            (declension_noun_traversal * axis['number'] * axis['noun'])
                & noun_template_whitelist
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('lexical definite'),
        },
    ))

write(f'flashcards/{foreign_folder}/pronoun-declension.{deck_format}', 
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

write(f'flashcards/{foreign_folder}/adjective-agreement.{deck_format}', 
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
            & noun_template_whitelist) 
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis('lexical definite'),
        },
    ))

write(f'flashcards/{foreign_folder}/pronoun-possessives.{deck_format}', 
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
 