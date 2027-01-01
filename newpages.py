# -*- coding: utf-8 -*-
"""
Generators for the new UR page structure added on universalrelocations.com
(per-hub shipping-to-{dest} silos, shipping-worldwide/{country}, customs-help,
local-moving, interstate-moving, self-storage, ocean-freight, Pakistan, and
flat Saudi/Canada corridor pages). Rich, Shiprocket-styled, SEO-unique pages
built from the shared component library in expand.py. URL parity is driven by
new_pages.txt so exactly the same slugs are produced as on the live site.
"""
import os, re
import expand as X
import facts as _facts

HUB = {"usa": "the USA", "india": "India", "uae": "the UAE"}
HUB_SHORT = {"usa": "USA", "india": "India", "uae": "UAE"}

WW = {  # shipping-worldwide destinations
    "australia": "Australia", "canada": "Canada", "uk": "the UK",
    "singapore": "Singapore", "saudi-arabia": "Saudi Arabia",
    "south-africa": "South Africa", "philippines": "the Philippines",
    "indonesia": "Indonesia", "pakistan": "Pakistan", "europe": "Europe",
}
IN_CITY = {  # destination cities in India (usa/shipping-to-india/{city})
    "mumbai": "Mumbai", "delhi": "Delhi", "bangalore": "Bangalore",
    "hyderabad": "Hyderabad", "chennai": "Chennai", "kolkata": "Kolkata",
    "pune": "Pune", "ahmedabad": "Ahmedabad", "jaipur": "Jaipur", "lucknow": "Lucknow",
}
US_STATE = {  # origin US states (usa/shipping-to-india/from-{state})
    "california": "California", "connecticut": "Connecticut", "georgia": "Georgia",
    "maryland": "Maryland", "massachusetts": "Massachusetts", "new-jersey": "New Jersey",
    "ohio": "Ohio", "pennsylvania": "Pennsylvania", "texas": "Texas",
}
IN_ORIGIN = {  # origin cities in India (india/shipping-to-usa/from-{city})
    "bangalore": "Bangalore", "chennai": "Chennai", "delhi": "Delhi",
    "hyderabad": "Hyderabad", "mumbai": "Mumbai",
}
CORR_PLACE = {  # for flat shipping-to-X-from-Y corridor pages
    "usa": "the USA", "canada": "Canada", "saudi-arabia": "Saudi Arabia",
    "uae": "the UAE", "india": "India", "pakistan": "Pakistan",
}
MODE_LABEL = {"air-freight": "Air Freight", "baggage": "Baggage &amp; Box Shipping",
              "groupage": "Groupage (LCL) Shipping"}
MODE_KEY = {"air-freight": "air-freight", "baggage": "baggage", "groupage": "lcl"}

_BUILT = set()  # set of slugs actually generated this run (for safe internal linking)


def _cta2():
    return ('<p><a class="btn btn-primary" href="/moving-calculator/">Estimate your volume</a> '
            '<a class="btn btn-ghost" href="/contact-us/" style="margin-left:8px">Get a free quote</a></p>')


def _shared_tail(g, subject, faqs, with_fidi_slug=None, with_fidi_name=None):
    """Common comprehensive bands every new page ends with."""
    t = (X.cost_timeline_section(subject)
         + X.docs_section(alt=False)
         + X.core_strengths()
         + X.why_us_band()
         + X.trust_logos(g, alt=True))
    if with_fidi_slug:
        t = X.fidi_guide_section(with_fidi_slug, with_fidi_name) + t
    t += X.faq_isec(faqs) + X.cta_isec()
    return t


# ---------------------------------------------------------------------------
# Category builders
# ---------------------------------------------------------------------------
def _corridor_hub(g, o, d):
    fc, tc = HUB[o], HUB[d]
    title = f"Shipping from {fc} to {tc}"
    faqs = X._pair_faqs(fc, fc, tc, tc)
    intro = (f'<p>Moving from <b>{fc}</b> to <b>{tc}</b>? Universal Relocations runs one of the busiest '
             f'{HUB_SHORT[o]}–{HUB_SHORT[d]} corridors in the industry. With our own offices, crews and '
             f'in-house customs brokers on <em>both</em> ends, one team owns your move door-to-door — packing, '
             f'ocean or air freight, customs clearance and final delivery. 28+ years of experience, full FMC '
             f'licensing and FIDI/FAIM accreditation back every shipment.</p>' + _cta2())
    angle = _facts.route_angle(o, d)
    know = (f'<p>Most {fc}-to-{tc} household moves travel by sea — LCL (groupage) for part-loads and FCL for a full '
            f'home — with air freight for anything urgent. We prepare all export documentation, book the best sailing '
            f'or flight, and clear customs on arrival in {tc}, including any Transfer of Residence or duty relief you '
            f'qualify for. Your dedicated move manager confirms timing and the most cost-effective option for your volume.</p>'
            + (f'<p>{angle}</p>' if angle else ''))
    sub = [("air-freight", "Air freight"), ("baggage", "Baggage &amp; boxes"), ("groupage", "Groupage (LCL)")]
    # only link to mode sub-pages that actually exist for this corridor
    sub = [(s, lbl) for s, lbl in sub if f"{o}/shipping-to-{d}/{s}" in _BUILT]
    links = "".join(f'<a href="/{o}/shipping-to-{d}/{s}/">{fc} &rarr; {tc}: {lbl}</a>' for s, lbl in sub)
    sections = (
        X.isec(X.lead_split(intro, X.STATS))
        + X.orange_stats()
        + X.prompt_band(title=f"Get an instant {HUB_SHORT[o]}-to-{HUB_SHORT[d]} estimate")
        + X._ship_modes_section(fc, tc)
        + X.isec(X.media_row(g["HERO_SHIP"], f"How {fc}-to-{tc} shipping works", know))
        + (X.isec(f'<div class="related-routes">{links}</div>',
                  head=X.sec_head(f"Ways to ship from {fc} to {tc}", "", "Explore")) if links else "")
        + X.compare_table()
        + _shared_tail(g, f"your move from {fc} to {tc}", faqs,
                       with_fidi_slug=d if _facts.has(d) else None, with_fidi_name=tc))
    return title, [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), (f"Shipping to {HUB_SHORT[d]}", "")], sections, \
        f"Shipping from {fc} to {tc} — packing, ocean &amp; air freight, customs and door-to-door delivery with Universal Relocations.", \
        g["HERO_SHIP"], faqs


def _corridor_mode(g, o, d, mode):
    fc, tc = HUB[o], HUB[d]
    m = X.MODES[MODE_KEY[mode]]
    lbl = MODE_LABEL[mode]
    title = f"{fc.title()} to {tc}: {lbl}".replace("The ", "")
    title = f"{lbl} from {fc} to {tc}"
    faqs = [
        (f"How long does {lbl.split('&')[0].strip().lower()} take from {fc} to {tc}?",
         f"{m['tag']} Your move manager confirms exact {fc}-to-{tc} timing after a quick survey or packing list."),
        (f"What does {lbl.split('&')[0].strip().lower()} from {fc} to {tc} cost?",
         f"{m['best_for']} Use our Moving Calculator or book a free survey for a firm, itemised quote with no hidden fees."),
        (f"Do you clear customs in {tc}?",
         f"Yes — we handle all export paperwork in {fc} and clear customs on arrival in {tc}, including Transfer of Residence and duty relief where you qualify."),
    ]
    intro = (f'<p>Need <b>{lbl.lower()}</b> from {fc} to {tc}? {m["overview"]}</p>'
             f'<p>On the {fc}–{tc} corridor, Universal Relocations owns the move end to end — collection, packing, '
             f'documentation, freight and customs clearance in {tc}.</p>' + _cta2())
    sections = (
        X.isec(X.lead_split(intro, X.STATS))
        + X.orange_stats()
        + X.prompt_band(title=f"Get a {lbl.lower()} quote for {fc} &rarr; {tc}")
        + X.isec(X.check_grid(m["included"]), alt=True,
                 head=X.sec_head(f"What's included", "Everything handled by one team.", "Inclusions"))
        + X.isec(X.step_cards([(f"Step {i+1}", s) for i, s in enumerate(m["how"])]),
                 head=X.sec_head("How it works", "", "Process"))
        + X.compare_table()
        + _shared_tail(g, f"{lbl.lower()} from {fc} to {tc}", faqs))
    return title, [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), (f"Shipping to {HUB_SHORT[d]}", f"/{o}/shipping-to-{d}/"), (lbl, "")], \
        sections, f"{lbl} from {fc} to {tc} — {m['tag']}", g[m["hero"]], faqs


def _place_corridor(g, o, d, place_name, place_kind, crumb_label, subject_place):
    """Generic origin/destination-specific corridor page (from-state, dest-city, from-city)."""
    fc, tc = HUB[o], HUB[d]
    faqs = X._pair_faqs(subject_place, fc, tc if place_kind != "dest" else place_name, tc)
    if place_kind == "from":   # from a specific origin place to the destination country
        headline = f"Shipping from {place_name} to {tc}"
        lead = (f'<p>Relocating from <b>{place_name}</b> to {tc}? Universal Relocations collects from your door in '
                f'{place_name} and delivers across {tc} — packing, ocean or air freight, customs and final delivery, '
                f'all managed by one team. We run regular {fc}-to-{tc} sailings, so {place_name} movers get reliable '
                f'schedules and firm, itemised pricing.</p>' + _cta2())
        ship_fc, ship_tc = place_name, tc
    else:                      # to a specific destination city from the origin country
        headline = f"Shipping from {fc} to {place_name}"
        lead = (f'<p>Shipping from <b>{fc}</b> to <b>{place_name}</b>? Universal Relocations moves households from '
                f'across {fc} to {place_name} and the surrounding region — export-grade packing, ocean or air freight, '
                f'customs clearance and door-to-door delivery. Our {tc} hub and in-house brokers clear your goods into '
                f'{place_name} smoothly, including Transfer of Residence relief.</p>' + _cta2())
        ship_fc, ship_tc = fc, place_name
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + X.prompt_band(title=f"Get an estimate: {ship_fc} &rarr; {ship_tc}")
        + X._ship_modes_section(ship_fc, ship_tc)
        + X.compare_table()
        + _shared_tail(g, f"your move from {ship_fc} to {ship_tc}", faqs))
    return headline, [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), (f"Shipping to {HUB_SHORT[d]}", f"/{o}/shipping-to-{d}/"), (crumb_label, "")], \
        sections, f"{headline} — packing, freight, customs and door-to-door delivery with Universal Relocations.", \
        g["HERO_SHIP"], faqs


def _topic_page(g, o, d, topic):
    fc, tc = HUB[o], HUB[d]
    if topic == "boxes":
        title = f"Shipping Boxes from {fc} to {tc}"
        lead = (f'<p>Just sending a few <b>boxes</b> from {fc} to {tc}? Our box-shipping service collects from your door '
                f'with transparent per-box pricing and no airline excess-baggage fees — by sea for the lowest cost or by '
                f'air when you need it fast. Perfect for students, single movers and anyone shipping a modest load.</p>' + _cta2())
        body = X.check_grid(["Door collection across the USA", "Sturdy export-grade boxes &amp; packing",
                             "Per-box pricing, no airline fees", "Sea or air — your choice of speed",
                             "Customs clearance in India included", "Door delivery with tracking"])
        subj = "shipping boxes to India"
    elif topic == "rates":
        title = f"{fc.title()} to {tc} Shipping Rates".replace("The ", "")
        title = f"Shipping Rates from {fc} to {tc}"
        lead = (f'<p>Want <b>{fc}-to-{tc} shipping rates</b>? Pricing depends on volume and service — LCL (shared '
                f'container), FCL (full container), air freight or per-box baggage. There are no hidden fees: you get a '
                f'firm, itemised quote after a free video survey, or an instant ballpark from our Moving Calculator.</p>' + _cta2())
        body = X.feature_cards([
            ("ship", "LCL / groupage", "Pay only for the cubic space your goods occupy — best for part-loads."),
            ("cubes", "FCL full container", "Flat rate for a 20ft/40ft container — best value for a full home."),
            ("air", "Air freight", "Priced on chargeable weight — fastest for urgent, smaller loads."),
            ("box", "Baggage &amp; boxes", "Simple per-box pricing with no airline excess fees."),
        ])
        subj = "your move to India"
    elif topic == "televisions":
        title = f"Shipping a TV from {fc} to {tc}"
        lead = (f'<p>Shipping a <b>television</b> from {fc} to {tc}? We custom-crate flat-screens to export grade, '
                f'handle the documentation, and clear customs in {tc} — so your TV arrives safely alongside the rest of '
                f'your household goods. Note that broadcast standards differ, so we\'ll advise on compatibility before you ship.</p>' + _cta2())
        body = X.check_grid(["Custom timber/foam crating for flat-screens", "All-risk transit insurance available",
                             "Shipped with your household goods or standalone", "Customs clearance in India handled",
                             "Advice on voltage &amp; broadcast compatibility", "Door-to-door delivery with tracking"])
        subj = "shipping a TV to India"
    else:  # faq
        title = f"{fc.title()} to {tc} Shipping FAQ".replace("The ", "")
        title = f"Shipping from {fc} to {tc}: FAQ"
        lead = (f'<p>Common questions about shipping from {fc} to {tc} — costs, timelines, customs, Transfer of '
                f'Residence, insurance and what you can send. Still unsure? Our move consultants are a call away.</p>' + _cta2())
        body = ""
        subj = "your move to India"
    faqs = X._pair_faqs(fc, fc, tc, tc) + [
        ("Can I ship a part-load or just boxes?",
         "Yes — choose LCL (shared container) or per-box baggage shipping for smaller loads, or FCL for a full home."),
        ("Do you help with Transfer of Residence (TR)?",
         f"Yes — we prepare TR and duty-relief paperwork and clear customs in {tc} in-house."),
    ]
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + (X.isec(body, alt=True, head=X.sec_head("What's included", "", "Details")) if body else "")
        + X.prompt_band()
        + X.compare_table()
        + _shared_tail(g, subj, faqs, with_fidi_slug=d if _facts.has(d) else None, with_fidi_name=tc))
    return title, [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), (f"Shipping to {HUB_SHORT[d]}", f"/{o}/shipping-to-{d}/"),
                   (topic.title(), "")], sections, \
        f"{title} — Universal Relocations.", g["HERO_SHIP"], faqs


def _ww_page(g, o, country_slug, baggage=False):
    fc = HUB[o]
    cname = WW[country_slug]
    if baggage:
        title = f"Baggage Shipping from {fc} to {cname}"
        lead = (f'<p>Sending <b>baggage and boxes</b> from {fc} to {cname}? Our door-to-door baggage service ships '
                f'excess luggage and boxes with transparent per-piece pricing and no airline fees — by air for speed or '
                f'sea for savings, with customs clearance in {cname} handled for you.</p>' + _cta2())
        subj = f"baggage shipping to {cname}"
    else:
        title = f"Shipping from {fc} to {cname}"
        lead = (f'<p>Relocating from <b>{fc}</b> to <b>{cname}</b>? Universal Relocations handles the whole door-to-door '
                f'move — export-grade packing, ocean or air freight, customs clearance and final delivery. With 28+ years '
                f'of experience and worldwide agent coverage, we ship households and businesses from {fc} to {cname} with '
                f'firm pricing and full tracking.</p>' + _cta2())
        subj = f"your move to {cname}"
    faqs = X._pair_faqs(fc, fc, cname, cname)
    know = (f'<p>Most {fc}-to-{cname} moves travel by sea — LCL for part-loads, FCL for a full home — with air freight '
            f'for urgent items. We prepare all export documentation and clear customs on arrival in {cname}, including '
            f'any relief you qualify for. Transit time varies by port and season; your move manager confirms the fastest, '
            f'most cost-effective option for your volume.</p>')
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + X.prompt_band(title=f"Get a {fc}-to-{cname} estimate")
        + X._ship_modes_section(fc, cname)
        + X.isec(X.media_row(g["HERO_SHIP"], f"What to know about shipping to {cname}", know))
        + (X.isec(f'<div class="prose">{_facts.about_section(country_slug)}</div>', alt=True,
                  head=X.sec_head(f"About {cname}", "Local facts for your move.", "Destination guide"))
           if _facts.has(country_slug) else "")
        + X.compare_table()
        + _shared_tail(g, subj, faqs,
                       with_fidi_slug=country_slug if _facts.has(country_slug) else None, with_fidi_name=cname))
    crumbs = [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), ("Shipping worldwide", "/shipping-worldwide/")]
    if baggage:
        crumbs += [(cname, f"/{o}/shipping-worldwide/{country_slug}/"), ("Baggage", "")]
    else:
        crumbs += [(cname, "")]
    return title, crumbs, sections, \
        f"{title} — packing, freight, customs and door-to-door delivery with Universal Relocations.", \
        g["HERO_SHIP"], faqs


def _customs_help(g, o):
    fc = HUB[o]
    title = f"Customs Clearance Help in {fc}"
    faqs = [
        (f"Do you clear customs in {fc}?",
         f"Yes — our in-house brokers handle import and export customs clearance in {fc}, so you deal with one team, not a separate broker."),
        ("What is Transfer of Residence (TR)?",
         "TR is duty relief for people relocating their primary residence. We assess your eligibility and prepare every form so qualifying used household goods clear with minimal or no duty."),
        ("What documents do I need?",
         "Typically a passport/visa, packing list, bill of lading or airway bill, and proof of residence. We give you a personalised checklist up front."),
    ]
    lead = (f'<p>Customs is where most international moves get stuck — unless your mover clears it themselves. In {fc}, '
            f'Universal Relocations has <b>in-house licensed customs brokers</b>, so documentation, duty assessment, '
            f'Transfer of Residence relief and inspections are all handled by the same team that packed and shipped your '
            f'goods. No surprise brokerage bills, no finger-pointing.</p>' + _cta2())
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + X.prompt_band(title="Ask our customs team a question")
        + X.docs_section(alt=True)
        + X.isec(X.check_grid(["In-house licensed customs brokers", "Transfer of Residence &amp; duty relief",
                               "Import &amp; export documentation prepared", "Restricted/duty-item guidance",
                               "Inspection handling &amp; representation", "One team, start to finish"]),
                 head=X.sec_head(f"How we clear your goods in {fc}", "", "What we do"))
        + X.core_strengths() + X.why_us_band() + X.trust_logos(g, alt=True)
        + X.faq_isec(faqs) + X.cta_isec())
    return title, [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), ("Customs help", "")], sections, \
        f"Customs clearance help in {fc} — in-house brokers, Transfer of Residence and duty relief from Universal Relocations.", \
        g["HERO_LOGISTICS"], faqs


def _moving_kind(g, o, kind):
    """local-moving / interstate-moving for a hub."""
    fc = HUB[o]
    if kind == "local-moving":
        title = f"Local Moving in {fc}"
        what = "local home and office moves"
        body = ("Moving across town in " + fc + "? Our local crews bring the same export-grade packing, protection and "
                "care we use on international moves — to your new home down the road. Transparent hourly or fixed "
                "pricing, full insurance, and a team that treats your belongings like their own.")
        incl = ["Professional packing &amp; materials", "Furniture dismantle &amp; reassembly", "Careful loading &amp; transport",
                "Optional unpacking &amp; debris removal", "Transit protection &amp; insurance", "Fixed or hourly pricing"]
        subj = "your local move"
    else:
        title = f"Interstate Moving in {fc}"
        what = "long-distance moves between states"
        body = ("Relocating to another state? Universal Relocations handles " + what + " end-to-end — packing, loading, "
                "long-haul transport and delivery — with clear pricing and a single coordinator from first call to final box.")
        incl = ["Full-service packing", "Long-haul transport", "Inventory &amp; tracking", "Storage in transit if needed",
                "Furniture protection &amp; reassembly", "Dedicated move coordinator"]
        subj = "your interstate move"
    faqs = [
        (f"How much does {title.lower()} cost?",
         "Price depends on volume, distance and services. Book a free survey or use our Moving Calculator for a firm, itemised quote."),
        ("Are my belongings insured?",
         "Yes — all-risk transit insurance is available, and our crews pack to protect everything in transit."),
        ("Can you store my goods mid-move?",
         "Yes — we offer secure short- and long-term storage at our own warehouses if your dates don't line up."),
    ]
    lead = f'<p>{body}</p>' + _cta2()
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + X.prompt_band()
        + X.isec(X.check_grid(incl), alt=True, head=X.sec_head("What's included", "", "Inclusions"))
        + X.isec(X.step_cards([(t, d) for t, d in X.GEN_STEPS]), head=X.sec_head("How your move works", "", "Process"))
        + X.core_strengths() + X.why_us_band() + X.trust_logos(g, alt=True)
        + X.faq_isec(faqs) + X.cta_isec())
    return title, [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), (title.split(" in ")[0], "")], sections, \
        f"{title} with Universal Relocations — professional packing, transport and insurance.", \
        g["HERO_LOGISTICS"], faqs


def _pakistan(g, o):
    """{hub}/moving-to-pakistan and bare moving-to-pakistan."""
    if o:
        fc = HUB[o]
        title = f"Moving from {fc} to Pakistan"
        lead = (f'<p>Relocating from <b>{fc}</b> to <b>Pakistan</b>? Universal Relocations ships households and personal '
                f'effects from {fc} to Karachi, Lahore, Islamabad and across Pakistan — packing, ocean or air freight, '
                f'customs clearance and door-to-door delivery, managed by one team.</p>' + _cta2())
        fcn = fc
        crumbs = [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), ("Moving to Pakistan", "")]
        subj = f"your move from {fc} to Pakistan"
    else:
        title = "Moving to Pakistan"
        lead = ('<p>Planning a move to <b>Pakistan</b>? Universal Relocations relocates families and businesses to '
                'Karachi, Lahore, Islamabad and beyond — export-grade packing, ocean or air freight, customs clearance '
                'and door-to-door delivery, with 28+ years of experience and worldwide agent coverage.</p>' + _cta2())
        fcn = "your origin"
        crumbs = [("Home", "/"), ("Destinations", "/shipping-worldwide/"), ("Moving to Pakistan", "")]
        subj = "your move to Pakistan"
    faqs = X._country_faqs("Pakistan")
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + X.prompt_band(title="Get an estimate for moving to Pakistan")
        + X._ship_modes_section(fcn, "Pakistan")
        + (X.isec(f'<div class="prose">{_facts.about_section("pakistan")}</div>', alt=True,
                  head=X.sec_head("About Pakistan", "Local facts for your move.", "Destination guide"))
           if _facts.has("pakistan") else "")
        + X.compare_table()
        + _shared_tail(g, subj, faqs, with_fidi_slug="pakistan" if _facts.has("pakistan") else None, with_fidi_name="Pakistan"))
    return title, crumbs, sections, \
        "Moving to Pakistan with Universal Relocations — international packing, shipping, customs and delivery.", \
        g["HERO_SHIP"], faqs


def _ocean_freight(g, kind):
    """india/ocean-freight/{groupage|container-shipping}."""
    if kind == "groupage":
        title = "Ocean Freight Groupage from India"
        m = X.MODES["lcl"]
        lbl = "groupage (LCL)"
    else:
        title = "Container Shipping (FCL) from India"
        m = X.MODES["fcl"]
        lbl = "full-container (FCL)"
    lead = (f'<p>Looking for <b>{lbl} ocean freight from India</b>? {m["overview"]}</p>'
            f'<p>Universal Relocations runs regular sailings from Indian ports with in-house packing, documentation and '
            f'customs — so your {lbl} shipment is handled by one team from pickup to destination delivery.</p>' + _cta2())
    faqs = [
        (f"What is {lbl} ocean freight?",
         m["overview"][:240] + "…"),
        ("How long does ocean freight from India take?",
         "Transit varies by destination port and season — typically a few weeks to a couple of months door-to-door. Your move manager confirms exact timing."),
        ("Do you handle export customs in India?",
         "Yes — our in-house brokers prepare all export documentation and clear your shipment at the Indian port."),
    ]
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + X.prompt_band()
        + X.isec(X.check_grid(m["included"]), alt=True, head=X.sec_head("What's included", "", "Inclusions"))
        + X.isec(X.step_cards([(f"Step {i+1}", s) for i, s in enumerate(m["how"])]),
                 head=X.sec_head("How it works", "", "Process"))
        + X.compare_table()
        + _shared_tail(g, "your ocean freight shipment", faqs))
    return title, [("Home", "/"), ("India", "/india/"), ("Ocean freight", ""), (kind.replace("-", " ").title(), "")], \
        sections, f"{title} — {m['tag']}", g["HERO_SHIP"], faqs


def _storage(g, o, city_slug):
    fc = HUB[o]
    cname = {"bangalore": "Bangalore", "chennai": "Chennai", "hyderabad": "Hyderabad", "dubai": "Dubai"}[city_slug]
    title = f"Self-Storage &amp; Warehousing in {cname}"
    lead = (f'<p>Need secure <b>storage in {cname}</b>? Universal Relocations offers clean, monitored short- and '
            f'long-term storage at our own {cname} facilities — ideal between moves, during renovations, or when your '
            f'shipping dates don\'t line up. Your goods are inventoried, protected and insurable, and we can collect, '
            f'store and re-deliver as part of one move.</p>' + _cta2())
    faqs = [
        (f"How much does storage in {cname} cost?",
         "Storage is priced by volume and duration. Tell us what you need to store and for how long for a firm monthly rate."),
        ("Is my stored property secure and insured?",
         "Yes — our warehouses are monitored and access-controlled, and storage insurance is available."),
        ("Can you collect and re-deliver?",
         "Yes — we can pack, collect, store and later re-deliver your goods as a single managed move."),
    ]
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + X.prompt_band(title=f"Get a storage quote in {cname}")
        + X.isec(X.check_grid(["Monitored, access-controlled warehouses", "Short- &amp; long-term options",
                               "Full inventory of every item", "Storage insurance available",
                               "Collection &amp; re-delivery", "Clean, dry, pest-controlled space"]),
                 alt=True, head=X.sec_head("Why store with us", "", "Inclusions"))
        + X.core_strengths() + X.why_us_band() + X.trust_logos(g, alt=True)
        + X.faq_isec(faqs) + X.cta_isec())
    crumbs = [("Home", "/"), (HUB_SHORT[o], f"/{o}/"), ("Storage", "/services/storage/"), (cname, "")]
    return title, crumbs, sections, \
        f"Self-storage and warehousing in {cname} — secure short- and long-term storage from Universal Relocations.", \
        g["HERO_LOGISTICS"], faqs


def _flat_corridor(g, dest, origin):
    tc, fc = CORR_PLACE[dest], CORR_PLACE[origin]
    title = f"Shipping to {tc} from {fc}"
    lead = (f'<p>Shipping from <b>{fc}</b> to <b>{tc}</b>? Universal Relocations manages the full door-to-door move — '
            f'export-grade packing, ocean or air freight, customs clearance and delivery — with worldwide agent coverage '
            f'and firm, itemised pricing. One team coordinates your {fc}-to-{tc} shipment from first call to final box.</p>' + _cta2())
    faqs = X._pair_faqs(fc, fc, tc, tc)
    destslug = dest if _facts.has(dest) else None
    know = (f'<p>Most {fc}-to-{tc} moves travel by sea — LCL for part-loads, FCL for a full home — with air freight for '
            f'urgent items. We prepare all export documentation and clear customs on arrival in {tc}, including any relief '
            f'you qualify for. Your move manager confirms the fastest, most cost-effective option for your volume.</p>')
    sections = (
        X.isec(X.lead_split(lead, X.STATS))
        + X.orange_stats()
        + X.prompt_band(title=f"Get a {fc}-to-{tc} estimate")
        + X._ship_modes_section(fc, tc)
        + X.isec(X.media_row(g["HERO_SHIP"], f"What to know about shipping to {tc}", know))
        + X.compare_table()
        + _shared_tail(g, f"your move from {fc} to {tc}", faqs, with_fidi_slug=destslug, with_fidi_name=tc))
    return title, [("Home", "/"), ("Shipping worldwide", "/shipping-worldwide/"), (title, "")], sections, \
        f"{title} — packing, freight, customs and door-to-door delivery with Universal Relocations.", \
        g["HERO_SHIP"], faqs


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------
def build_new_pages(g, cta_block=""):
    interior = g["interior"]; write = g["write"]
    here = os.path.dirname(os.path.abspath(__file__))
    listpath = os.path.join(here, "new_pages.txt")
    if not os.path.exists(listpath):
        print("new_pages.txt not found — skipping new pages"); return
    slugs = [l.strip() for l in open(listpath) if l.strip()]
    global _BUILT
    _BUILT = set(slugs)
    built = 0
    for slug in slugs:
        parts = slug.split("/")
        res = None
        m = re.match(r"^(usa|india|uae)/shipping-to-(usa|india|uae)$", slug)
        if m:
            res = _corridor_hub(g, m.group(1), m.group(2))
        elif re.match(r"^(usa|india|uae)/shipping-to-(usa|india|uae)/(air-freight|baggage|groupage)$", slug):
            o, d, mode = parts[0], parts[1].replace("shipping-to-", ""), parts[2]
            res = _corridor_mode(g, o, d, mode)
        elif re.match(r"^usa/shipping-to-india/from-([a-z-]+)$", slug) and parts[2].replace("from-", "") in US_STATE:
            st = parts[2].replace("from-", "")
            res = _place_corridor(g, "usa", "india", US_STATE[st], "from", f"From {US_STATE[st]}", US_STATE[st])
        elif re.match(r"^india/shipping-to-usa/from-([a-z-]+)$", slug) and parts[2].replace("from-", "") in IN_ORIGIN:
            ct = parts[2].replace("from-", "")
            res = _place_corridor(g, "india", "usa", IN_ORIGIN[ct], "from", f"From {IN_ORIGIN[ct]}", IN_ORIGIN[ct])
        elif re.match(r"^usa/shipping-to-india/(boxes|rates|televisions|faq)$", slug):
            res = _topic_page(g, "usa", "india", parts[2])
        elif re.match(r"^usa/shipping-to-india/([a-z-]+)$", slug) and parts[2] in IN_CITY:
            res = _place_corridor(g, "usa", "india", IN_CITY[parts[2]], "dest", IN_CITY[parts[2]], IN_CITY[parts[2]])
        elif re.match(r"^(usa|india|uae)/shipping-worldwide/([a-z-]+)/baggage$", slug):
            res = _ww_page(g, parts[0], parts[2], baggage=True)
        elif re.match(r"^(usa|india|uae)/shipping-worldwide/([a-z-]+)$", slug) and parts[2] in WW:
            res = _ww_page(g, parts[0], parts[2])
        elif re.match(r"^(usa|india|uae)/customs-help$", slug):
            res = _customs_help(g, parts[0])
        elif re.match(r"^(usa|india|uae)/(local-moving|interstate-moving)$", slug):
            res = _moving_kind(g, parts[0], parts[1])
        elif re.match(r"^(usa|india|uae)/moving-to-pakistan$", slug):
            res = _pakistan(g, parts[0])
        elif slug == "moving-to-pakistan":
            res = _pakistan(g, None)
        elif re.match(r"^india/ocean-freight/(groupage|container-shipping)$", slug):
            res = _ocean_freight(g, parts[2])
        elif re.match(r"^india/self-storage/([a-z-]+)$", slug):
            res = _storage(g, "india", parts[2])
        elif re.match(r"^(usa|uae)/storage/([a-z-]+)$", slug):
            res = _storage(g, parts[0], parts[2])
        elif re.match(r"^shipping-to-([a-z-]+)-from-([a-z-]+)$", slug):
            mm = re.match(r"^shipping-to-([a-z-]+)-from-([a-z-]+)$", slug)
            dest, origin = mm.group(1), mm.group(2)
            if dest in CORR_PLACE and origin in CORR_PLACE:
                res = _flat_corridor(g, dest, origin)
        if not res:
            print(f"  [skip: no template] {slug}")
            continue
        title, crumbs, sections, desc, hero, faqs = res
        write(slug, interior(title, crumbs, sections, desc, hero_img=hero,
                             extra_head=X.faq_schema(faqs), raw=True))
        built += 1
    print(f"New pages built: {built} / {len(slugs)}")
