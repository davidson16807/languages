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
        subjectivity: subject addressee direct-object indirect-object adverbial adnominal

        gender :  masculine feminine neuter
        number :  singular plural
        motion :  approached acquired associated departed leveraged surpassed
        role   :  agent patient stimulus possessor location interior surface presence aid lack interest time company
        degree :  positive comparative superlative

        progress: atelic unfinished finished
        tense  :  present past future
        voice  :  active passive
        mood   :  indicative subjunctive imperative
    '''),
    **parse_any.tokens_from_token('''
        adjective:tall holy poor mean old nimble swift jovial
        verb   :  be be-able want become go carry eat love advise capture hear
        noun   :  man day hand night thing name son war air boy animal star tower horn sailor foundation echo phenomenon vine myth atom nymph comet 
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
                tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/case-usage.tsv'))),
        mood_usage_population.index(
            mood_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/mood-usage.tsv'))),
        aspect_usage_population.index(
            aspect_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/aspect-usage.tsv'))),
        debug=True,
    ),
    ListGrammar(
        RegularInflectionFallbackLookup('verb',
            verb_lemma_population.index(
                verb_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/verb-lemmas.tsv'))),
            NestedDictLookup(
                conjugation_population.index([
                    *finite_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/finite-conjugations.tsv')),
                    *nonfinite_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/nonfinite-conjugations.tsv')),
                ])),
            UniformDictLookup([
                (r'(.+)[ōo]', 'love', 'am'), # amō → amābam
            ])),
        RegularInflectionFallbackLookup('noun',
            noun_lemma_population.index(
                noun_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/noun-lemmas.tsv'))),
            NestedDictLookup(
                declension_population.index([
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/lexical-noun-declensions.tsv')),
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/adjective-agreements.tsv')),
                    *pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/pronoun-declensions.tsv')),
                ])),
            UniformDictLookup([
                (r'(\w+)a',  'sailor', 'naut'), # nauta  → nautae
                (r'(\w+)um', 'war',    'bell'), # bellum → bella
                (r'(\w+)us', 'horse',  'equ'),  # equus  → equī
                (r'(\w+)ius','son',    'fil'),  # filius → filī
                (r'(\w+)r',  'boy',    'pue'),  # puer   → puerī
                (r'(\w+)is', 'tower',  'turr'), # turris → turrēs
            ])),
        RegularInflectionFallbackLookup('noun',
            noun_lemma_population.index(
                noun_lemma_annotation.annotate(
                    tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/adjective-lemmas.tsv'))),
            NestedDictLookup(
                declension_population.index([
                    *possessive_pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/pronoun-possessives.tsv')),
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/adjective-agreements.tsv')),
                ])),
            UniformDictLookup([
                (r'(\w+)us', 'happy', 'laet'), # laetus → laeta
            ])),
        debug=True,
    ),
    RuleSyntax(
        parse_any.tokens('adposition det n adj np clause'),
        parse_any.terms('subject adverbial indirect-object direct-object verb'), 
        parse_any.terms('interrogative subject adverbial indirect-object direct-object verb'), 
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
    emoji_casts[3],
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
    adverbial      acquired
    adverbial      associated
    adverbial      departed
#    adverbial      surpassed
#    adverbial      leveraged
    adnominal associated
    ''')

subjectivity_person_blacklist = parse.termmask(
    'subjectivity_person_blacklist', 
    'subjectivity person',
    '''
    addressee  3
    addressee  1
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
    subjunctive  present
    subjunctive  past
    imperative   present
    imperative   future
    ''')

finite_tense_progress_traversal = parse.termpath(
    'finite_tense_progress_traversal', 
    'tense progress',
    '''
    present  atelic
    future   atelic
    past     unfinished
    past     finished
    present  finished
    future   finished
    ''')

nonfinite_tense_progress_whitelist = parse.termmask(
    'nonfinite_tense_progress_whitelist', 
    'tense progress',
    '''
    present  atelic
    past     finished
    future   atelic
    ''')

nonfinite_tense_progress_blacklist = parse.termmask(
    'nonfinite_tense_progress_blacklist', 
    'tense progress',
    '''
    past  finished
    ''')

voice_progress_whitelist = parse.termmask(
    'voice_progress_whitelist', 
    'voice progress',
    '''
    active   atelic
    active   unfinished
    active   finished
    passive  atelic
    passive  unfinished
    ''')

verb_progress_blacklist = parse.termmask(
    'verb_progress_blacklist', 
    'verb progress',
    '''
    become  finished
    ''')

verb_mood_blacklist = parse.termmask(
    'verb_mood_blacklist', 
    'verb mood',
    '''
    be-able  imperative
    want     imperative
    ''')

mood_progress_blacklist = parse.termmask(
    'mood_progress_blacklist', 
    'mood progress',
    '''
    imperative  finished
    ''')

verb_voice_blacklist = parse.termmask(
    'verb_voice_blacklist', 
    'verb  voice',
    '''
    be       passive
    be-able  passive
    want     passive
    become   passive
    ''')

pronoun_traversal = parse.tokenpath(
    'pronoun_traversal', 
    'noun-form distance noun person number gender',
    '''
    personal      proximal man    1 singular neuter   
    personal      proximal woman  2 singular feminine 
    personal      proximal man    3 singular masculine
    personal      proximal woman  3 singular feminine 
    personal      proximal snake  3 singular neuter   
    personal      proximal man    1 plural   neuter   
    personal      proximal woman  2 plural   feminine 
    personal      proximal man    3 plural   masculine
    personal      proximal woman  3 plural   feminine 
    personal      proximal man    3 plural   neuter   
    ''')

correlative_traversal = parse.tokenpath(
    'correlative_traversal', 
    'noun-form distance noun person number gender',
    '''
    interrogative proximal man    3 singular masculine
    interrogative proximal woman  3 singular feminine 
    interrogative proximal thing  3 singular neuter   
    interrogative proximal man    3 plural   masculine
    interrogative proximal woman  3 plural   feminine 
    interrogative proximal thing  3 plural   neuter   
    demonstrative proximal man    3 singular masculine
    demonstrative proximal woman  3 singular feminine 
    demonstrative proximal thing  3 singular neuter   
    demonstrative proximal man    3 plural   masculine
    demonstrative proximal woman  3 plural   feminine 
    demonstrative proximal thing  3 plural   neuter   
    demonstrative medial   man    3 singular masculine
    demonstrative medial   woman  3 singular feminine 
    demonstrative medial   thing  3 singular neuter   
    demonstrative medial   man    3 plural   masculine
    demonstrative medial   woman  3 plural   feminine 
    demonstrative medial   thing  3 plural   neuter   
    demonstrative distal   man    3 singular masculine
    demonstrative distal   woman  3 singular feminine 
    demonstrative distal   thing  3 singular neuter   
    demonstrative distal   man    3 plural   masculine
    demonstrative distal   woman  3 plural   feminine 
    demonstrative distal   thing  3 plural   neuter   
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
            tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/genders.tsv')),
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
            tsv_parsing.rows('data/inflection/indo-european/romance/latin/classic/noun-lemmas.tsv')))
)

# genders that are regularly associated with the ending of a lemma, for nouns that have no gender
noun_gender_patterns = [
    (r'.+(?:tiō|siō)', {'gender':'feminine'}), # nātiō
    (r'.+a', {'gender':'feminine'}), # fēmina
    (r'.+us', {'gender':'masculine'}), # lupus
    (r'.+um', {'gender':'neuter'}), # bellum
    (r'.+(?:or|er)', {'gender':'masculine'}), # victor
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
    neuter     name     
    ''')

possessor_possession_whitelist = parse.tokenmask(
    'possessor_possession_whitelist', 
    'possessor-noun noun',
    '''
    man-possessor    brother
    man-possessor    sister
    man-possessor    gift
    woman-possessor  brother
    woman-possessor  sister
    woman-possessor  gift
    snake-possessor  brother
    snake-possessor  sister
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
    (((((
          axis['valency']
        * finite_tense_progress_traversal
        * axis['mood'])
        & mood_tense_whitelist) 
        * axis['voice'])
        & voice_progress_whitelist)
        * axis['verb'])
    - verb_progress_blacklist
    - verb_mood_blacklist
    - verb_voice_blacklist
    - mood_progress_blacklist
) * constant['subject'] 

conjugation_traversal = dummy_noun_gender_lookup(template_dummy_lookup(tense_progress_mood_voice_verb_traversal))

roles = parse_any.termspace('role', 'role', 
    'role: stimulus location possessor interior surface presence aid lack interest time company')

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

deck_path = 'flashcards/romance/latin'
deck_format = 'html'

write(f'{deck_path}/nonfinite-conjugation.{deck_format}', 
    deck_generation.generate(
        [
            emoji_demonstration.generator(),
            foreign_demonstration.generator(
                tree_lookup = UniformDictLookup(
                    'clause [speaker finite [vp v figure]] [adverbial np clause [test infinitive [np n] [vp cloze v verb]] [dummy np [adposition] n]]',)
            ),
            native_english_demonstration.generator(
                tree_lookup = UniformDictLookup(
                    'adverbial clause [speaker finite [np n] [vp v figure]] [adverbial np clause [test [np n] [vp cloze v verb]] [dummy np [adposition] n]] ',)
            ),
        ],
        defaults.override(
            ((  conjugation_traversal 
              & nonfinite_tense_progress_whitelist) 
              - nonfinite_tense_progress_blacklist
              - constant['imperative'])
        ),
        tag_templates ={
            'test'    : parse.term_from_termaxis('personal associated agent subject'),
            'dummy'   : parse.term_from_termaxis('lexical 3 singular'),
            'speaker' : parse.term_from_termaxis('personal associated agent subject 1 singular masculine sapient man familiar present simple active atelic indicative'),
        },
    ))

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
              & nonfinite_tense_progress_whitelist
              & constant['indicative']
              & constant['atelic'])
        ),
        tag_templates ={
            'test'    : parse.term_from_termaxis('lexical definite associated agent subject'),
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'participle' : parse.term_from_termaxis('lexical definite participle subject'),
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
            RegularTagpointFallbackLookup(noun_gender_lookup, noun_lemma_lookup, noun_gender_patterns, {'gender':'genderless'})(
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
            ((pronoun_traversal * declension_noun_traversal)
            & noun_template_whitelist)
            - subjectivity_person_blacklist
        ),
        tag_templates ={
            'dummy'      : parse.term_from_termaxis('lexical 3 singular'),
            'test'       : parse.term_from_termaxis(''),
        },
    ))

write(f'{deck_path}/correlative-declension.{deck_format}', 
    deck_generation.generate(
        [demonstration.generator(
            tree_lookup = template_tree_lookup,
            substitutions = [{'declined': list_tools.replace(['cloze', 'n'])}],
        ) for demonstration in demonstrations],
        defaults.override(
            ((correlative_traversal * declension_noun_traversal)
            & noun_template_whitelist)
            - subjectivity_person_blacklist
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
