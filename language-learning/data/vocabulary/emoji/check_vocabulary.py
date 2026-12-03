
import csv_functions
import re

english_frequency = csv_functions.tuples_from_csv(
	'../english/frequency_from_subtitles.txt', delimeter=' ')
english_from_frequency = [english for (english, frequency) in english_frequency]

emoji_from_english_tuples = csv_functions.tuples_from_csv('vocabulary.tsv')
emoji_from_english = csv_functions.function_from_dict(
	csv_functions.dict_from_tuples(emoji_from_english_tuples, ['emoji','part-of-speech','english'], ['english','part-of-speech']),
	sentinel = '') 
emoji_fallback_from_english = csv_functions.function_from_dict(
	csv_functions.dict_from_tuples(emoji_from_english_tuples, ['emoji','part-of-speech','english'], ['english'],['emoji']),
	sentinel = '')

english_foreign_tuples = csv_functions.tuples_from_csv('vocabulary-source-swadesh.tsv')

for english in english_from_frequency:
	formatted_english = f'to {english}' if part_of_speech == 'verb' else english
	emojis = [
		emoji_from_english(lemma, part_of_speech),
		emoji_from_english(lemma.lower(), part_of_speech),
		*emoji_fallback_from_english(lemma),
		*emoji_fallback_from_english(lemma.lower()),
	]
	emoji = emojis[0] if emojis else ''
	print(f'{emoji}\t{part_of_speech}\t{english}\t{foreign}')
