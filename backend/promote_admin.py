"""Local-only, explicit promotion of an existing account to site administrator.

Run from repository root after registering the account:
    INDIGENOUSCRAFT_ALLOW_ADMIN_PROMOTION=1 python -m backend.promote_admin username --confirm

Never offer admin promotion as a public API endpoint.
"""
import argparse
import os
from .db import open_db

def main():
    parser=argparse.ArgumentParser(description="Explicitly promote an existing registered account")
    parser.add_argument('username')
    parser.add_argument('--confirm',action='store_true')
    args=parser.parse_args()
    if not args.confirm or os.environ.get('INDIGENOUSCRAFT_ALLOW_ADMIN_PROMOTION') != '1':
        parser.error('Explicit --confirm and INDIGENOUSCRAFT_ALLOW_ADMIN_PROMOTION=1 are required')
    db=open_db()
    try:
        row=db.execute('SELECT id,username FROM users WHERE username=? COLLATE NOCASE',(args.username,)).fetchone()
        if row is None:
            parser.error('User not found; register the account first')
        db.execute('UPDATE users SET is_admin=1 WHERE id=?',(row['id'],))
        db.commit()
        print('Promoted registered user:',row['username'])
    finally:
        db.close()

if __name__=='__main__':
    main()
