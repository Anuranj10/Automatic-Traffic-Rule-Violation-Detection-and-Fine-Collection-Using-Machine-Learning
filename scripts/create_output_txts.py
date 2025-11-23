from pathlib import Path
import os

def main():
    p = Path(__file__).resolve().parents[1] / 'output'
    if not p.exists():
        print('output folder not found:', p)
        return
    exts = ['.png', '.jpg', '.jpeg', '.bmp']
    created = 0
    for f in sorted(p.iterdir()):
        if f.suffix.lower() in exts:
            txt = f.with_suffix('.txt')
            if not txt.exists():
                content = os.path.join('output', f.name) + '\n' + 'False\nFalse\nNone\n0\nNot\n'
                txt.write_text(content)
                created += 1
    print(f'Created {created} .txt files in', p)

if __name__ == '__main__':
    main()
