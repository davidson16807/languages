from tools.indexing import DictKeyIndexing, DictTupleIndexing
from tools.dictstores import DictSpace, DictList, DictSet, DictLookup

class TermLabelEditing:
    '''
    Edits labels that are appended to the keys and values of `dictstores`.
    '''
    def __init__(self):
        pass
    def term(self, term, append='', strip=''):
        dashstrip = f'-{strip}' if strip else ''
        dashappend = f'-{append}' if append else ''
        return term.removesuffix(dashstrip) + dashappend
    def termaxis(self, termaxis, append='', strip=''):
        stripdash = f'{strip}-' if strip else ''
        appenddash = f'{append}-' if append else ''
        return appenddash+termaxis.removeprefix(stripdash)
    def terms(self, terms, append='', strip=''):
        return [self.term(term, append, strip) for term in terms]
    def termaxes(self, termaxes, append='', strip=''):
        return [self.termaxis(termaxis, append, strip) for termaxis in termaxes]
    def term_from_termaxis(self, term_from_termaxis, append='', strip=''):
        return {self.termaxis(termaxis,append,strip):self.term(term,append,strip) 
                for termaxis,term in term_from_termaxis.items()}
    def terms_from_termaxis(self, terms_from_termaxis, append='', strip=''):
        return {self.termaxis(termaxis,append,strip):self.terms(terms,append,strip) 
                for termaxis,terms in terms_from_termaxis.items()}
    def termpoint(self, termpoint, append='', strip=''):
        return tuple([self.term(term, append, strip) for term in termpoint])
    def termpoints(self, termpoints, append='', strip=''):
        return [self.termpoint(termpoint, append, strip) for termpoint in termpoints]
    def token_from_terms(self, token_from_terms, append='', strip=''):
        return {self.termpoint(termpoint, append, strip):token for termpoint,token in token_from_terms.items()}
    def termindexing(self, indexing, append='', strip=''):
        '''NOTE: fuck polymorphism, I don't want to pollute *Indexing classes
        with design decisions that regard how *Labeling represents labels in strings'''
        return {
            DictKeyIndexing:   lambda: DictKeyIndexing(self.termaxis(indexing.key, append, strip)),
            DictTupleIndexing: lambda: DictTupleIndexing(
                self.termaxes(indexing.keys, append, strip),
                self.terms_from_termaxis(indexing.defaults, append, strip)
            )
        }[type(indexing)]()
    def termspace(self, termspace, append='', strip=''):
        return DictSpace(termspace.name, 
            self.termindexing(termspace.indexing, append, strip),
            self.terms_from_termaxis(termspace.values_from_key, append, strip)
        )
    def termmask(self, termmask, append='', strip=''):
        return DictSet(termmask.name, 
            self.termindexing(termmask.indexing, append, strip),
            set(self.termpoints(termmask.content, append, strip))
        )
    def termpath(self, termpath, append='', strip=''):
        return DictList(termpath.name, 
            self.termindexing(termpath.indexing, append, strip),
            self.termpoints(termpath.sequence, append, strip)
        )
    def token_from_termpoint(self, token_from_termpoint, append='', strip=''):
        return DictLookup(token_from_termpoint.name, 
            self.termindexing(token_from_termpoint.indexing, append, strip),
            self.token_from_terms(token_from_termpoint.content, append, strip)
        )
    def termpoint_from_termpoint(self, termpoint_from_termpoint, append='', strip=''):
        return DictLookup(termpoint_from_termpoint.name, 
            self.termindexing(termpoint_from_termpoint.indexing, append, strip),
            {self.termpoint(termpoint, append, strip):self.term_from_termaxis(term_from_termaxis, append, strip)
             for termpoint,term_from_termaxis in termpoint_from_termpoint.content.items()}
        )

class TermLabelFiltering:
    '''
    Edits labels that are appended to the keys and values of `dictstores`.
    '''
    def __init__(self):
        pass
    def term(self, term, label):
        return term.endswith(f'-{label}')
    def termaxis(self, termaxis, label):
        return termaxis.startswith(f'{label}-')
    def terms(self, terms, label):
        return [term for term in terms if self.term(term, label)]
    def termaxes(self, termaxes, label):
        return [termaxis for termaxis in termaxes if self.termaxis(termaxis, label)]
    def term_from_termaxis(self, term_from_termaxis, label):
        return {termaxis:term for termaxis,term in term_from_termaxis.items() if self.termaxis(termaxis, label)}
    def terms_from_termaxis(self, term_from_termaxis, label):
        return {termaxis:terms for termaxis,terms in term_from_termaxis.items() if self.termaxis(termaxis, label)}
    def termpoint(self, terms, label):
        return tuple([term for term in terms if self.term(term, label)])
    def termpoints(self, termpoints, label):
        return [termpoint for termpoint in termpoints if self.termpoint(termpoint, label)]
    def token_from_terms(self, token_from_terms, label):
        return {self.termpoint(termpoint, label):value for termpoint,value in token_from_terms.items()}
    def termindexing(self, indexing, label):
        #NOTE: this function only makes sense if indexing is an instance of DictTupleIndexing
        return DictTupleIndexing(
            self.termaxes(indexing.keys, label),
            self.terms_from_termaxis(indexing.defaults, label)
        )
    def termspace(self, termspace, label):
        return DictSpace(termspace.name, 
            self.termindexing(termspace.indexing, label),
            self.terms_from_termaxis(termspace.values_from_key, label)
        )
    def termmask(self, termmask, label):
        return DictSet(termmask.name, 
            self.termindexing(termmask.indexing, label),
            set(self.termpoints(termmask.content, label))
        )
    def termpath(self, termpath, label):
        return DictList(termpath.name, 
            self.termindexing(termpath.indexing, label),
            self.termpoints(termpath.sequence, label)
        )
    def token_from_termpoint(self, token_from_termpoint, label):
        return DictLookup(token_from_termpoint.name, 
            self.termindexing(token_from_termpoint.indexing, label),
            self.token_from_terms(token_from_termpoint.content, label)
        )
