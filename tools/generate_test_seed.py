import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANARIES_PATH = os.path.join(HERE, 'canaries.json')
SEED_PATH = os.path.join(HERE, '..', 'app', 'src', 'main', 'assets', 'places_seed_geocoded.json')

def main(argv):
    seed_path = argv[1] if len(argv) > 1 else SEED_PATH
    os.makedirs(os.path.dirname(seed_path), exist_ok=True)
    canaries_doc = json.load(open(CANARIES_PATH, encoding='utf-8'))
    places = []

    for c in canaries_doc.get('canaries', []):
        lat = 33.345 if c['expected'] == 'pinned' else None
        lng = -86.612 if c['expected'] == 'pinned' else None
        addr = "16758 US-280" if c['id'] == 'adph_750e13236c' else "123 Main St"
        zipc = "35043" if c['id'] == 'adph_750e13236c' else "35209"
        p = {
            "id": c['id'],
            "n": c['name'],
            "a": addr,
            "c": c['city'],
            "z": zipc,
            "ct": c['county'],
            "s": 98 if c['id'] == 'adph_750e13236c' else 95,
            "d": "09/14/2026" if c['id'] == 'adph_750e13236c' else "09/14/2026",
            "src": "ADPH",
            "lat": lat,
            "lng": lng,
            "insp": [{"s": 98 if c['id'] == 'adph_750e13236c' else 95, "d": "09/14/2026", "t": "Routine", "v": []}]
        }
        places.append(p)

    json.dump(places, open(seed_path, 'w', encoding='utf-8'), separators=(',', ':'))
    print(f"Generated test seed with {len(places)} places at {seed_path}")

if __name__ == '__main__':
    main(sys.argv)
