import os
import glob
from PIL import Image, ImageDraw, ImageFont
ART_DIR = os.path.expanduser(os.environ.get('FRAME_ART_DIR', '~/Pictures/frame-art'))

FONT_TITLE_PATH = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
FONT_SUB_PATH = '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'

title_font = ImageFont.truetype(FONT_TITLE_PATH, 34)
sub_font = ImageFont.truetype(FONT_SUB_PATH, 24)

# Mapping of file basenames (without ext) to (Title, Artist & Date)
METADATA = {
    # Masters
    'bruegel-hunters-in-snow-4k': ('Hunters in the Snow', 'Pieter Bruegel the Elder, 1565'),
    'canaletto-venice-4k': ('The Grand Canal from the Campo San Vio', 'Canaletto, c. 1723'),
    'caravaggio-calling-matthew-4k': ('The Calling of Saint Matthew', 'Caravaggio, 1600'),
    'constable-hay-wain-4k': ('The Hay Wain', 'John Constable, 1821'),
    'davinci-mona-lisa-4k': ('Mona Lisa', 'Leonardo da Vinci, c. 1503–1519'),
    'friedrich-wanderer-4k': ('Wanderer above the Sea of Fog', 'Caspar David Friedrich, 1818'),
    'hiroshige-sudden-shower-4k': ('Sudden Shower over Shin-Ōhashi bridge', 'Utagawa Hiroshige, 1857'),
    'hokusai-great-wave-4k': ('The Great Wave off Kanagawa', 'Katsushika Hokusai, c. 1831'),
    'hokusai-red-fuji-4k': ('Fine Wind, Clear Morning (Red Fuji)', 'Katsushika Hokusai, c. 1831'),
    'hopper-nighthawks-4k': ('Nighthawks', 'Edward Hopper, 1942'),
    'klimt-the-kiss-4k': ('The Kiss', 'Gustav Klimt, 1908'),
    'monet-water-lilies-4k': ('Water Lilies', 'Claude Monet, 1919'),
    'munch-the-scream-4k': ('The Scream', 'Edvard Munch, 1893'),
    'rembrandt-night-watch-4k': ('The Night Watch', 'Rembrandt van Rijn, 1642'),
    'sargent-carnation-lily-4k': ('Carnation, Lily, Lily, Rose', 'John Singer Sargent, 1886'),
    'seurat-grande-jatte-4k': ('A Sunday on La Grande Jatte', 'Georges Seurat, 1884–1886'),
    'turner-fighting-temeraire-4k': ('The Fighting Temeraire', 'J. M. W. Turner, 1839'),
    'vermeer-view-of-delft-4k': ('View of Delft', 'Johannes Vermeer, c. 1660'),
    
    # Renaissance
    'botticelli-birth-of-venus-4k': ('The Birth of Venus', 'Sandro Botticelli, c. 1485'),
    'creation-adam-4k': ('The Creation of Adam', 'Michelangelo, c. 1512'),
    'primavera-4k': ('Primavera', 'Sandro Botticelli, c. 1482'),
    'vermeer-pearl-4k': ('Girl with a Pearl Earring', 'Johannes Vermeer, c. 1665'),
    
    # Van Gogh Finals
    '01-wheat-field-with-cypresses': ('Wheat Field with Cypresses', 'Vincent van Gogh, 1889'),
    '02-irises': ('Irises', 'Vincent van Gogh, 1889'),
    '03-sunflowers': ('Sunflowers', 'Vincent van Gogh, 1888'),
    '04-the-flowering-orchard': ('The Flowering Orchard', 'Vincent van Gogh, 1888'),
    '05-oleanders': ('Oleanders', 'Vincent van Gogh, 1888'),
    '06-roses': ('Roses', 'Vincent van Gogh, 1890'),
    '07-cypresses': ('Cypresses', 'Vincent van Gogh, 1889'),
    '08-olive-trees': ('Olive Trees', 'Vincent van Gogh, 1889'),
    '09-women-picking-olives': ('Women Picking Olives', 'Vincent van Gogh, 1889'),
    '10-self-portrait-with-a-straw-hat': ('Self-Portrait with a Straw Hat', 'Vincent van Gogh, 1887'),
    '11-l-arl-sienne': ("L'Arlésienne (Madame Ginoux)", 'Vincent van Gogh, 1890'),
    '12-la-berceuse': ('La Berceuse (Augustine Roulin)', 'Vincent van Gogh, 1889'),
    '13-bouquet-of-flowers-in-a-vase': ('Bouquet of Flowers in a Vase', 'Vincent van Gogh, 1890'),
    '14-first-steps-after-millet': ('First Steps, after Millet', 'Vincent van Gogh, 1890'),
    '15-the-bedroom': ('The Bedroom', 'Vincent van Gogh, 1889'),
    '16-self-portrait': ('Self-Portrait', 'Vincent van Gogh, 1889'),
    '17-the-poet-s-garden': ("The Poet's Garden", 'Vincent van Gogh, 1888'),
    '18-terrace-and-observation-deck-at-the-moul': ('Terrace at the Moulin de la Galette', 'Vincent van Gogh, 1887'),
    '19-fishing-in-spring-the-pont-de-clichy': ('Fishing in Spring, the Pont de Clichy', 'Vincent van Gogh, 1887'),
    '20-the-drinkers': ('The Drinkers, after Daumier', 'Vincent van Gogh, 1890'),
    '21-the-starry-night': ('The Starry Night', 'Vincent van Gogh, 1889'),
    '22-caf-terrace-at-night': ('Café Terrace at Night', 'Vincent van Gogh, 1888'),
    '23-sunflowers': ('Sunflowers (Repetition)', 'Vincent van Gogh, 1889'),
    '24-almond-blossom': ('Almond Blossom', 'Vincent van Gogh, 1890'),
    '25-starry-night-over-the-rh-ne': ('Starry Night Over the Rhône', 'Vincent van Gogh, 1888'),
    '26-the-bedroom': ('The Bedroom (Variant)', 'Vincent van Gogh, 1889'),
    
    # Otherworldly Custom Venice scenes
    '01-bioluminescent-canyon': ('Bioluminescent Canyon', 'Venice Seedream v5 Pro, 2026'),
    '02-floating-citadel': ('Floating Monolithic Citadel', 'Venice Seedream v5 Pro, 2026'),
    '03-solarium-desert': ('Solarium Desert Monoliths', 'Venice Seedream v5 Pro, 2026'),
    '04-subterranean-temple': ('Subterranean Crystal Temple', 'Venice Seedream v5 Pro, 2026'),
    '05-nebula-peaks': ('Nebula Over Crystalline Peaks', 'Venice Seedream v5 Pro, 2026'),
}

def add_placard(img_path, out_path, title, subtitle):
    base = Image.open(img_path).convert('RGBA')
    dummy_draw = ImageDraw.Draw(base)
    t_bbox = dummy_draw.textbbox((0, 0), title, font=title_font)
    s_bbox = dummy_draw.textbbox((0, 0), subtitle, font=sub_font)
    
    t_w = t_bbox[2] - t_bbox[0]
    t_h = t_bbox[3] - t_bbox[1]
    s_w = s_bbox[2] - s_bbox[0]
    s_h = s_bbox[3] - s_bbox[1]
    
    box_w = max(t_w, s_w) + 60
    box_h = t_h + s_h + 50
    
    # Bottom right margin 80px
    x2 = 3840 - 80
    y2 = 2160 - 80
    x1 = x2 - box_w
    y1 = y2 - box_h
    
    overlay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Translucent soft placard
    draw.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=(15, 15, 15, 140), outline=(255, 255, 255, 30), width=1)
    
    t_x = x1 + (box_w - t_w) // 2
    t_y = y1 + 18
    s_x = x1 + (box_w - s_w) // 2
    s_y = t_y + t_h + 10
    
    draw.text((t_x, t_y), title, font=title_font, fill=(240, 238, 230, 220))
    draw.text((s_x, s_y), subtitle, font=sub_font, fill=(200, 198, 190, 180))
    
    comp = Image.alpha_composite(base, overlay).convert('RGB')
    comp.save(out_path, quality=95)

out_dir = os.path.join(ART_DIR, 'captioned')
os.makedirs(out_dir, exist_ok=True)

search_dirs = [
    os.path.join(ART_DIR, 'masters'),
    os.path.join(ART_DIR, 'renaissance'),
    os.path.join(ART_DIR, 'vangogh/finals'),
    os.path.join(ART_DIR, 'otherworldly')
]

count = 0
for d in search_dirs:
    for f in sorted(glob.glob(os.path.join(d, '*.jpg'))):
        base_name = os.path.splitext(os.path.basename(f))[0]
        if base_name in METADATA:
            title, subtitle = METADATA[base_name]
            out_f = os.path.join(out_dir, f'{base_name}.jpg')
            add_placard(f, out_f, title, subtitle)
            count += 1
            print(f'Processed [{count}]: {title} - {subtitle}')
        else:
            print(f'Skipped (no meta): {base_name}')

print(f'Finished generating {count} captioned artworks.')
