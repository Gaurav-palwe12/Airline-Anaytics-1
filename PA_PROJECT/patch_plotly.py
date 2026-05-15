import re, os

files = [
    r'd:\PA_PROJECT\pages_modules\association_rules.py',
    r'd:\PA_PROJECT\pages_modules\clustering.py',
    r'd:\PA_PROJECT\pages_modules\ann.py',
    r'd:\PA_PROJECT\pages_modules\business_analytics.py',
    r'd:\PA_PROJECT\pages_modules\viz_hub.py',
    r'd:\PA_PROJECT\pages_modules\data_analytics.py',
]

def hex8_to_rgba(m):
    h = m.group(1)
    r, g, b, a = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16)
    return 'fillcolor="rgba({},{},{},{:.2f})"'.format(r, g, b, a / 255)

for fpath in files:
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()
    original = content

    # Fix titlefont= inside colorbar/coloraxis
    content = re.sub(r'titlefont=dict\(color=([^)]+)\)',
                     r'title=dict(font=dict(color=\1))', content)

    # Fix colorbar title="string" (bare string, not dict) -> title=dict(text="string")
    # Pattern: colorbar=dict( ... title="Foo" ... )
    def fix_colorbar_title(m):
        cb = m.group(0)
        cb = re.sub(r'title="([^"]+)"', r'title=dict(text="\1")', cb)
        cb = re.sub(r"title='([^']+)'", r"title=dict(text='\1')", cb)
        return cb

    content = re.sub(r'colorbar=dict\([^)]+\)', fix_colorbar_title, content)

    # Fix hex+alpha fillcolors like "#RRGGBBAA"
    content = re.sub(r'fillcolor="#([0-9A-Fa-f]{8})"', hex8_to_rgba, content)

    if content != original:
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(content)
        print("Patched:", os.path.basename(fpath))
    else:
        print("No change:", os.path.basename(fpath))

print("All done.")
