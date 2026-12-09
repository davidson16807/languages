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
        case   :  nominative accusative instrumental dative ablative genitive locative vocative
        motion :  approached acquired associated departed leveraged surpassed
        role   :  agent patient stimulus location possessor interior surface presence aid lack interest time
        degree :  positive comparative

        progress: atelic unfinished finished
        tense  :  present past future
        voice  :  active middle passive
        mood   :  indicative conditional imperative optative
    '''),
    **parse_any.tokens_from_token('''
        verb : 
        noun : 
        adjective: 
    '''),
}

# TERMS #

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
lexical_noun_annotation = lexical_noun_annotation.restrict(foreign_terms_from_termaxis)

# LANGUAGES #

foreign_language = Language(
    ListSemantics(
        case_usage_population.index(
            case_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/indo-iranian/sanskrit/classic/case-usage.tsv'))),
        mood_usage_population.index(
            mood_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/indo-iranian/sanskrit/classic/mood-usage.tsv'))),
        aspect_usage_population.index(
            aspect_usage_annotation.annotate(
                tsv_parsing.rows('data/inflection/indo-european/aspect-usage.tsv'))),
    ),
    ListGrammar(
        RegularInflectionFallbackLookup('verb',
            verb_lemma_population.index([]),
            NestedDictLookup(
                conjugation_population.index([
                    *finite_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/indo-iranian/sanskrit/classic/conjugations.tsv')),
                ])),
            UniformDictLookup([])),
        RegularInflectionFallbackLookup('noun',
            noun_lemma_population.index([]),
            NestedDictLookup(
                declension_population.index([
                    *lexical_noun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/indo-iranian/sanskrit/classic/lexical-noun-declensions.tsv')),
                    *pronoun_annotation.annotate(
                        tsv_parsing.rows('data/inflection/indo-european/indo-iranian/sanskrit/classic/pronoun-declensions.tsv')),
                ])),
            UniformDictLookup([])),
        RegularInflectionFallbackLookup('noun',
            noun_lemma_population.index([]),
            NestedDictLookup(
                declension_population.index([])),
            UniformDictLookup([])),
    ),
    RuleSyntax(
        parse_any.tokens('adposition det adj n np clause'),
        parse_any.terms('subject adverbial indirect-object direct-object verb'), 
        parse_any.terms('interrogative subject adverbial indirect-object direct-object verb'), 
    ),
    {'language-type':'foreign'},
    list_tools,
    rule_tools,
    RuleFormatting(),
    substitutions = []
)