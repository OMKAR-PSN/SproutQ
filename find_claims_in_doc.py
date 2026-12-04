import docx

doc = docx.Document('SproutQ_IEEE_Research_Paper.docx')
print('Paragraphs:', len(doc.paragraphs))
print('Tables:', len(doc.tables))

for i, p in enumerate(doc.paragraphs):
    text = p.text
    for term in ['89.30', '89.3', '0.18', '100.67', 'two runs', 'previous run', 'Reported runs']:
        if term.lower() in text.lower():
            print(f'P{i+1}: {text}\n')

for t_idx, table in enumerate(doc.tables):
    for r_idx, row in enumerate(table.rows):
        row_text = [cell.text.strip() for cell in row.cells]
        for term in ['89.30', '89.3', '0.18', '100.67', 'two runs', 'previous run', 'Reported runs']:
            if any(term.lower() in cell.lower() for cell in row_text):
                print(f'Table {t_idx+1}, Row {r_idx+1}: {row_text}')
