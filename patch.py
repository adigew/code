import sys

def patch(file):
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Fix the double braces used to escape % formatting (since % formatting doesn't need escaping)
    content = content.replace('{{', '{').replace('}}', '}')
    
    # Inject SSL Disable into the generated scripts
    # The templates start with """import os\n
    content = content.replace('import os\nimport time', 'import os\nos.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"\nimport time')
    content = content.replace('import os\nimport torch', 'import os\nos.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"\nimport torch')
    
    with open(file, 'w', encoding='utf-8') as f:
         f.write(content)

patch('scripts/generate_individual_scripts.py')
patch('scripts/generate_encoder_scripts.py')

print('Patch complete!')
