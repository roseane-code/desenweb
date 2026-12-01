import os

templates_dir = r'C:\Users\USUARIO\Downloads\desenweb-main\kit_pokemon\templates'
for f in os.listdir(templates_dir):
    if f.endswith('.html'):
        path = os.path.join(templates_dir, f)
        with open(path, 'r', encoding='utf-8') as fh:
            content = fh.read()
        # Fix double equals that was accidentally created
        content = content.replace('= = \"', '= "')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(content)
        print(f'Fixed {f}')