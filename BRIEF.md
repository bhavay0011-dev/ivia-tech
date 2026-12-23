# IVIA Technologies — brief

- **Site:** https://tech.iviasolutions.in (GitHub Pages, CNAME in repo)
- **What:** the engineering company of the IVIA Solutions group. Since 24 Dec 2026 three groups: AI agents, commerce, and websites, apps & AR (web and mobile apps, UX design, virtual try-on, AR and VR). 12 service pages. Not offered any more, so never write them as services: enterprise architecture, cloud, DevOps, security, Salesforce, CRM or ERP work, IoT, IT support, dedicated teams. Marketing sites, Shopify and WooCommerce stores and website assistants belong to Studio; ads, SEO and campaigns to Marketing.
- **Group:** parent hub www.iviasolutions.in · IVIA Marketing (marketing.iviasolutions.in) · IVIA Studio (studio.iviasolutions.in)
- **Contacts:** connect@iviasolutions.in (enquiries), support@iviasolutions.in (existing clients), WhatsApp/phone +91 86 07 07 05 05
- **Look:** visual reference "Quantum Human" (MotionSites): black home, dark heroes, light inner bodies. Animations are new, not reused from Studio or Marketing.
- **Rules:** no invented clients, stats or reviews. Sample engagements are labelled "Sample engagement". SEO and GEO on every page. Chat assistant (persona `tech`) via the shared Worker.
- **Tracking:** GA4 G-GDV2GVXPKS, Meta Pixel 1090310874025270, Clarity vr3gfchndq (shared with Studio).

## Placeholders / to confirm
- Two "Sample engagement" work cards: replace with real case studies when available.
- Worker needs the tech origin, a `tech` persona and fact sheet (until then the chat answers from its offline KB and the /hit beacon returns 403).

## Build
`python3 build/build.py` regenerates every page, sitemap.xml, robots.txt, llms.txt and assets/chat-kb.js from `build/content.py` (blog posts also from `content_more.py` and `posts-2026-12.json`). Old addresses are redirect pages: see `REDIRECTS` in build.py. `privacy.html` is not written while `FROZEN` holds it. Bump `V` in build.py on every CSS/JS change.
