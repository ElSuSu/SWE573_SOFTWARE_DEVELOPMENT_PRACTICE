"""Real Chromium smoke test: two accounts, create draft, publish, search and save.

Run only after FastAPI and Vite development servers are started. External
geocoding is explicitly mocked to keep course CI reproducible.
"""
from io import BytesIO
import os
import re
from pathlib import Path
import sqlite3
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from PIL import Image
from playwright.sync_api import sync_playwright, expect


def capture_release_view(page, name):
    directory = os.environ.get("INDIGENOUSCRAFT_SCREENSHOTS")
    if directory:
        destination = Path(directory)
        destination.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=destination / f"{name}.png", full_page=True)


def test_customer_facing_craft_journey():
    suffix=uuid4().hex[:9]
    png=BytesIO()
    Image.new('RGB',(8,8),(56,145,89)).save(png,format='PNG')

    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page(viewport={'width':1280,'height':800})
        page.set_default_timeout(12000)

        def fake_geocoding(route):
            query = parse_qs(urlsplit(route.request.url).query)['q'][0]
            places = {
                'Istanbul': {'place_id': 123, 'display_name': 'Istanbul, Türkiye', 'lat': '41.01', 'lon': '28.98'},
                'Ankara': {'place_id': 456, 'display_name': 'Ankara, Türkiye', 'lat': '39.93', 'lon': '32.86'},
            }
            route.fulfill(status=200, json=[places[query]] if query in places else [])
        page.route('https://nominatim.openstreetmap.org/search?*',fake_geocoding)

        try:
            page.goto('http://127.0.0.1:5173/',wait_until='domcontentloaded')
            expect(page.get_by_role('heading',name='Discover Crafts Around the World')).to_be_visible()

            # Register first user, then create a structured Kilim.
            page.get_by_role('button',name='Log in',exact=True).click()
            page.get_by_role('button',name='New here? Create an account').click()
            page.get_by_label('Username').fill('alice'+suffix)
            page.get_by_label('Email').fill('alice'+suffix+'@example.com')
            page.get_by_label('Password').fill('test-password-123')
            page.get_by_role('button',name='Create account').click()
            expect(page.get_by_text('Hi, alice'+suffix)).to_be_visible()
            page.get_by_role('button',name='+ Add Craft').click()
            expect(page.get_by_role('heading',name='Add a New Craft')).to_be_visible()
            page.get_by_label('Product Name').fill('CI Diamond Kilim '+suffix)
            page.get_by_label('Upload craft photos').set_input_files([
                {'name':'broken.heic','mimeType':'image/heic','buffer':b'invalid image'},
                {'name':'kilim.png','mimeType':'application/octet-stream','buffer':png.getvalue()},
            ])
            expect(page.locator('.portal-photo')).to_have_count(1)
            expect(page.get_by_role('alert').filter(has_text='broken.heic')).to_be_visible()
            page.get_by_placeholder('Optional caption').fill('Kilim detail photo')
            page.get_by_placeholder('Optional photo source', exact=True).fill('Test archive')
            page.get_by_placeholder('Optional source URL (HTTPS)').fill('https://example.com/kilim-photo')
            expect(page.get_by_label('Product Name')).to_have_value('CI Diamond Kilim '+suffix)
            page.get_by_role('button',name='Enlarge photo 1').click()
            page.get_by_role('button',name='Zoom in').click()
            expect(page.get_by_text('150%',exact=True)).to_be_visible()
            assert page.locator('.craft-viewport').evaluate('(e) => e.scrollWidth > e.clientWidth && e.scrollHeight > e.clientHeight')
            page.get_by_role('button',name='Close',exact=True).click()
            identity = page.get_by_role('region',name='1. Identity and location')
            expect(identity.get_by_role('region',name='Photos *',exact=True).get_by_label('Upload craft photos')).to_be_visible()
            names = identity.get_by_role('region',name='Name and product type')
            expect(names.get_by_label('Product Name')).to_be_visible()
            names.get_by_label('Category',exact=True).select_option('Home and Living')
            names.get_by_label('Product group',exact=True).select_option('Home Textiles')
            expect(names.get_by_label('Product Type').locator('option', has_text='Curtain')).to_have_count(1)
            names.get_by_label('Category',exact=True).select_option('Textile Arts')
            names.get_by_label('Product Type').select_option(label='Kilim')
            expect(identity.get_by_role('region',name='Locations',exact=True).get_by_label('Photographed At')).to_be_visible()
            expect(page.get_by_role('region',name='2. Describe the craft')).to_be_visible()
            expect(page.get_by_label('Width',exact=True)).to_be_hidden()
            page.get_by_label('Describe by parts').check()
            expect(page.get_by_text('Appearance and measurements',exact=True)).to_have_count(0)
            page.get_by_label('Part to add').select_option('Border')
            page.get_by_role('button',name='Add Part',exact=True).click()
            expect(page.get_by_role('button',name='Remove Border')).to_be_visible()
            capture_release_view(page, "multipart-form")
            page.get_by_role('button',name='Remove Border').click()
            page.get_by_label('Describe as a whole').check()
            page.get_by_text('Appearance and measurements',exact=True).click()
            expect(page.get_by_role('group',name='Colors and measurements')).to_be_visible()
            page.get_by_label('Craft colors',exact=True).select_option('Blue')
            page.get_by_label('Craft colors',exact=True).select_option('White')
            page.get_by_label('Width',exact=True).fill('24')
            page.get_by_role('button',name='Save as Draft').click()
            page.get_by_role('button',name='Edit').click()
            expect(page.get_by_label('Product Name')).to_have_value('CI Diamond Kilim '+suffix)
            page.get_by_text('Appearance and measurements',exact=True).click()
            expect(page.get_by_role('button',name='Remove Blue',exact=True)).to_be_visible()
            expect(page.get_by_role('button',name='Remove White',exact=True)).to_be_visible()
            expect(page.locator('textarea')).to_have_count(1)
            expect(page.get_by_label('Width',exact=True)).to_have_value('24')
            expect(page.locator('.portal-photo')).to_have_count(1)
            page.get_by_text('Materials and making',exact=True).click()
            page.get_by_label('Tools',exact=True).select_option('Loom')
            page.get_by_label('Wool').check()
            page.get_by_label('Weaving').check()
            page.get_by_label('Preparing Materials').check()

            # Product Type -> Attribute Definition -> Option.
            page.get_by_role('button',name='+ Add New Attribute').click()
            page.get_by_placeholder('Attribute name, e.g. Pattern').fill('Motif '+suffix)
            page.get_by_placeholder('Attribute name, e.g. Pattern').locator('..').get_by_role('button',name='Add',exact=True).click()
            motif = page.get_by_role('group',name='Motif '+suffix,exact=True)
            motif.get_by_role('button',name='Other / Add New',exact=True).click()
            motif.get_by_placeholder('Other / Add New').fill('Diamond Motif')
            page.route('**/attributes/*/options', lambda route: route.fulfill(
                status=503, json={'detail': 'Temporary option service failure'}
            ), times=1)
            motif.get_by_role('button',name='Add',exact=True).click()
            expect(page.get_by_role('alert').filter(has_text='Temporary option service failure')).to_be_visible()
            expect(motif.get_by_placeholder('Other / Add New')).to_have_value('Diamond Motif')
            motif.get_by_role('button',name='Add',exact=True).click()
            expect(page.get_by_label('Diamond Motif')).to_be_checked()

            page.clock.install()
            page.get_by_placeholder('Search a town, region, or country').fill('Istanbul')
            page.get_by_role('button',name='Find location').click()
            page.get_by_role('button',name='Istanbul, Türkiye').click()
            page.clock.fast_forward(1300)
            page.get_by_label('Photographed At').fill('Ankara')
            page.get_by_role('button', name='Find photographed location on map').click()
            page.get_by_role('button', name='Ankara, Türkiye', exact=True).click()
            expect(page.get_by_text('Photographed location pinned')).to_be_visible()
            expect(page.get_by_text('Selected: Istanbul, Türkiye')).to_be_visible()

            page.get_by_label('Cultural Story').fill('A traditional Kilim recorded for our university demo.')
            page.get_by_text('Production steps', exact=True).click()
            page.get_by_role('button', name='Add step', exact=True).click()
            page.get_by_label('Step 1 title').fill('Prepare the wool')
            page.get_by_label('Step 1 explanation').fill('Sort the loose fibres.')
            page.get_by_role('button', name='Add step', exact=True).click()
            page.get_by_label('Step 2 title').fill('Weave the field')
            page.get_by_label('Step 2 explanation').fill('Pass the weft across the warp.')
            page.get_by_role('button', name='Move step 2 up').click()
            page.get_by_role('button',name='Save as Draft').click()
            expect(page.get_by_role('heading',name='My Products')).to_be_visible()
            page.get_by_role('button',name='Drafts').click()
            expect(page.get_by_text('CI Diamond Kilim '+suffix)).to_be_visible()

            # Publish an existing Draft using owner-only edit form.
            page.get_by_role('button',name='Edit').click()
            expect(page.get_by_role('heading',name='Edit Craft')).to_be_visible()
            page.get_by_text('Production steps (2)', exact=True).click()
            expect(page.get_by_label('Step 1 title')).to_have_value('Weave the field')
            expect(page.get_by_label('Step 2 explanation')).to_have_value('Sort the loose fibres.')
            page.get_by_role('button',name='Publish').click()
            page.get_by_role('button',name='Published').click()
            expect(page.get_by_text('CI Diamond Kilim '+suffix)).to_be_visible()

            # Save incomplete edits to a published craft as a separate private draft.
            page.get_by_role('button',name='Edit').click()
            page.get_by_label('Product Name').fill('Incomplete copy '+suffix)
            page.get_by_label('Describe by parts').check()
            expect(page.get_by_text('Parts (0)', exact=True)).to_be_visible()
            page.get_by_role('button',name='Save Draft Copy').click()
            expect(page.get_by_text('Incomplete copy '+suffix)).to_be_visible()
            page.get_by_role('button',name='Published').click()
            expect(page.get_by_text('CI Diamond Kilim '+suffix)).to_be_visible()
            expect(page.get_by_text('Incomplete copy '+suffix)).to_have_count(0)

            # Public search must find the selected dynamic attribute.
            page.get_by_role('button',name='Explore').click()
            page.get_by_placeholder('Search crafts, materials, locations...').fill('Diamond Motif')
            expect(page.get_by_text('CI Diamond Kilim '+suffix)).to_be_visible()
            capture_release_view(page, "explore")

            # The same public craft must satisfy all advanced filters.
            page.get_by_role('button', name='Advanced Search', exact=True).click()
            query = page.get_by_placeholder('Search crafts, materials, locations...')
            product_type = page.locator('.portal-catalog-type select')
            material = page.get_by_label('Material', exact=True)
            technique = page.get_by_label('Technique', exact=True)
            sort = page.locator('.advanced-panel label').filter(has_text='Sort By').locator('select')
            card = page.locator('.portal-card').filter(has_text='CI Diamond Kilim '+suffix)
            query.fill('CI Diamond Kilim '+suffix)
            product_type.select_option('Kilim')
            material.fill('Wool')
            technique.fill('nonexistent technique')
            expect(page.get_by_role('heading', name='No crafts match these filters')).to_be_visible()
            technique.fill('weaving')
            expect(card).to_be_visible()
            product_type.select_option('Bowl')
            expect(page.get_by_role('heading', name='No crafts match these filters')).to_be_visible()
            product_type.select_option('Kilim')
            expect(card).to_be_visible()
            with page.expect_response(lambda response: '/api/v1/products?' in response.url
                                      and 'sort=oldest' in response.url) as sorted_response:
                sort.select_option('oldest')
            assert sorted_response.value.ok
            page.get_by_role('button', name='Clear Filters', exact=True).click()
            expect(query).to_have_value('')
            expect(product_type).to_have_value('')
            expect(material).to_have_value('')
            expect(technique).to_have_value('')
            expect(sort).to_have_value('relevance')
            expect(card).to_be_visible()

            page.get_by_role('button',name='Log out').click()

            # Public sharing, profile and the guest bookmark prompt.
            guest = browser.new_page()
            guest.context.grant_permissions(['clipboard-read', 'clipboard-write'])
            guest.goto('http://127.0.0.1:5173/')
            guest.get_by_placeholder('Search crafts, materials, locations...').fill('CI Diamond Kilim '+suffix)
            guest.locator('.portal-card').filter(has_text='CI Diamond Kilim '+suffix).first.click()
            guest.get_by_role('button', name='Copy Link', exact=True).click()
            guest.wait_for_function("async () => (await navigator.clipboard.readText()).includes('/?product=')")
            shared_url = guest.evaluate('navigator.clipboard.readText()')
            assert shared_url.startswith('http://127.0.0.1:5173/?product=')
            craft_id = parse_qs(urlsplit(shared_url).query)['product'][0]
            response = guest.request.get(f'http://127.0.0.1:8000/api/v1/products/{craft_id}')
            assert response.ok
            published = response.json()
            assert published['location']['place_name'] == 'Istanbul, Türkiye'
            assert (published['location']['latitude'], published['location']['longitude']) == (41.01, 28.98)
            assert published['photographed_at'] == 'Ankara, Türkiye'
            assert (published['photo_latitude'], published['photo_longitude']) == (39.93, 32.86)
            guest.goto(shared_url)
            expect(guest.get_by_role('heading', name='CI Diamond Kilim '+suffix, exact=True)).to_be_visible()
            guest.get_by_role('button', name='♡ Save Craft', exact=True).click()
            expect(guest.get_by_role('dialog', name='Account access')).to_be_visible()
            guest.get_by_role('dialog', name='Account access').get_by_role('button', name='Close').click()
            guest.get_by_role('button', name='By @alice'+suffix+' · View profile').click()
            expect(guest.get_by_role('heading', name='@alice'+suffix, exact=True)).to_be_visible()
            expect(guest.get_by_role('heading', name='Published Crafts')).to_be_visible()
            expect(guest.locator('.portal-avatar-fallback')).to_have_text('A')
            expect(guest.get_by_text('Incomplete copy '+suffix)).to_have_count(0)
            expect(guest.get_by_role('button', name='Edit profile', exact=True)).to_have_count(0)
            page.get_by_role('button', name='Log in', exact=True).click()
            page.get_by_label('Email').fill('alice'+suffix+'@example.com')
            page.get_by_label('Password').fill('test-password-123')
            page.get_by_role('dialog').get_by_role('button', name='Log in', exact=True).click()
            page.get_by_role('button', name='My Profile', exact=True).click()
            expect(page.get_by_label('Bio', exact=True)).to_have_count(0)
            page.get_by_role('button', name='Edit profile', exact=True).click()
            page.get_by_label('Profile photo').set_input_files(
                {'name': 'avatar.png', 'mimeType': 'image/png', 'buffer': png.getvalue()}
            )
            page.get_by_role('button', name='Save Profile', exact=True).click()
            expect(page.get_by_text('Profile updated', exact=True)).to_be_visible()
            expect(page.get_by_label('Bio', exact=True)).to_have_count(0)
            expect(page.locator('.portal-profile-header img')).to_have_attribute('src', re.compile(r'/media/'))
            guest.goto(shared_url)
            expect(guest.locator('.portal-author img')).to_have_attribute('src', re.compile(r'/media/'))
            page.get_by_role('button', name='Log out', exact=True).click()
            guest.close()

            # A separate registered user sees the shared Kilim option and can bookmark.
            page.get_by_role('button',name='Log in',exact=True).click()
            page.get_by_role('button',name='New here? Create an account').click()
            page.get_by_label('Username').fill('bob'+suffix)
            page.get_by_label('Email').fill('bob'+suffix+'@example.com')
            page.get_by_label('Password').fill('test-password-123')
            page.get_by_role('button',name='Create account').click()
            expect(page.get_by_text('Hi, bob'+suffix)).to_be_visible()
            page.get_by_role('button',name='+ Add Craft').click()
            page.get_by_text('Appearance and measurements',exact=True).click()
            expect(page.get_by_label('Diamond Motif')).to_be_visible()
            page.get_by_label('Product Name').fill('Unsaved test edit')
            page.once('dialog',lambda dialog: dialog.dismiss())
            page.get_by_role('button',name='Explore').click()
            expect(page.get_by_role('heading',name='Add a New Craft')).to_be_visible()
            page.once('dialog',lambda dialog: dialog.accept())
            page.get_by_role('button',name='Explore').click()
            page.get_by_placeholder('Search crafts, materials, locations...').fill('CI Diamond Kilim '+suffix)
            page.locator('.portal-card').filter(has_text='CI Diamond Kilim '+suffix).first.click()
            expect(page.get_by_text('Blue, White',exact=False)).to_be_visible()
            expect(page.get_by_text('Loom',exact=False)).to_be_visible()
            page.get_by_text('Locations',exact=True).click()
            expect(page.get_by_text('Cultural origin map',exact=True)).to_be_visible()
            photo_trigger = page.get_by_role('button', name='Enlarge photo', exact=True)
            expect(page.get_by_text('Photo credit: Test archive', exact=True)).to_be_visible()
            capture_release_view(page, "published-detail")
            photo_trigger.press('Enter')
            viewer = page.get_by_role('dialog', name='Photo viewer')
            expect(viewer).to_be_visible()
            expect(viewer.get_by_text('Kilim detail photo', exact=True)).to_be_visible()
            expect(viewer.get_by_role('link', name='Photo source')).to_have_attribute('href', 'https://example.com/kilim-photo')
            page.get_by_role('button',name='Zoom in').click()
            expect(page.get_by_text('150%',exact=True)).to_be_visible()
            page.keyboard.press('Escape')
            expect(page.get_by_role('dialog',name='Photo viewer')).not_to_be_visible()
            expect(photo_trigger).to_be_focused()
            production = page.get_by_role('region', name='Production steps')
            expect(production.get_by_role('heading', level=3)).to_have_text(['Weave the field', 'Prepare the wool'])
            contributions = page.get_by_role('region', name='Community contributions')
            contributions.get_by_role('button', name='Add comment').click()
            contributions.get_by_label('Comment', exact=True).fill('I recognize the border pattern.')
            contributions.get_by_role('button', name='Post', exact=True).click()
            expect(contributions.get_by_text('I recognize the border pattern.', exact=True)).to_be_visible()
            contributions.get_by_role('button', name='Share a story').click()
            contributions.get_by_label('Your story or connection to this craft').fill(
                'My aunt kept a similar kilim by her front door.'
            )
            contributions.get_by_role('button', name='Post', exact=True).click()
            expect(contributions.get_by_text('My aunt kept a similar kilim by her front door.', exact=True)).to_be_visible()
            page.get_by_role('button',name='♡ Save Craft').click()
            page.get_by_role('button',name='Saved Crafts').click()
            expect(page.get_by_text('CI Diamond Kilim '+suffix)).to_be_visible()
            if os.environ.get('INDIGENOUSCRAFT_DB_PATH') == '/tmp/indigenouscraft-browser-ci.sqlite':
                page.locator('.portal-card').filter(has_text='CI Diamond Kilim '+suffix).click()
                reason = 'Verify the moderation queue '+suffix
                page.once('dialog', lambda dialog: dialog.accept(reason))
                page.get_by_role('button',name='Report',exact=True).click()
                expect(page.get_by_text('Thank you. Your report was submitted for review.')).to_be_visible()
                expect(page.get_by_role('button',name='Admin',exact=True)).to_have_count(0)
                page.get_by_role('button',name='Log out').click()
                with sqlite3.connect('/tmp/indigenouscraft-browser-ci.sqlite') as db:
                    expected_users = db.execute('SELECT COUNT(*) FROM users').fetchone()[0]
                    db.execute('UPDATE users SET is_admin=1 WHERE username=?', ('alice'+suffix,))
                page.get_by_role('button',name='Log in',exact=True).click()
                page.get_by_label('Email').fill('alice'+suffix+'@example.com')
                page.get_by_label('Password').fill('test-password-123')
                page.get_by_role('dialog').get_by_role('button',name='Log in',exact=True).click()
                page.get_by_role('button',name='Admin',exact=True).click()
                expect(page.get_by_role('status').filter(has_text=f'{expected_users} users ·')).to_be_visible()
                entry = page.get_by_role('article').filter(has_text=reason)
                expect(entry.get_by_role('link',name='Open reported craft')).to_be_visible()
                capture_release_view(page, "admin-queue")
                entry.get_by_role('button',name='Dismiss').click()
                expect(page.get_by_text('Report dismissed.',exact=True)).to_be_visible()
                page.get_by_role('button',name='Dismissed',exact=True).click()
                expect(page.get_by_role('article').filter(has_text=reason)).to_be_visible()
                page.goto(shared_url)
                hide = page.get_by_role('button', name='Hide craft', exact=True)
                expect(hide).to_be_visible()
                page.once('dialog', lambda dialog: dialog.dismiss())
                hide.click()
                expect(hide).to_be_visible()
                page.once('dialog', lambda dialog: dialog.accept())
                hide.click()
                expect(page.get_by_text('Craft hidden from the public catalog.', exact=True)).to_be_visible()
                assert page.request.get(
                    shared_url.replace('127.0.0.1:5173/?product=', '127.0.0.1:8000/api/v1/products/')
                ).status == 404
        finally:
            page.screenshot(path='/tmp/indigenouscraft-browser-smoke.png',full_page=True)
            browser.close()
