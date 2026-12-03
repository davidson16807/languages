import csv_functions

emoji_from_english_tuples = csv_functions.tuples_from_csv('../../emoji/vocabulary.tsv')
emoji_from_english = csv_functions.function_from_dict(
	csv_functions.dict_from_tuples(emoji_from_english_tuples, ['emoji','part-of-speech','english'], ['english','part-of-speech']),
	sentinel = '') 
emoji_fallback_from_english = csv_functions.function_from_dict(
	csv_functions.dict_from_tuples(emoji_from_english_tuples, ['emoji','part-of-speech','english'], ['english'],['emoji']),
	sentinel = '')

frequency_tally_tuples = csv_functions.tuples_from_csv('frequency_tallies.tsv')
for part_of_speech, word, frequency in frequency_tally_tuples:
	emojis = {
		*[emoji_from_english(word, part_of_speech)],
		*[emoji_from_english(word.lower(), part_of_speech)],
		*[emoji_fallback_from_english(word)],
		*[emoji_fallback_from_english(word.lower())],
	}
	emoji_text = ' '.join(emojis)
	print(f'{word}\t{part_of_speech}\t{emoji_text}')
