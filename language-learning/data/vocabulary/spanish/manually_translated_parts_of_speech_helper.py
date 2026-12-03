import re
import collections

import inflection

import csv_functions

english_frequency = csv_functions.tuples_from_csv('../english/vocabulary/frequency_from_subtitles.txt', delimeter=' ')
english_from_frequency = [english for (english, frequency) in english_frequency]
frequency_from_english = csv_functions.function_from_dict(
	{english:int(frequency) for (english, frequency) in english_frequency},
	sentinel=0)

frequency_tally_tuples = csv_functions.tuples_from_csv('frequency-tallies.tsv')
frequency_from_world_lookup = collections.defaultdict(lambda: 0)
for part_of_speech, word, frequency in frequency_tally_tuples:
	frequency_from_world_lookup[part_of_speech, word] += int(frequency)
frequency_from_word = csv_functions.function_from_dict(frequency_from_world_lookup)

spanish_english = csv_functions.tuples_from_csv('vocabulary-definition-source.tsv')
english_from_spanish_by_definition_lookup = csv_functions.dict_from_tuples(spanish_english, ['spanish','part-of-speech','lemma','text'], ['spanish','part-of-speech'], ['text'])
english_from_spanish_by_definition = csv_functions.function_from_dict(english_from_spanish_by_definition_lookup)

english_spanish = csv_functions.tuples_from_csv('vocabulary-translation-source.tsv')
english_from_spanish_by_translation_lookup = csv_functions.setdict_from_tuples(english_spanish, ['english','part-of-speech','spanish'], ['spanish','part-of-speech'])
english_from_spanish_by_translation = csv_functions.function_from_dict(english_from_spanish_by_translation_lookup)

def get_common_translations(valid_translations, frequency_function, frequency_range_factor):
	if not valid_translations:
		return valid_translations
	else:
		sorted_translations = sorted(valid_translations, key=lambda translation:-frequency_function(translation.strip()))
		sorted_translation_frequencies = [frequency_function(translation.strip()) for translation in sorted_translations]
		return [translation 
			for (i, translation) in enumerate(sorted_translations) 
			if i == 0 or sorted_translation_frequencies[i] > sorted_translation_frequencies[0]/frequency_range_factor]

words = [(part_of_speech, word) for (part_of_speech, word) in frequency_from_world_lookup]
words = sorted(words, key=lambda pair: -frequency_from_word(*pair))
for part_of_speech, word in words:
	translations = english_from_spanish_by_translation(word, part_of_speech)
	formatted_translations = '; '.join([f'to {english}' if part_of_speech == 'verb' else english 
			for i, english in enumerate(sorted(get_common_translations(translations, frequency_from_english, 30), key=frequency_from_english)) 
			if i < 3])
	definition = english_from_spanish_by_definition(word, part_of_speech)
	if part_of_speech in ['article', 'conjunction', 'determiner', 'interjection', 'particle', 'preposition', 'pronoun']:
		finalized_translation = definition if 0 < len(definition) and len(definition) < len(formatted_translations) else formatted_translations
		print(part_of_speech, '\t', word, '\t', frequency_from_world_lookup[(part_of_speech, word)], '\t', 
				finalized_translation, '\t', definition, '\t', '; '.join(translations))

