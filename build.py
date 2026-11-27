"""Rebuild portrait data and the optional standalone HTML using Python 3."""
import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parent
metadata = json.loads((root / 'assets/portrait-sources.json').read_text(encoding='utf-8'))
portraits = {}
for item in metadata['portraits']:
    image_path = root / 'assets' / item['file']
    portraits[item['id']] = {
        'src': 'data:image/jpeg;base64,' + base64.b64encode(image_path.read_bytes()).decode('ascii'),
        'source': item['source_page_url']
    }
portrait_script = '// Generated from assets/images and assets/portrait-sources.json.\n'
portrait_script += 'const PORTRAITS = ' + json.dumps(portraits, ensure_ascii=False, separators=(',', ':')) + ';\n'
(root / 'assets/js/portraits.js').write_text(portrait_script, encoding='utf-8')

html = (root / 'index.html').read_text(encoding='utf-8')
css_tag = '<link rel="stylesheet" href="assets/css/style.css">'
assert css_tag in html, 'Stylesheet reference is missing'
css = (root / 'assets/css/style.css').read_text(encoding='utf-8')
html = html.replace(css_tag, '<style>\n' + css + '</style>', 1)
for filename in ('portraits.js', 'data.js', 'app.js'):
    tag = '<script src="assets/js/' + filename + '"></script>'
    assert tag in html, 'Script reference is missing: ' + filename
    script = (root / 'assets/js' / filename).read_text(encoding='utf-8')
    # Keep inline JS safe if future text includes an HTML closing-script tag.
    script = script.replace('</script', '<\\/script')
    html = html.replace(tag, '<script>\n' + script + '</script>', 1)
(root / 'standalone.html').write_text(html, encoding='utf-8')
print('Built assets/js/portraits.js and standalone.html (' + str(len(portraits)) + ' portraits).')
