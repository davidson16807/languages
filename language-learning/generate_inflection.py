# built-in libraries
import re
import sys

# 3rd party libraries
from wikitextprocessor import Wtp

# in-house libraries
from wikitables import WikiTables

'''
USAGE: python expand_inflection.py <wiktionary-database> <title> <lemma>
	e.g. python expand_inflection.py enwiktionary.db गच्छति go

Generates the wikitext of the wiktionary page <title> using wikitextprocessor,
converts each of its tables to a list of lists using wikitables.py,
and prints the tables as they would appear in a scraped-*.tsv file, with each row prefixed by <lemma>.
'''

# reproduced from scrape_inflections.py

class Uniform:
    def __init__(self, value):
        self.value = value
    def __iter__(self):
        return self
    def __next__(self):
        return self.value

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

database, language_code, title, lemma = sys.argv[1:5]
extra_arguments = sys.argv[5:]

def present_forms_from_root(wikitext):
	'''the forms listed by `|pres=` in the first {{sa-root deriv}} of a root page, e.g. ["śṛṇóti", "śṛṇuté"]'''
	match = re.search(r'\{\{sa-root deriv[^{}]*?\|\s*pres\s*=\s*([^|}]*)', wikitext)
	return [form.strip() for form in match.group(1).split(',') if form.strip()] if match else []

def wikitext_template(*arguments):
	'''the wikitext of a template call, e.g. "{{sa-conj|pres|gácchati}}"'''
	return '{{' + '|'.join(arguments) + '}}'

wtp = Wtp(db_path=database, lang_code='en', project='wiktionary')

if language_code == 'hi':
	call = wikitext_template('hi-conj', *extra_arguments)
elif language_code == 'sa':
	page = wtp.get_page(title)
	# without a root page, <title> is itself taken to be the 3rd person singular present
	forms = present_forms_from_root(page.body) if page and page.body else [title]
	if not forms:
		sys.exit(f'no present form listed in {{{{sa-root deriv|pres=...}}}} on root page: "{title}"')
	call = wikitext_template('sa-conj', 'pres', forms[0], *extra_arguments)
else:
	sys.exit(f'unsupported language code: "{language_code}", expected "hi" or "sa"')

ops = RowMajorTableOps()
formatting = RowMajorTableText('\t','\n')

wikitables = WikiTables(wtp)
tables = wikitables.generate(title, call)

for line in formatting.format(ops.bunch(Uniform([lemma]), ops.stack(*tables))):
	print(line)
