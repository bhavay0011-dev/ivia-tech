# IVIA Technologies — brief

- **Site:** https://tech.iviasolutions.in (GitHub Pages, CNAME in repo)
- **What:** the engineering company of the IVIA Solutions group. Full-service technology partner: AI (strategy, architecture, agents, evals, generative AI, AI design), engineering (digital strategy, architecture, product, mobile, enterprise apps, cloud/DevOps, security, data, UX, QA, managed support) and commerce (experience, growth, operations). Scope mirrors mindstix.com; all copy written fresh.
- **Group:** parent hub www.iviasolutions.in · IVIA Marketing (marketing.iviasolutions.in) · IVIA Studio (studio.iviasolutions.in)
- **Contacts:** connect@iviasolutions.in (enquiries), support@iviasolutions.in (existing clients), WhatsApp/phone +91 86 07 07 05 05
- **Look:** visual reference "Quantum Human" (MotionSites): black home, dark heroes, light inner bodies. Animations are new, not reused from Studio or Marketing.
- **Rules:** no invented clients, stats or reviews. Sample engagements are labelled "Sample engagement". SEO and GEO on every page. Chat assistant (persona `tech`) via the shared Worker.
- **Tracking:** GA4 G-GDV2GVXPKS, Meta Pixel 1090310874025270, Clarity vr3gfchndq (shared with Studio).

## Placeholders / to confirm
- Three "Sample engagement" work cards: replace with real case studies when available.
- Worker needs the tech origin, a `tech` persona and fact sheet (until then the chat answers from its offline KB and the /hit beacon returns 403).

## Build
`python3 build/build.py` regenerates every page, sitemap.xml, robots.txt, llms.txt and assets/chat-kb.js from `build/content.py`. Bump `V` in build.py on every CSS/JS change.
