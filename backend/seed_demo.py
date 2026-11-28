"""Explicit opt-in seed for local demo only. Never run on production data."""
import os
from .db import open_db

DEMOS = [
    ('Traditional Anatolian Kilim', 1, 'Anatolia, Türkiye',
     'A woven textile example used to demonstrate structured craft descriptions.',
     '/crafts/kilim.jpg'),
    ('Traditional Ceramic Bowl', 2, 'Iznik, Türkiye',
     'A ceramic bowl example used to illustrate techniques and production processes.',
     '/crafts/bowl.jpg'),
    ('Traditional Woven Bag', 3, 'Türkiye',
     'A woven bag example used to illustrate the connection between form and materials.',
     '/crafts/bag.webp'),
    ('Traditional Beaded Necklace', 4, 'Türkiye',
     'A beaded necklace example used to demonstrate craft classification.',
     '/crafts/necklace.jpg'),
]

def seed():
    if os.environ.get('INDIGENOUSCRAFT_ALLOW_DEMO_SEED') != '1':
        raise SystemExit('Set INDIGENOUSCRAFT_ALLOW_DEMO_SEED=1 to seed local demonstration records')
    db = open_db()
    inserted = 0
    try:
        for name, type_id, origin, story, image in DEMOS:
            if db.execute('SELECT 1 FROM products WHERE name=? AND owner_id IS NULL', (name,)).fetchone():
                continue
            row = db.execute('''INSERT INTO products(name,product_type_id,cultural_story,origin_name,status)
                                VALUES(?,?,?,?,'published') RETURNING id''',(name,type_id,story,origin))
            pid = row.fetchone()['id']
            db.execute('INSERT INTO product_images(product_id,image_url,is_cover) VALUES(?,?,1)',(pid,image))
            choices = db.execute('''SELECT id,kind FROM choice_options WHERE product_type_id=?
                                     OR product_type_id IS NULL AND kind='process' ORDER BY id''',(type_id,))
            chosen={}
            for option in choices:
                chosen.setdefault(option['kind'],option['id'])
            for option_id in chosen.values():
                db.execute('INSERT INTO product_choices(product_id,option_id) VALUES(?,?)',(pid,option_id))
            inserted += 1
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    print(f'Added {inserted} local demo crafts; no accounts or credentials created')

if __name__=='__main__':
    seed()
