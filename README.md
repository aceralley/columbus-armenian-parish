# Armenian Church of Columbus

The public website of the Armenian Church of Columbus, a mission parish of the Eastern Diocese. The parish website address is https://columbus.am/.

## Maintain the site

Use Python 3.9 or later with time zone data for America/New_York. Edit events, journal articles, links, and photo captions in `content/`. Main page text is in `build.py`. Place public web images in `docs/assets/` and update `content/image-dimensions.json` when adding images. The stylesheet and browser scripts live in `docs/`.

Run `python3 build.py` and commit the changed source and generated pages together. To preview locally, run `python3 -m http.server 8000 --directory docs` and open http://localhost:8000/.

## Publish

In GitHub, open Settings → Pages and choose **Deploy from a branch**, branch **main**, folder **/docs**. A push to main publishes the contents of that folder. The public pages use relative navigation and asset paths so they can be checked on the GitHub Pages project address before connecting columbus.am.

Newsletter subscriptions, donations, and household registration use their existing external services. The repository contains public website material. See the website’s Privacy, photo permissions & terms page for rights and reuse information.
