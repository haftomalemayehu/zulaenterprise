"""Static checks for the ZULA one-page site, no third-party packages required."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "public"

class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.hrefs = []
        self.images = []
        self.meta = []
        self.scripts = []
        self.buttons = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.append(a["id"])
        if tag == "a": self.hrefs.append(a.get("href", ""))
        if tag == "img": self.images.append(a)
        if tag == "meta": self.meta.append(a)
        if tag == "script": self.scripts.append(a)
        if tag == "button": self.buttons.append(a)

class WebsiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "styles.css").read_text(encoding="utf-8")
        cls.page = Elements()
        cls.page.feed(cls.html)
    def test_navigation_targets_exist(self):
        self.assertEqual(len(self.page.ids), len(set(self.page.ids)))
        for href in self.page.hrefs:
            if href.startswith("#"):
                self.assertIn(href[1:], self.page.ids)
    def test_logo_appears_in_header_hero_footer_and_favicon(self):
        # Every logo on the page is a resized copy of the approved master, zula-selected-logo.png.
        self.assertEqual(sum(i.get("src", "").lstrip("/").startswith("zula-selected-logo-") for i in self.page.images), 3)
        self.assertNotIn('src="zula-selected-logo.png', self.html, "serve resized copies, not the 1.1MB master")
        self.assertIn('rel="icon" href="/favicon-32.png', self.html)
        self.assertNotIn("logo.svg", self.html)
        for i in self.page.images:
            self.assertTrue((ROOT / i["src"].split("?")[0].lstrip("/")).is_file())
        self.assertTrue((ROOT / "zula-selected-logo.png").is_file())
    def test_no_external_scripts(self):
        for script in self.page.scripts:
            src = script.get("src", "")
            self.assertFalse(src.startswith(("http:", "https:", "//")))
            if src: self.assertTrue((ROOT / src.split("?")[0].lstrip("/")).is_file())
    def test_required_site_files(self):
        for p in ("index.html", "styles.css", "script.js", "zula-selected-logo.png", "404.html", "robots.txt", "sitemap.xml", "_headers"):
            self.assertTrue((ROOT / p).is_file(), p)
    def test_domain_consistency(self):
        domain = "https://zulaenterprise.com/"
        self.assertIn('rel="canonical" href="' + domain, self.html)
        sitemap = ET.parse(ROOT / "sitemap.xml")
        self.assertIn(domain, [e.text for e in sitemap.iter() if e.tag.endswith("loc")])
        self.assertIn(domain + "sitemap.xml", (ROOT / "robots.txt").read_text())
    def test_navigation_toggle_accessible(self):
        self.assertIn('aria-controls="nav"', self.html)
        self.assertIn('aria-expanded="false"', self.html)
        self.assertTrue(self.page.buttons)
    def test_security_headers(self):
        h = (ROOT / "_headers").read_text()
        for header in ("Content-Security-Policy:", "X-Content-Type-Options:", "Referrer-Policy:", "Permissions-Policy:"):
            self.assertIn(header, h)
    def test_mobile_footer_rule(self):
        self.assertIn("footer .bottom{flex-direction:column}", self.css)
        self.assertNotIn(".footer .bottom{flex-direction:column}", self.css)
    def test_reduced_motion(self):
        self.assertIn("prefers-reduced-motion:reduce", self.css)

PAGES = {"index.html": "/", "about.html": "/about", "what-we-do.html": "/what-we-do", "import-export.html": "/import-export",
         "product-sourcing.html": "/product-sourcing", "trade-partnerships.html": "/trade-partnerships", "why-us.html": "/why-us", "contact.html": "/contact", "jobs.html": "/jobs",
         "operations.html": "/operations", "news.html": "/news", "gallery.html": "/gallery", "publications.html": "/publications",
         "faqs.html": "/faqs", "links.html": "/links", "site-map.html": "/site-map"}

class MultiPageTests(unittest.TestCase):
    def test_pages_exist_with_canonical_and_sitemap_entry(self):
        locs = [e.text for e in ET.parse(ROOT / "sitemap.xml").iter() if e.tag.endswith("loc")]
        for name, path in PAGES.items():
            html = (ROOT / name).read_text(encoding="utf-8")
            url = "https://zulaenterprise.com" + path
            self.assertIn(f'rel="canonical" href="{url}"', html, name)
            self.assertIn(url, locs, name)
    def test_internal_links_resolve(self):
        for name in list(PAGES) + ["404.html"]:
            page = Elements(); page.feed((ROOT / name).read_text(encoding="utf-8"))
            for href in page.hrefs:
                if href.startswith("/") and not href.startswith("//"):
                    target = href.split("#")[0].split("?")[0].strip("/") or "index"
                    self.assertTrue((ROOT / (target + ".html")).is_file() or (ROOT / target).is_file(), f"{name}: {href}")
    def test_placeholders_are_never_links(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn('href="tel:+2519XX', html)
            self.assertNotRegex(html, r'href="mailto:[^"]*\[')


class PublicContentGovernanceTests(unittest.TestCase):
    def test_no_public_placeholders_or_internal_roadmap(self):
        banned = ("data-todo=", "info@[domain-to-confirm]", "+251 9XX", "[Woreda", "[telegram-to-confirm]", "STRATEGIC OPPORTUNITY", "Mining &amp; resources", "Construction &amp; real estate", "Profits from trade fund")
        for filename in PAGES:
            html = (ROOT / filename).read_text(encoding="utf-8")
            for token in banned:
                self.assertNotIn(token, html, filename + ": " + token)
    def test_brand_stays(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for token in ("Zeal", "Unity", "Loyalty", "Abundance", "Trade • Invest • Grow.", "zula-selected-logo-108.png"):
            self.assertIn(token, html)

class HierarchyTests(unittest.TestCase):
    """Navigation mirrors the reference structure: Home, About Us, What We Do (dropdown), Why Us?, Contact Us."""
    def test_primary_navigation_order(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            nav = re.search(r'<nav id="nav".*?</nav>', html, re.S).group(0)
            labels = [re.sub(r"<[^>]+>|▾", "", m).strip() for m in re.findall(r'<a [^>]*>(.*?)</a>', nav)]
            self.assertEqual(labels, ["Home", "Envisions", "Vision", "Mission", "Values", "Strategic Pillars", "Strategic Objectives", "About Us", "What We Do", "Import &amp; Export", "Product Sourcing", "Trade Partnerships", "Operations", "Why Us?", "News", "Gallery", "ZULA Help Desk"], name)
    def test_old_trade_url_redirects(self):
        r = (ROOT / "_redirects").read_text()
        for line in ("/trade /what-we-do 301", "/solutions /what-we-do 301", "/sourcing /product-sourcing 301", "/business-partnerships /trade-partnerships 301"):
            self.assertIn(line, r)

class SourcingMarketTests(unittest.TestCase):
    def test_china_described_only_as_potential_sourcing_market(self):
        # Detailed sourcing pages identify China only as a prospective market.
        for name, qualification in (("import-export.html", "possible opportunities in China"),
                                    ("product-sourcing.html", "potential relationships in China")):
            self.assertIn(qualification, (ROOT / name).read_text(encoding="utf-8"), name)
        for name in ("import-export.html", "product-sourcing.html", "what-we-do.html"):
            self.assertNotIn("We currently source from China", (ROOT / name).read_text(encoding="utf-8"), name)

class PublishBoundaryTests(unittest.TestCase):
    def test_only_site_files_are_published(self):
        published = {p.name for p in ROOT.rglob("*") if p.is_file()}
        for internal in ("README.md", "test_site.py", "validate.yml", ".gitignore"):
            self.assertNotIn(internal, published)
        self.assertFalse(any(n.endswith(".pyc") for n in published))

class HomeTabsTests(unittest.TestCase):
    def test_home_dropdown_targets_exist_on_home(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for anchor in ("vision", "mission", "values"):
            self.assertIn(f'id="{anchor}"', html)
            self.assertIn(f'href="/#{anchor}"', html)

class OpenItemsTests(unittest.TestCase):
    def test_home_has_no_duplicate_commitments_block(self):
        self.assertNotIn('id="strategy"', (ROOT / "index.html").read_text(encoding="utf-8"))
    def test_home_description_matches_trade_focus(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        desc = re.search(r'<meta name="description" content="([^"]+)"', html).group(1)
        self.assertNotIn("investment", desc)
        self.assertIn("China", desc)
    def test_old_service_urls_not_linked(self):
        for name in list(PAGES) + ["404.html"]:
            html = (ROOT / name).read_text(encoding="utf-8")
            for old in ('href="/solutions"', 'href="/sourcing"', 'href="/business-partnerships"'):
                self.assertNotIn(old, html, name)

class TermsOfReferenceTests(unittest.TestCase):
    def test_envisions_targets_exist_on_home(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for anchor in ("vision", "mission", "values", "strategic-pillars", "strategic-objectives"):
            self.assertIn(f'id="{anchor}"', html, anchor)
    def test_unverified_licences_and_partner_models_are_withheld(self):
        html = (ROOT / "operations.html").read_text(encoding="utf-8")
        self.assertIn("after the relevant certificates and current licence status have been verified", html)
        self.assertNotIn('id="benefit-sharing"', html)
        for token in ("ICT hardware", "Electrical equipment", "Telecom services",
                      "Stationery and paper", "Finishing and water works", "Commission and brokerage",
                      "Beans and cereals export", "Other trade and consulting"):
            self.assertNotIn(token, html)
        self.assertNotIn("khat", html.lower())

    def test_unverified_claims_do_not_leak_to_public_pages_or_help_desk(self):
        forbidden = ("trusted international suppliers", "what we are licensed to do",
                     "our licensed import areas", "business areas we are licensed for",
                     "commission model", "profit-sharing model", "joint venture model",
                     "we work with partners through commission", "/operations#benefit-sharing")
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8").lower()
            for claim in forbidden:
                self.assertNotIn(claim, html, name)
        chat = (ROOT.parent / "functions" / "api" / "chat.js").read_text(encoding="utf-8")
        self.assertNotIn("including ICT hardware", chat)
        self.assertNotIn("includes commission, profit sharing", chat)
        self.assertNotIn("/operations#benefit-sharing", chat)
        self.assertIn("after the relevant certificates and current licence status have been verified", chat)
    def test_unverifiable_claims_absent(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8").lower()
            for claim in ("24/7 support", "top players", "regionally recognized", "false positiv", "outstanding record"):
                self.assertNotIn(claim, html, name)
    def test_cms_content_files_are_valid(self):
        import json
        for kind in ("news", "gallery", "publications"):
            data = json.loads((ROOT / "content" / f"{kind}.json").read_text())
            self.assertIsInstance(data.get("items"), list)
            self.assertIn(f'data-content="{kind}"', (ROOT / f"{kind}.html").read_text(encoding="utf-8"))
    def test_admin_is_noindexed_and_has_its_own_csp(self):
        h = (ROOT / "_headers").read_text()
        self.assertIn("/admin/*", h)
        self.assertIn("! Content-Security-Policy", h)
        self.assertIn("Disallow: /admin/", (ROOT / "robots.txt").read_text())
        self.assertIn("auth_endpoint: api/auth", (ROOT / "admin" / "config.yml").read_text())
    def test_oauth_functions_present(self):
        fn = ROOT.parent / "functions" / "api"
        self.assertTrue((fn / "auth.js").is_file() and (fn / "callback.js").is_file())

class TorQuickEditsTests(unittest.TestCase):
    def test_tor_menu_order_comes_first(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        nav = re.search(r'<nav id="nav".*?</nav>', html, re.S).group(0)
        nav = re.sub(r'<div class="dropdown-menu">.*?</div>', "", nav, flags=re.S)
        top = [re.sub(r"<[^>]+>|▾", "", m).strip() for m in re.findall(r"<a [^>]*>.*?</a>", nav)]
        self.assertEqual(top[:7], ["Home", "Envisions", "About Us", "What We Do", "Operations", "Why Us?", "News"])
    def test_welcome_overview_and_contact_fields(self):
        self.assertIn('id="welcome"', (ROOT / "index.html").read_text(encoding="utf-8"))
        about = (ROOT / "about.html").read_text(encoding="utf-8")
        for anchor in ("company-overview", "corporate-identity", "values"):
            self.assertIn(f'id="{anchor}"', about)
        self.assertIn('href="/what-we-do"', about)
        contact = (ROOT / "contact.html").read_text(encoding="utf-8")
        for field in ("Location", "Email", "Phone", "Fax", "P.O. Box", "Branch offices"):
            self.assertIn(f"<h3>{field}</h3>", contact)

class CopyPolishTests(unittest.TestCase):
    def test_contact_disclaimer_not_repeated_sitewide(self):
        pages = [n for n in PAGES if n != "contact.html"]
        hits = [n for n in pages if "published after verification" in (ROOT / n).read_text(encoding="utf-8")]
        self.assertEqual(hits, [])
    def test_service_pages_point_to_operating_approach(self):
        for name in ("import-export.html", "product-sourcing.html", "trade-partnerships.html"):
            html = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn('href="/operations">operating approach</a>', html, name)
            self.assertNotIn("No public catalogue", html, name)
    def test_keyword_titles(self):
        self.assertIn("<title>Import and Export in Ethiopia | ZULA</title>", (ROOT / "import-export.html").read_text(encoding="utf-8"))
        self.assertIn("Product Sourcing in Ethiopia", (ROOT / "index.html").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()


class FoundationPresentationTests(unittest.TestCase):
    def test_compact_homepage_foundation(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="foundation"', html)
        self.assertIn('id="values"', html)
        self.assertIn("Vision, mission &amp; values.", html)
        self.assertIn("To become one of Africa’s leading Ethiopia rooted holding companies, connecting markets through responsible trade and sustainable investment.", html)
        self.assertIn("To connect Ethiopian buyers with quality products and sourcing opportunities through import and export, practical technology and collaboration, creating sustainable value for customers and partners.", html)
        self.assertNotIn("OUR MOTTO", html)
        for name in ("Zeal", "Unity", "Loyalty", "Abundance"):
            self.assertIn(name, html)
        about = (ROOT / "about.html").read_text(encoding="utf-8")
        for wording in ("Our name reflects four principles that guide how we work.", "Energy and commitment in pursuit of meaningful goals.", "Collaboration and shared progress.", "Trust and dependable relationships.", "Creating opportunities for enduring prosperity."):
            self.assertIn(wording, html)
            self.assertIn(wording, about)
    def test_foundation_links_share_the_content_container(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        section = re.search(r'<section id="foundation"[^>]*>.*?</section>', html, re.S).group(0)
        # The links must be inside the outer container but outside the values panel.
        depth = 0
        link_depth = None
        for tag in re.findall(r'</?div\b[^>]*>|<p class="foundation-more">', section):
            if tag == '<p class="foundation-more">':
                link_depth = depth
            else:
                depth += -1 if tag.startswith("</") else 1
                self.assertGreaterEqual(depth, 0)
        self.assertEqual(link_depth, 1)
        self.assertEqual(depth, 0)
        self.assertIn('href="/about#corporate-identity"', section)
        self.assertIn('href="/about#values"', section)
    def test_about_contains_fuller_foundation(self):
        html = (ROOT / "about.html").read_text(encoding="utf-8")
        self.assertIn('id="corporate-identity"', html)
        self.assertIn('class="section dark about-values"', html)
        self.assertIn('foundation-detail', html)
    def test_responsive_layout(self):
        css = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn('.foundation-cards{display:grid;grid-template-columns:repeat(2', css)
        self.assertIn('.foundation-cards{grid-template-columns:1fr}', css)

class WhatWeDoCopyTests(unittest.TestCase):
    def test_customer_facing_labels_consistent(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn(">What We Do <span", html, name)
            self.assertIn(">Product Sourcing</a>", html, name)
            self.assertIn(">Trade Partnerships</a>", html, name)
            self.assertNotIn("We currently source from China", html, name)
    def test_existing_urls_are_preserved(self):
        for path in ("/what-we-do", "/product-sourcing", "/trade-partnerships"):
            self.assertIn(path, (ROOT / "index.html").read_text(encoding="utf-8"))


class DropdownRenderingTests(unittest.TestCase):
    def test_nav_stylesheet_version_is_consistent(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn('/styles.css?v=20261226avatar5', html) if name != 'contact.html' else self.assertIn('/styles.css?v=20261226avatar5', html)
    def test_dropdown_is_scoped_and_responsive(self):
        css = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn(".header #nav>.dropdown>.dropdown-menu{", css)
        self.assertIn("display:none;position:absolute", css)
        self.assertIn("@media(max-width:1100px)", css)
        self.assertIn(".header #nav.open{display:flex}", css)
        self.assertIn("display:flex;position:static;width:100%", css)
    def test_dropdown_uses_three_distinct_links(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn('class="dropdown-menu"', html)
            for path in ("/import-export", "/product-sourcing", "/trade-partnerships"):
                self.assertIn('href="' + path + '"', html)


class BrandWordmarkTests(unittest.TestCase):
    def test_visible_brand_omits_plc(self):
        for page in ROOT.glob("*.html"):
            html = page.read_text(encoding="utf-8")
            self.assertNotIn("<small>CAPITAL AND TRADING PLC</small>", html, page.name)
            self.assertIn("<small>CAPITAL AND TRADING</small>", html, page.name)


class ContactPlaceholdersTests(unittest.TestCase):
    def test_contact_shows_business_email_and_pending_fields(self):
        html = (ROOT / "contact.html").read_text(encoding="utf-8")
        for field in ("Location", "Phone", "Fax", "P.O. Box", "Branch offices"):
            self.assertIn(f"<h3>{field}</h3><p>Coming Soon</p>", html)
        self.assertIn('href="mailto:info@zulaenterprise.com"', html)
        self.assertIn('href="mailto:info@zulaenterprise.com?subject=ZULA%20Quotation%20Request"', html)
        self.assertIn('<form class="contact-form"', html)
        for field in ("contact-name", "contact-email", "contact-message"):
            self.assertIn(f'id="{field}"', html)
        self.assertIn('type="submit" class="contact-form-submit" disabled', html)
        self.assertIn("Online delivery is unavailable until configured. You can use the email link above.", html)
        self.assertNotIn('href="tel:', html)
    def test_contact_layout_is_responsive(self):
        css = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn(".contact-layout{display:grid", css)
        self.assertIn(".contact-layout{grid-template-columns:1fr", css)

class ContactFormReadabilityTests(unittest.TestCase):
    def test_form_has_real_labels_and_no_live_submission(self):
        html = (ROOT / "contact.html").read_text(encoding="utf-8")
        for name in ("name", "email", "message"):
            self.assertIn(f'for="contact-{name}"', html)
        self.assertIn('type="email"', html)
        self.assertIn('autocomplete="name"', html)
        self.assertNotIn('action="https:', html)
        self.assertIn('disabled aria-describedby="contact-submit-status"', html)
    def test_high_contrast_responsive_fields(self):
        css = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn('.contact-form-field input,.contact-form-field textarea{', css)
        self.assertIn('min-height:56px', css)
        self.assertIn('border:2px solid #9aa9bc', css)
        self.assertIn('.contact-form-submit:disabled', css)

class ContactSocialIconsTests(unittest.TestCase):
    def test_social_icons_are_present_but_not_fake_links(self):
        html = (ROOT / "contact.html").read_text(encoding="utf-8")
        self.assertIn('class="contact-social-icons"', html)
        for channel in ("Facebook", "X", "Instagram", "YouTube", "LinkedIn"):
            self.assertIn(f'role="img" aria-label="{channel}"', html)
        self.assertEqual(html.count('class="social-icon"'), 5)
        self.assertIn('Official social media profiles — Coming Soon', html)
        self.assertNotIn('class="social-icon" href=', html)
