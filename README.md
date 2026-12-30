# Armenian Church of Columbus

The public website of the Armenian Church of Columbus, a mission parish of the Eastern Diocese. The parish website address is https://columbus.am/.

## Maintain the site

Use Python 3.9 or later with time zone data for America/New_York. Edit events, journal articles, links, and photo captions in `content/`. Main page text is in `build.py`. Place public web images in `docs/assets/` and update `content/image-dimensions.json` when adding images. The stylesheet and browser scripts live in `docs/`.

Run `python3 build.py` and commit the changed source and generated pages together. To preview locally, run `python3 -m http.server 8000 --directory docs` and open http://localhost:8000/.

## Search visibility

The public domain is `https://columbus.am`. Each build includes every public page in `sitemap.xml`, points search engines to that domain, and allows crawling in `robots.txt`. Keep drafts in a local or access-controlled preview. The household directory stays outside the public site.

After publication, verify the sitemap URLs return HTTP 200, match their canonical URLs and have no restrictive response headers. Check that missing pages return HTTP 404. The error template stays outside the sitemap. The sitemap URL for Google Search Console and Bing Webmaster Tools is `https://columbus.am/sitemap.xml`.

## Publish

In GitHub, open Settings → Pages and choose **Deploy from a branch**, branch **main**, folder **/docs**. A push to main publishes the contents of that folder. The public pages use relative navigation and asset paths so they can be checked on the GitHub Pages project address before connecting columbus.am.

Newsletter subscriptions, donations, and household registration use their existing external services. The repository contains public website material. See the website’s Privacy, photo permissions & terms page for rights and reuse information.

For every parish website update, publish the same change to the hosted Sites version and to this repository. Commit both the source and the rebuilt Pages files, preserve the custom domain in `docs/CNAME`, and verify both publications. Use the `courtesy` field for a photo contributor when the photographer is unknown. Identify confirmed people in the photo caption.

## Public calendar and newsletter

Use `python3 build.py` for an offline build. The dated issue link in `content/newsletter.json` is public. Run `python3 refresh.py` to check the parish Mailchimp RSS feed, save only a newer issue date and public link, then rebuild. Exit 2 means the calendar rebuilt with the last verified issue after an RSS problem. Never copy email tracking parameters, HTML, recipient information, or the household directory into the website.

After a service passes, the next build drops its listing in Columbus local time. Keep the underlying records to preserve previously distributed calendar URLs. Give each upcoming service its own stable ID and use the parish visit page plus its #ID as the calendar source until a matching public issue is available. Add an event-specific public URL to `announcement` only when it features that particular service. For a confirmed same-day end use `end_time` (24-hour local time). Bump `sequence` and update `updated_utc` for calendar revisions. Never guess an end time.

The scheduled workflow checks twice daily and explicitly requests a Pages rebuild after a change. Keep Pages on the main branch /docs setting.
