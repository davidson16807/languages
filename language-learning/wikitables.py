from wikitextprocessor import NodeKind, WikiNode

def nodes_satisfying(node, predicate):
    '''the outermost descendants of `node` that satisfy `predicate`'''
    if isinstance(node, WikiNode) and predicate(node):
        return [node]
    children = node.children if isinstance(node, WikiNode) else []
    return [found for child in children for found in nodes_satisfying(child, predicate)]

def nodes_from_node(node, kinds):
    '''the outermost descendants of `node` whose kind is in `kinds`'''
    return nodes_satisfying(node, lambda descendant: descendant.kind in kinds)

def is_transliteration(node):
    return (isinstance(node, WikiNode) and node.kind == NodeKind.HTML
        and node.sarg == 'span' and 'tr' in node.attrs.get('class', '').split())

def text_from_node(node, skip):
    '''the displayed text of `node`, omitting any descendant for which `skip` is true'''
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return ''.join(text_from_node(child, skip) for child in node)
    if skip(node):
        return ''
    if node.kind == NodeKind.LINK:
        return text_from_node(node.largs[-1], skip) if node.largs else ''
    if node.kind == NodeKind.HTML and node.sarg == 'br':
        return ' '
    return text_from_node(node.children, skip)

def lines_from_cell(cell):
    '''[native text, *transliterations] for data cells, [lowercased text] for header cells,
    mirroring RowMajorWikiTableHtml.body() in scrape_inflections.py'''
    never = lambda node: False
    if cell.kind == NodeKind.TABLE_HEADER_CELL:
        return [text_from_node(cell, never).strip().lower()]
    transliterations = nodes_satisfying(cell, is_transliteration)
    return [text_from_node(cell, is_transliteration).strip(),
            *[text_from_node(node, never).strip() for node in transliterations]]

def rows_from_table(table):
    '''a list of lists of cell text for a TABLE node, with rowspan and colspan expanded'''
    span = lambda cell, name: int(cell.attrs.get(name, '1')) if str(cell.attrs.get(name, '1')).isdigit() else 1
    cells = {}
    for y, row in enumerate(nodes_from_node(table, {NodeKind.TABLE_ROW})):
        x = 0
        for cell in nodes_from_node(row, {NodeKind.TABLE_CELL, NodeKind.TABLE_HEADER_CELL}):
            while (x, y, 0) in cells:
                x += 1
            for dx in range(span(cell, 'colspan')):
                for dy in range(span(cell, 'rowspan')):
                    for z, line in enumerate(lines_from_cell(cell)):
                        cells[(x+dx, y+dy, z)] = line
    extent = lambda i: max([0, *[key[i]+1 for key in cells]])
    return [[cells.get((x, y, z), '') for x in range(extent(0)) for z in range(extent(2))]
        for y in range(len(nodes_from_node(table, {NodeKind.TABLE_ROW})))]

class WikiTables:
    def __init__(self, wtp):
        self.wtp = wtp
    def generate(self, title, call):
        '''every table on the page `title`, as a list of lists'''
        page = self.wtp.get_page(title)
        '''every table in `wikitext` as a list of lists, after expanding its templates as if on page `title`'''
        self.wtp.start_page(title)
        tree = self.wtp.parse(self.wtp.expand(call))
        return [rows_from_table(table) for table in nodes_from_node(tree, {NodeKind.TABLE})]
