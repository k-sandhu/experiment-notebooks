"""Check the notebook package without network access."""
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
README = ROOT / 'README.md'
NOTEBOOK = ROOT / '55_complex_excel_harness.ipynb'


def main():
    text = README.read_text(encoding='utf-8')
    notebook = json.loads(NOTEBOOK.read_text(encoding='utf-8'))
    raw_notebook = NOTEBOOK.read_text(encoding='utf-8')
    prose = '\n'.join(''.join(cell['source']) for cell in notebook['cells'] if cell['cell_type'] == 'markdown')
    problems = []
    if not 25000 <= README.stat().st_size <= 50000:
        problems.append('README size is outside 25,000 to 50,000 bytes')
    banned = re.compile(r"\b(delv(e|es|ed|ing)|tapestry|testament|intricate|meticulous(ly)?|pivotal|crucial|robust|seamless(ly)?|leverag(e|es|ed|ing)|unlock(s|ed|ing)?|underscor(e|es|ed|ing)|showcas(e|es|ed|ing)|realm|landscape|game-changer|cutting-edge|groundbreaking|transformative|holistic|multifaceted|comprehensive|furthermore|moreover|additionally|notably|it's worth noting)\b|—", re.I)
    for name, content in [('README', text), ('notebook markdown', prose)]:
        if banned.search(content):
            problems.append(f'{name}: banned prose or em dash: {banned.search(content).group()}')
        if any(s in content for s in ('Â', 'Ã', 'â€', '\ufffd')):
            problems.append(f'{name}: possible mojibake')
        if re.search(r'^\s*[-*] \*\*[^\n*]+:\*\*', content, re.M):
            problems.append(f'{name}: bold lead-in bullet')
        if re.search(r'C:[/\\]Users[/\\]sandh', content, re.I):
            problems.append(f'{name}: hardcoded user path')
        for figure in re.findall(r'!\[[^]]*\]\((figures/[^)]+)\)', content):
            path = ROOT / figure
            if not path.is_file() or not path.stat().st_size:
                problems.append(f'{name}: missing or empty {figure}')
    errors = [(index, output.get('ename')) for index, cell in enumerate(notebook['cells'])
              for output in cell.get('outputs', []) if output.get('output_type') == 'error']
    if errors:
        problems.append(f'Notebook error outputs: {errors}')
    if any(s in raw_notebook for s in ('Â', 'Ã', 'â€', '\ufffd', '—')):
        problems.append('Notebook contains mojibake or an em dash')
    if re.search(r'C:[/\\]{1,2}Users[/\\]{1,2}sandh', raw_notebook, re.I):
        problems.append('Notebook contains a hardcoded user path')
    root_diff = subprocess.run(['git', 'diff', 'main', '--', 'README.md'], cwd=ROOT.parents[1], capture_output=True, text=True, check=True)
    if root_diff.stdout:
        problems.append('Root README differs from main')
    status = subprocess.run(['git', 'status', '--short', '--untracked-files=all'], cwd=ROOT.parents[1], capture_output=True, text=True, check=True).stdout
    for line in status.splitlines():
        name = line[3:].replace('\\', '/')
        if not name.startswith('notebooks/55-complex-excel-harness/'):
            problems.append(f'Unexpected changed path: {name}')
        if any(f'/{part}/' in '/' + name for part in ('node_modules', 'outputs', '__pycache__')):
            problems.append(f'Forbidden changed path: {name}')
    print(f'Changed paths checked: {len(status.splitlines())}')
    print(f'README bytes: {README.stat().st_size}; notebook cell errors: {len(errors)}')
    if problems:
        raise SystemExit('\n'.join(problems))
    print('Audit passed')


if __name__ == '__main__':
    main()
