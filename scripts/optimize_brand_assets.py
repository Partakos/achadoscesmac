from pathlib import Path
from PIL import Image

project = Path('/home/ubuntu/campus-achados')
source = Path('/home/ubuntu/webdev-static-assets/campus-achados-icon.png')

sizes = {
    'assets/images/icon.png': (768, 768),
    'assets/images/splash-icon.png': (768, 768),
    'assets/images/favicon.png': (256, 256),
    'assets/images/android-icon-foreground.png': (768, 768),
}

image = Image.open(source).convert('RGBA')

for relative_path, size in sizes.items():
    destination = project / relative_path
    resized = image.resize(size, Image.LANCZOS)
    destination.parent.mkdir(parents=True, exist_ok=True)
    resized.save(destination, format='PNG', optimize=True)
    print(f'{relative_path}: {destination.stat().st_size / 1024:.1f}KB')
