import zipfile
import xml.etree.ElementTree as ET

with zipfile.ZipFile('SproutQ_IEEE_Research_Paper.docx') as z:
    xml_content = z.read('word/document.xml')
    tree = ET.fromstring(xml_content)
    text = ''.join(tree.itertext())
    
    for word in ['100.67', '100.97', 'two', 'runs', 'previous', 'preliminary', 'gap']:
        count = text.lower().count(word)
        print(f'{word}: {count} occurrences')
        if count > 0 and count < 10:
            idx = 0
            while True:
                idx = text.lower().find(word, idx)
                if idx == -1:
                    break
                snippet = text[max(0, idx - 80):min(len(text), idx + 80)]
                print(f'   [{word}]: ...{snippet}...\n')
                idx += len(word)
