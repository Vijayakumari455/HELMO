import os
from pathlib import Path

root = Path(__file__).resolve().parents[2]
data_dir = root / 'data'
train_labels = data_dir / 'train' / 'labels'
val_labels = data_dir / 'val' / 'labels'
train_images = data_dir / 'train' / 'images'
val_images = data_dir / 'val' / 'images'

out_all = data_dir / 'all_labels.txt'
out_train = data_dir / 'train.txt'
out_val = data_dir / 'val.txt'
out_yaml = data_dir / 'helmet_data.yaml'
classes_file = data_dir / 'classes.txt'

def concat_labels():
    with out_all.open('w', encoding='utf-8') as f:
        if classes_file.exists():
            f.write('# classes.txt\n')
            f.write(classes_file.read_text(encoding='utf-8').strip() + "\n\n")
        for d in (train_labels, val_labels):
            if not d.exists():
                continue
            for p in sorted(d.iterdir()):
                if p.suffix.lower() != '.txt':
                    continue
                f.write('### ' + str(p.relative_to(data_dir)) + '\n')
                txt = p.read_text(encoding='utf-8').strip()
                if txt:
                    f.write(txt + '\n')
                else:
                    f.write('\n')
        print('Wrote', out_all)


def find_image_for_label(label_path):
    name = label_path.stem
    for ext in ('.jpg', '.jpeg', '.png', '.bmp'):
        cand = label_path.parent.parent / 'images' / (name + ext)
        if cand.exists():
            return cand
    return None


def generate_lists():
    def gather(label_dir, img_dir, out_file):
        paths = []
        if not label_dir.exists():
            return
        for p in sorted(label_dir.iterdir()):
            if p.suffix.lower() != '.txt':
                continue
            img = find_image_for_label(p)
            if img:
                paths.append(str(img.resolve()))
        out_file.write_text('\n'.join(paths), encoding='utf-8')
        print('Wrote', out_file, 'with', len(paths), 'entries')

    gather(train_labels, train_images, out_train)
    gather(val_labels, val_images, out_val)


def write_yaml():
    names = []
    if classes_file.exists():
        names = [line.strip() for line in classes_file.read_text(encoding='utf-8').splitlines() if line.strip()]
    nc = len(names)
    content = f"train: {out_train}\nval: {out_val}\nnc: {nc}\nnames: {names}\n"
    out_yaml.write_text(content, encoding='utf-8')
    print('Wrote', out_yaml)

if __name__ == '__main__':
    concat_labels()
    generate_lists()
    write_yaml()
