import zipfile
import xml.etree.ElementTree as ET

with zipfile.ZipFile('SproutQ_IEEE_Research_Paper.docx') as z:
    xml_content = z.read('word/document.xml')
    tree = ET.fromstring(xml_content)
    text = ''.join(tree.itertext())
    print('Total length:', len(text))
    for phrase in ['89.30', '89.3', '0.18', '100.67', 'two runs', 'previous run', '85.12']:
        if phrase in text:
            print(f'Found: "{phrase}"')
            # find surrounding text
            idx = 0
            while True:
                idx = text.find(phrase, idx)
                if idx == -1:
                    break
                snippet = text[max(0, idx - 100):min(len(text), idx + 100)]
                print(f'   Snippet: ...{snippet}...\n')
                idx += len(phrase)
