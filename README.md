# Jeff's Apps

The page at https://jeff-art-app.github.io/apps/: a board of my apps, each with its icon and store links.

## Add or update an app

1. Save its icon as `icons/<slug>.png` (320 x 320).
2. Add or edit its entry in `apps.json`. Set `ios` and `android` to the store links, `"soon"` or `"tba"` to show that marker, or `null` to leave that store out. Set `released` to the launch date once an app is live, or `null` before that.
3. Run `python3 build.py --check`. It rebuilds `index.html` and checks that every store link opens.
4. Commit and push to `main`. GitHub Pages updates the site.

This repository is public, so only add apps that are ready to be announced. Don't edit `index.html` by hand; page layout is in `template.html` and `style.css`.
