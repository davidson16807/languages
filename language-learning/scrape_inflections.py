# HUMAN WRITTEN

# built-in libraries
import collections
import os
import requests
import sys
import time

# 3rd party libraries
from bs4 import BeautifulSoup

# in-house libraries
from tools.terms import write
from tools.parsing import TokenParsing

'''
USAGE: python scrape_inflections.py <language-code> <output-directory>
	e.g. python scrape_inflections.py sv data/inflection/indo-european/germanic/swedish/modern

For every (part-of-speech, lemma) pair in translations.tsv,
translations whose language code matches <language-code> are crawled in order until one is found that has an inflection table,
and the tables of that translation are written to "scraped-<part-of-speech>s.tsv".
Lemmas that already appear in vetted tables are skipped, unless --rescrape is given.
Genders of nouns are also written to "scraped-genders.tsv", next to the headword of the translation that has them.
'''

class Uniform:
    def __init__(self, value):
        self.value = value
    def __iter__(self):
        return self
    def __next__(self):
        return self.value

class TableScraping:
	def __init__(self, ops):
		self.ops = ops
	def scrape(self, parsing, lemma_html):
		for (lemma, html) in lemma_html:
			soup = BeautifulSoup(html)
			bunched = self.ops.bunch(
				Uniform([lemma]), 
				parsing.parse(soup))
			# print a progress indicator since rate limiting slows us down considerably
			print('\t'.join(['    ' if bunched else 'FAIL', lemma]))
			for row in bunched:
				yield row

class RowMajorTableOps:
	def __init__(self):
		pass
	def stack(self, *tables):
		return [row
			for table in tables
			for row in table
		]
	def bunch(self, *tables):
		return [[cell 
				for row  in rows
				for cell in row]
			for rows in zip(*tables)]

class RowMajorTableText:
	def __init__(self, cellbreak=',', linebreak='\n'):
		self.cellbreak = cellbreak
		self.linebreak = linebreak
	def parse(self, table): 
		[[cell for cell in row.split(self.cellbreak)]
			for row in  table.split(self.linebreak)]
	def format(self, table): 
		for row in table:
			yield self.cellbreak.join([
				cell.replace(self.cellbreak, '').replace(self.linebreak, '') 
				for cell in row])

class RowMajorWikiTableHtml:
	def __init__(self, ops, part_of_speech_text, table_texts, language_id, language_code=None, table_count=1):
		self.ops = ops
		self.part_of_speech_text = part_of_speech_text
		self.table_texts = table_texts
		self.language_id = language_id
		self.language_code = language_code
		self.table_count = table_count
	def body(self, content): 
		def extract(source, extractions):
			remainder = source.text
			for extraction in extractions:
				remainder = remainder.replace(extraction.text, '')
			return [remainder, *[extraction.text for extraction in extractions]]
		def maxi(vectors, i):
			return max([0,*[vector[i]+1 for vector in vectors]])
		def span(attrs, span):
			return int(attrs[span]) if span in attrs and '%' not in attrs[span] else 1
		cells = {}
		for (y, row) in enumerate(content.select('tr')):
			x = 0
			for cell in row.select('td,th'):
				while (x,y,0) in cells: x+=1
				colspan = span(cell.attrs, 'colspan')
				rowspan = span(cell.attrs, 'rowspan')
				lines = (extract(cell, cell.select('span.tr')) if cell.name == 'td' else [cell.text.lower()])
				for dx in range(colspan):
					for dy in range(rowspan):
						for (z, line) in enumerate(lines):
							cells[(x+dx,y+dy,z)] = line
		lx = maxi(cells.keys(), 0)
		ly = maxi(cells.keys(), 1)
		lz = maxi(cells.keys(), 2)
		for y in range(ly):
			yield [(cells[(x,y,z)] if (x,y,z) in cells else '') 
				for x in range(lx)
				for z in range(lz)]
	def parse(self, soup):
		header = lambda level_id: [f'h{i}' for i in range(level_id,7)]
		language_section = soup.find(header(1), id=self.language_id)
		if language_section:
			level_id = int(language_section.name.replace('h',''))
			part_of_speech_section = language_section.find_next(header(level_id+1), text=self.part_of_speech_text)
			if part_of_speech_section:
				for section in part_of_speech_section.find_all_next(header(level_id+2), text=self.table_texts):
					for i in range(self.table_count):
						section2 = section.find_next('table')
						if not section2:
							break
						else:
							if not self.language_code or section2.select(f'span[lang="{self.language_code}"]'):
								for row in self.body(section2):
									yield row
								section = section2

class GreekRowMajorWikiTableHtml(RowMajorWikiTableHtml):
	def __init__(self, ops):
		self.ops = ops
	def dialect(self, head): 
		head = head
		dialect = head.select_one('.extiw')
		# if dialect:
		# 	return dialect.text.lower()
		return head.text or ''
	def parse(self, soup):
		lemma = soup.select_one('h1').text
		for frame in soup.select('.NavFrame'):
			for row in self.ops.bunch(
					Uniform([lemma, self.dialect(frame.select_one('.NavHead'))]), 
					self.body(frame.select_one('.NavContent'))):
				yield row

class GenderWikiHtml:
	def __init__(self, ops, part_of_speech_text, language_id):
		self.ops = ops
		self.part_of_speech_text = part_of_speech_text
		self.language_id = language_id
	def parse(self, soup):
		header = lambda level_id: [f'h{i}' for i in range(level_id,7)]
		language_section = soup.find(header(1), id=self.language_id)
		if language_section:
			level_id = int(language_section.name.replace('h',''))
			part_of_speech_section = language_section.find_next(header(level_id+1), text=self.part_of_speech_text)
			if part_of_speech_section:
				headword = part_of_speech_section.find_next('strong', class_='headword')
				gender_section = headword.find_next('span', class_='gender') if headword else None
				if gender_section and gender_section.find_previous('strong', class_='headword') is headword:
					for gender in (gender_section.text
										.replace('n','neuter')
										.replace('m','masculine')
										.replace('f','feminine')
										.split(' or ')):
						yield [headword.text, gender]


ops = RowMajorTableOps()
scraping = TableScraping(ops)
parsing = TokenParsing()
formatting = RowMajorTableText('\t','\n')

# HUMAN VETTED

tables_for_part_of_speech = {
	'numeral':      ''.split(),
	'noun':         'lexical-noun-declensions.tsv'.split(),
	'verb':         'conjugations.tsv finite-conjugations.tsv nonfinite-conjugations.tsv'.split(),
	'adjective':    'adjective-agreements.tsv'.split(),
	'determiner':   ''.split(),
	'article':      ''.split(),
	'pronoun':      ''.split(),
	'adverb':       ''.split(),
	'conjunction':  ''.split(),
	'interjection': ''.split(),
}

# the wiktionary section headers that are searched for tables, by part of speech
section_texts_for_part_of_speech = {
	'numeral':      ('Numeral',      ['Declension','Inflection']),
	'noun':         ('Noun',         ['Declension','Inflection']),
	'verb':         ('Verb',         ['Conjugation','Inflection']),
	'adjective':    ('Adjective',    ['Declension','Inflection']),
	'determiner':   ('Determiner',   ['Declension','Inflection']),
	'article':      ('Article',      ['Declension','Inflection']),
	'pronoun':      ('Pronoun',      ['Declension','Inflection']),
	'adverb':       ('Adverb',       ['Inflection']),
	'conjunction':  ('Conjunction',  ['Inflection']),
	'interjection': ('Interjection', ['Inflection']),
}

# language specific settings, reproduced from the calls in scrape_special_inflections.py
table_count_for_language_code = {
	# Finnish, Georgian, Hungarian, and Quechua spread noun declensions across 2 tables
	'hi':  {'verb':3},
	'fi':  {'noun':2},
	'ka':  {'noun':2},
	'hu':  {'noun':2},
	'qu':  {'noun':2},
	'hit': {'noun':2, 'verb':2},
	'sa': {'adjective':3},
}
# languages whose tables do not mark their cells with a "lang" attribute
unmarked_language_codes = {'xtg', 'kw', 'ta', 'hit'}

class Translation:
	def __init__(self, part_of_speech, intent, lemma, gloss, language_code, url, language_id=None):
		self.part_of_speech = part_of_speech
		self.intent = intent
		self.lemma = lemma
		self.gloss = gloss
		self.language_code = language_code
		self.url = url
		self.language_id = None if language_id is None else language_id.split(':')[0] 

def parse_translations(text):
	translations = []
	for row in text.split('\n'):
		if not row.startswith('#'):
			parameters = row.split('\t')
			if len(parameters) >= 8:
				_, part_of_speech, intent, lemma, word_url, gloss, language_code, translation_url = parameters[:8]
				translations.append(Translation(part_of_speech, intent, lemma, gloss, language_code, *translation_url.split('#')))
	return translations

rescrape = '--rescrape' in sys.argv[1:]

translations = []

with open('translations.tsv','r') as file:
	translations += parse_translations(file.read())

with open('translation-specializations.tsv','r') as file:
	translations += parse_translations(file.read())

with open('translation-languages.tsv','r') as file:
	code_directories = [
		list(cell.strip() for cell in row.split('\t'))[1:]
		for row in file.read().split('\n')
		if row.strip() and not row.startswith('#')
	]

for target_language_code, output_directory in code_directories:

	cache_directory = os.path.join('cache', output_directory)
	scrape_directory = os.path.join('data', 'inflection', output_directory)

	language_translations = [translation 
		for translation in translations 
		if translation.language_code == target_language_code]

	count_for_language_id = collections.Counter([
		translation.language_id
		for translation in language_translations
		if translation.language_id
	])

	if not language_translations:
		print(f'no translations found for language code: "{target_language_code}"')
		sys.exit(1)

	if not count_for_language_id:
		print(f'no wiktionary language section could be determined for language code: "{target_language_code}"')
		sys.exit(1)

	# the wiktionary section id (e.g. "Old_English") is the anchor that is most often used in translation urls
	if len(count_for_language_id) != 1:
		print(f'more than one language id found for code "{target_language_code}": ' + 
			','.join([str(language_id) for language_id in count_for_language_id]))

	translations_for_part_of_speech_lemma = collections.defaultdict(list)
	for translation in language_translations:
		translations_for_part_of_speech_lemma[(translation.part_of_speech, translation.lemma)].append(translation)

	lemmas_for_part_of_speech = collections.defaultdict(list)
	for (part_of_speech, lemma) in translations_for_part_of_speech_lemma:
		lemmas_for_part_of_speech[part_of_speech].append(lemma)

	((language_id, _),) = count_for_language_id.most_common(1)

	os.makedirs(cache_directory, exist_ok=True)
	os.makedirs(scrape_directory, exist_ok=True)

	def filepath_for_url(url):
		url = url.split('#')[0]
		filestem = url.split('/')[-1]
		filepath = os.path.join(cache_directory, f'{filestem}.html')
		return filepath

	def html_for_filepath(filepath):
		with open(filepath, 'r', encoding='utf-8') as file:
			return file.read()

	for part_of_speech, lemmas in lemmas_for_part_of_speech.items():
		part_of_speech_text, table_texts = section_texts_for_part_of_speech[part_of_speech]
		table_count = table_count_for_language_code.get(target_language_code, {}).get(part_of_speech, 1)
		table_parsing = (
			GreekRowMajorWikiTableHtml(ops) if target_language_code == 'grc' and part_of_speech == 'verb' else
			RowMajorWikiTableHtml(ops, part_of_speech_text, table_texts, language_id, target_language_code, table_count))
		gender_parsing = GenderWikiHtml(ops, part_of_speech_text, language_id)

		done = set()
		for table_filename in tables_for_part_of_speech[part_of_speech]:
			table_filepath = os.path.join(scrape_directory, table_filename)
			if os.path.exists(table_filepath):
				with open(table_filepath,'r') as file:
					print(table_filepath)
					done |= {
						row.strip().split('\t')[0]
						for row in file.read().split('\n')
						if row.strip() and not row.startswith('*')
					}

		lemma_html = [
			(lemma, html_for_filepath(filepath))
			for lemma in lemmas
			if (rescrape or lemma not in done)
			and (part_of_speech, lemma) in translations_for_part_of_speech_lemma
			for translation in translations_for_part_of_speech_lemma[(part_of_speech, lemma)]
			if os.path.exists(filepath:=filepath_for_url(translation.url))
		]

		if lemma_html:

			if part_of_speech == 'noun':
				write(os.path.join(scrape_directory, f'scraped-genders.tsv'),
					formatting.format(
						scraping.scrape(gender_parsing, lemma_html)
					)
				)

			# TODO for gothic: ([^a-zA-Z ōēāƕþ,])(?=[a-zA-Z ōēāƕþ]) → \1\t

			write(os.path.join(scrape_directory, f'scraped-{part_of_speech}s.tsv'),
				formatting.format(
					scraping.scrape(table_parsing, lemma_html)
				)
			)
