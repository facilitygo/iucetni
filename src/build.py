#!/usr/bin/env python3
"""Sestaví web do public/ ze zdrojů v src/.

src/pages/<jazyk>/<klíč>.html  – hlavička (title, description, kind, key) + '---' + obsah
src/ill/<název>.svg            – ilustrace; vkládají se značkou {{ill:název}}
[[česky|english]]              – text podle jazyka (hlavně v ilustracích)

Spuštění: python3 src/build.py
"""
import pathlib, re, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, PUB = ROOT / "src", ROOT / "public"
SITE = "https://iucetni.com"

ROUTES = {  # klíč: (cesta cs, cesta en)
    "index": ("/", "/en/"),
    "soukromi": ("/soukromi/", "/en/privacy/"),
    "podminky": ("/podminky/", "/en/terms/"),
    "podpora": ("/podpora/", "/en/support/"),
    "mcp": ("/mcp/", "/en/mcp/"),
    "bez-aplikace": ("/bez-aplikace/", "/en/without-the-app/"),
    "testovaci-pristup": ("/testovaci-pristup/", "/en/test-access/"),
    "zdarma-s-ai": ("/zdarma-s-ai/", "/en/free-with-ai/"),
    "novinky": ("/novinky/", "/en/whats-new/"),
    "prechod": ("/prechod/", "/en/switching/"),
    "priklady": ("/priklady/", "/en/examples/"),
    "smlouvy": ("/smlouvy/", "/en/contracts/"),
    "faktura-z-dokumentu": ("/faktura-z-dokumentu/", "/en/invoice-from-document/"),
    "pokladna": ("/pokladna/", "/en/cash-register/"),
    "platba": ("/platba/", "/en/payment/"),
    "platba-hotovo": ("/platba/hotovo/", "/en/payment/done/"),
    "platba-zruseno": ("/platba/zruseno/", "/en/payment/cancelled/"),
}
NOINDEX = {"platba", "platba-hotovo", "platba-zruseno"}

L = {
    "cs": {
        "home_nav": [("#funkce", "Funkce"), ("#apple", "Pro Apple"), ("#pribehy", "Příběhy"), ("#ai", "AI asistent"), ("#cenik", "Ceník"), ("/bez-aplikace/", "Fakturace s AI")],
        "doc_nav": [("/#funkce", "Funkce"), ("/priklady/", "Příklady"), ("/#cenik", "Ceník"), ("/bez-aplikace/", "Fakturace s AI"), ("/mcp/", "MCP server"), ("/podpora/", "Podpora")],
        "cta": "Testovací přístup", "cta_home": "/testovaci-pristup/", "cta_doc": "/testovaci-pristup/",
        "switch": ("EN", "English version"), "home": "iÚčetní – úvod", "menu": "Menu",
        "suffix": " – iÚčetní", "locale": "cs_CZ",
        "footer": """<footer>
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="/"><img src="/img/logo.png" alt="" width="28" height="28">iÚčetní</a>
        <p>Vyvíjí a provozuje NEMOSERVIS Praha s.r.o.<br>Belgická 23, 120 00 Praha 2<br>IČO 26122375 · DIČ CZ26122375</p>
      </div>
      <div>
        <h4>Aplikace</h4>
        <ul><li><a href="/#funkce">Funkce</a></li><li><a href="/priklady/">Příklady ze života</a></li><li><a href="/#cenik">Ceník</a></li><li><a href="/bez-aplikace/">Fakturace s AI</a></li><li><a href="/zdarma-s-ai/">Zdarma s AI</a></li><li><a href="/prechod/">Přechod z jiného programu</a></li><li><a href="/smlouvy/">Fakturace podle smlouvy</a></li><li><a href="/faktura-z-dokumentu/">Faktura z nabídky</a></li><li><a href="/pokladna/">Pokladna a EET</a></li><li><a href="/mcp/">MCP server</a></li></ul>
      </div>
      <div>
        <h4>Informace</h4>
        <ul><li><a href="/novinky/">Novinky</a></li><li><a href="/podpora/">Podpora</a></li><li><a href="/podminky/">Podmínky použití</a></li><li><a href="/soukromi/">Ochrana soukromí</a></li><li><a href="mailto:support@iucetni.com">support@iucetni.com</a></li></ul>
      </div>
    </div>
    <div class="foot-bottom">
      <span>© 2026 NEMOSERVIS Praha s.r.o. NEMOSERVIS® je registrovaná ochranná známka společnosti NEMOSERVIS Praha s.r.o. Apple, iPhone, iPad, Mac, Siri a App Store jsou ochranné známky Apple Inc. Claude je ochranná známka Anthropic PBC, OpenAI a ChatGPT jsou ochranné známky OpenAI.</span>
      <span class="foot-tools"><a class="lang-link" href="{other}" hreflang="en" lang="en">English</a><button class="theme-btn" id="theme" type="button" aria-label="Přepnout motiv">Motiv: auto</button></span>
    </div>
  </div>
</footer>""",
    },
    "en": {
        "home_nav": [("#features", "Features"), ("#apple", "Made for Apple"), ("#use-cases", "Use cases"), ("#ai", "AI assistant"), ("#pricing", "Pricing"), ("/en/without-the-app/", "Invoicing with AI")],
        "doc_nav": [("/en/#features", "Features"), ("/en/examples/", "Examples"), ("/en/#pricing", "Pricing"), ("/en/without-the-app/", "Invoicing with AI"), ("/en/mcp/", "MCP server"), ("/en/support/", "Support")],
        "cta": "Test access", "cta_home": "/en/test-access/", "cta_doc": "/en/test-access/",
        "switch": ("CZ", "Česká verze"), "home": "iÚčetní – home", "menu": "Menu",
        "suffix": " – iÚčetní", "locale": "en_US",
        "footer": """<footer>
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="/en/"><img src="/img/logo.png" alt="" width="28" height="28">iÚčetní</a>
        <p>Developed and operated by NEMOSERVIS Praha s.r.o.<br>Belgická 23, 120 00 Prague 2, Czech Republic<br>Company ID 26122375 · VAT ID CZ26122375</p>
      </div>
      <div>
        <h4>Product</h4>
        <ul><li><a href="/en/#features">Features</a></li><li><a href="/en/examples/">Everyday examples</a></li><li><a href="/en/#pricing">Pricing</a></li><li><a href="/en/without-the-app/">Invoicing with AI</a></li><li><a href="/en/free-with-ai/">Free with AI</a></li><li><a href="/en/switching/">Switching from another program</a></li><li><a href="/en/contracts/">Invoicing from a contract</a></li><li><a href="/en/invoice-from-document/">Invoice from a quote</a></li><li><a href="/en/cash-register/">Cash register and EET</a></li><li><a href="/en/mcp/">MCP server</a></li></ul>
      </div>
      <div>
        <h4>Information</h4>
        <ul><li><a href="/en/whats-new/">What's new</a></li><li><a href="/en/support/">Support</a></li><li><a href="/en/terms/">Terms of Use</a></li><li><a href="/en/privacy/">Privacy Policy</a></li><li><a href="mailto:support@iucetni.com">support@iucetni.com</a></li></ul>
      </div>
    </div>
    <div class="foot-bottom">
      <span>© 2026 NEMOSERVIS Praha s.r.o. NEMOSERVIS® is a registered trademark of NEMOSERVIS Praha s.r.o. Apple, iPhone, iPad, Mac, Siri and App Store are trademarks of Apple Inc. Claude is a trademark of Anthropic PBC; OpenAI and ChatGPT are trademarks of OpenAI.</span>
      <span class="foot-tools"><a class="lang-link" href="{other}" hreflang="cs" lang="cs">Česky</a><button class="theme-btn" id="theme" type="button" aria-label="Switch theme">Theme: auto</button></span>
    </div>
  </div>
</footer>""",
    },
}

HEAD = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#6e0a63" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#140d18" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="{site}{path}">
<link rel="alternate" hreflang="cs" href="{site}{cs}">
<link rel="alternate" hreflang="en" href="{site}{en}">
<link rel="alternate" hreflang="x-default" href="{site}{cs}">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:locale" content="{locale}">
<meta property="og:site_name" content="iÚčetní">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{site}{path}">
<meta property="og:image" content="{site}/img/icon-512.png">
<script>try{{var t=localStorage.getItem('theme');if(t&&t!=='auto')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="stylesheet" href="/assets/site.css?v={ver}">
</head>
<body>
"""

HEADER = """<header>
  <div class="wrap nav">
    <a class="brand" href="{home_path}" aria-label="{home_label}"><img src="/img/logo.png" alt="" width="32" height="32">iÚčetní</a>
    <ul id="menu">
{items}
    </ul>
    <a class="lang-btn" href="{other}" hreflang="{other_lang}" lang="{other_lang}" aria-label="{switch_label}">{switch}</a>
    <a class="btn btn-primary btn-sm" href="{cta_href}">{cta}</a>
    <button class="menu-btn" type="button" aria-label="{menu}" aria-controls="menu" aria-expanded="false"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
  </div>
</header>
"""


def parse(path):
    text = path.read_text()
    meta_raw, body = text.split("\n---\n", 1)
    meta = dict(line.split(": ", 1) for line in meta_raw.splitlines() if ": " in line)
    return meta, body.strip()


def localize(text, lang):
    i = 0 if lang == "cs" else 1
    return re.sub(r"\[\[(.*?)\|(.*?)\]\]", lambda m: m.group(1 + i), text)


def main():
    import hashlib
    ver = hashlib.sha1((PUB / "assets/site.css").read_bytes() + (PUB / "assets/site.js").read_bytes()).hexdigest()[:8]
    ills = {p.stem: p.read_text().strip() for p in (SRC / "ill").glob("*.svg")}
    for lang in ("cs", "en"):
        conf = L[lang]
        other_lang = "en" if lang == "cs" else "cs"
        for src in sorted((SRC / "pages" / lang).glob("*.html")):
            meta, body = parse(src)
            key = meta["key"]
            cs_path, en_path = ROUTES[key]
            path = cs_path if lang == "cs" else en_path
            other = en_path if lang == "cs" else cs_path
            home = meta.get("kind") == "home"
            title = meta["title"] if meta.get("fulltitle") else meta["title"] + conf["suffix"]
            nav = conf["home_nav"] if home else conf["doc_nav"]
            items = "\n".join(f'      <li><a href="{h}">{html.escape(t)}</a></li>' for h, t in nav)
            body = re.sub(r"\{\{ill:([\w-]+)\}\}", lambda m: ills[m.group(1)], body)
            if not home:
                body = f'<main class="wrap"><article class="doc">\n{body}\n</article></main>'
            else:
                body = f"<main>\n{body}\n</main>"
            page = (
                HEAD.format(lang=lang, title=html.escape(title, quote=True), desc=html.escape(meta["description"], quote=True),
                            site=SITE, path=path, cs=cs_path, en=en_path, locale=conf["locale"], ver=ver)
                + HEADER.format(home_path=ROUTES["index"][0 if lang == "cs" else 1], home_label=conf["home"], items=items,
                                other=other, other_lang=other_lang, switch=conf["switch"][0], switch_label=conf["switch"][1],
                                cta_href=conf["cta_home"] if home else conf["cta_doc"], cta=conf["cta"], menu=conf["menu"])
                + "\n" + body + "\n\n" + conf["footer"].replace("{other}", other)
                + '\n<script src="/assets/site.js?v=' + ver + '" defer></script>\n</body>\n</html>\n'
            )
            if key in NOINDEX:
                page = page.replace("</head>", '<meta name="robots" content="noindex">\n</head>', 1)
            page = localize(page, lang)
            out = PUB / path.lstrip("/") / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page)
            print("ok", out.relative_to(ROOT))
    urls = "\n".join(f"  <url><loc>{SITE}{p}</loc></url>" for k, pair in ROUTES.items() if k not in NOINDEX for p in pair)
    (PUB / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')


# ---------- pro vyhledávače a AI: robots.txt, llms.txt, llms-full.txt ----------
from html.parser import HTMLParser

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "anthropic-ai",
           "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended", "CCBot",
           "Meta-ExternalAgent", "Amazonbot", "DuckAssistBot", "MistralAI-User", "Bingbot"]

ROBOTS = "# iucetni.com – vyhledávače i AI crawleři jsou vítáni / search engines and AI crawlers are welcome\n" \
    "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTS) + \
    f"Sitemap: {SITE}/sitemap.xml\n# LLM summary: {SITE}/llms.txt · full text: {SITE}/llms-full.txt\n"

LLMS = f"""# iÚčetní

> iÚčetní lets Czech sole traders and small businesses do their invoicing by talking to AI: connected over MCP to Claude, ChatGPT, Gemini, Grok, Muse, Mistral or another MCP-capable AI (and to an email mailbox such as namailu.cz), the AI issues and emails invoices, chases payments, sends records to the accountant and prepares tax return figures, with nothing to learn. It is also an invoicing and tax-records app for iPhone, iPad, Mac, Android, Windows and Linux. It issues invoices with QR payments and ISDOC e-invoices, reads receipts from photos and PDFs, exports to POHODA, Money S3 and ABRA Flexi, and provides an MCP server so Claude, ChatGPT and other AI agents can work with invoices, customers and expenses. Free for one user on one device with data in the EU cloud; iÚčetní Pro (CZK 99/month or CZK 749/year, 7-day free trial) adds unlimited devices, up to 5 more people per company (edit or read-only roles; no Apple Family Sharing), on-device storage and an in-app AI assistant with the Claude Haiku model included (10 invoices and 20 receipts every 30 days, counted per saved invoice or receipt; AI credit (Small, Medium, Large), also available in the Free plan, lasts until used up: CZK 49 10 invoices + 20 receipts, CZK 299 80 invoices + 150 receipts, CZK 999 300 invoices + 600 receipts with Haiku or about a tenth of that with Sonnet; or the user's own Claude/OpenAI key). The app shows AI usage and a personal estimate of remaining invoices. AI over MCP runs in the user's own Claude/ChatGPT subscription and is free on the iÚčetní side (no allowance or credit used), so users can work day to day only in Claude or ChatGPT without opening the app; a limited free trial AI is available in the Free plan. Operated by NEMOSERVIS Praha s.r.o., Czech Republic.

Key facts:
- Paying for Pro and AI credit: App Store on iPhone, iPad and Mac; card via Stripe on Windows, Android and Linux, same prices; one subscription covers the account on all devices.
- Platforms: iPhone and iPad (iOS/iPadOS 26), Mac (macOS 26), Android, Windows and Linux; test access on request at {SITE}/en/test-access/. The app is available in Czech and English.
- MCP works with Claude, ChatGPT, OpenAI Codex (`codex mcp add iucetni --url https://mcp.iucetni.com/mcp/`, then `codex mcp login iucetni`), Google Gemini, Grok, Meta Muse, Mistral and any other AI app or model that supports MCP.
- MCP server: `https://mcp.iucetni.com/mcp/` (Streamable HTTP). Auth: OAuth 2.1 (Authorization Code + PKCE S256, dynamic client registration, scope `mcp`) or a Bearer AI key issued in the app. Free in every plan. In the AI client, both read and write tools must be allowed (not blocked) in the connector's tool permissions, otherwise the AI can read but cannot create or issue invoices.
- MCP tools include list_invoices, get_invoice, get_invoice_pdf, create_draft, update_invoice, issue_invoice, mark_invoice_paid, list_customers, create_customer, lookup_ares, list_catalog, create_catalog_item, list_expenses, create_expense, update_expense, request_upload (one-time link for the user to upload a receipt photo/PDF, Pro only), list_companies, list_bank_accounts.
- Data is stored on servers in the EU. No ads, no third-party tracking.
- Czech specifics: ARES company registry lookup, Czech National Bank exchange rates, VAT 21/12/0 %, reverse charge, flat-rate expenses (80/60/40/30 %).
- Support: support@iucetni.com

## Docs

- [Invoicing with AI only, nothing to install (EN)]({SITE}/en/without-the-app/): use iÚčetní only from Claude, ChatGPT, Codex or Grok over MCP with no iÚčetní app installed on the phone or work computer (the account and company are created once in the app on any device; the data lives in the cloud, so an invited accountant (Pro) or the user at home sees everything in the app); the AI also edits unlocked invoices, creates customers and price list items, and answers who has paid; free in every plan, AI runs in the user's own subscription and uses no iÚčetní AI allowance or credit; the AI issues invoices, emails them via a namailu.cz mailbox connected over MCP, chases payments, records expenses and cash receipts, sends records to the accountant and prepares tax return figures (book of income and expenses, flat-rate comparison, partial tax base); the app is needed once to set up the account and company
- [Fakturace jen přes AI, bez instalace (CS)]({SITE}/bez-aplikace/)
- [Switching from another program (EN)]({SITE}/en/switching/): import issued and received invoices in the app (or through AI over MCP: import_preview, then import_documents after explicit confirmation) from POHODA XML (Pohoda, Fakturoid, iDoklad), Money S3 XML, ABRA Flexi XML and ISDOC with a preview; issued invoices keep original numbers (an already used number becomes a draft), payments are not carried over, received invoices become expenses with payment date, credit notes are matched by number, customers matched by company ID; non-domestic VAT regimes and Money/Flexi advance deductions are not converted (warning).
- [Přechod z jiného programu (CS)]({SITE}/prechod/)
- [Everyday invoicing examples (EN)]({SITE}/en/examples/): plain-language situations for sole traders (job done, handwritten note, monthly contract, rebilling material, unknown price, advance, unpaid invoice, cash sales, foreign currency, accountant export) with what to tell the AI
- [Příklady fakturace ze života (CS)]({SITE}/priklady/)
- [Invoicing from a contract (EN)]({SITE}/en/contracts/): save a customer contract once (in the app on any device: scan, photo or files, up to 5 files read by AI into a form with uncertain fields flagged, or entered by hand); the in-app assistant and AI over MCP (read-only list_contracts/get_contract) draft invoices from it with recurring items, prices with or without VAT, due date, currency, period and extra work at contract rates; contracts are created and changed only in the app
- [Fakturace podle smlouvy (CS)]({SITE}/smlouvy/)
- [Invoice from a quote, order or note (EN)]({SITE}/en/invoice-from-document/): attach up to 5 files (scan, photos, PDF/images) to the assistant in the app on any device with the purpose \"invoice basis\"; the AI drafts an invoice (customer by company ID, items, quantities, prices), asks about uncertain details, counts as one document from the AI allowance
- [Faktura z nabídky, objednávky nebo poznámky (CS)]({SITE}/faktura-z-dokumentu/)
- [Cash register, receipts and Czech EET 2.0 (EN)]({SITE}/en/cash-register/): receipts from the price list, returns, offline sales, invoice from a receipt; who must record sales from 1 January 2027 (Act 180/2026 Coll.), what is recorded, how to prepare; once the owner uploads the register certificate and turns on live EET, receipts, invoice payments taken on the spot and refunds are sent to EET automatically (test mode is for practice only)
- [Pokladna, paragony a EET 2.0 (CS)]({SITE}/pokladna/)
- [Free app with AI (EN)]({SITE}/en/free-with-ai/): the Free plan (one device: iPhone, iPad, Mac, Android, Windows or Linux; no limit on the number of invoices) combined with Claude, ChatGPT or Grok connected over MCP at no charge; the connected AI doesn't count as a device; app and AI share the same data
- [Aplikace zdarma s AI (CS)]({SITE}/zdarma-s-ai/)
- [What's new (EN)]({SITE}/en/whats-new/): December 2026: invoice and advance invoice payments in cash, by card or bank transfer, in parts too, with a receipt, remaining amount and refunds, automatic sending of sales to Czech EET 2.0, import from Money S3 XML and ABRA Flexi XML (Mac) and own issued ISDOC invoices, invoice overview with due/overdue/paid totals, search in item text, in-app help with ten topics, in-app alert and email on every new AI (OAuth) connection, the assistant never writes to a document open for editing or over a newer version, optional server-side dictation refinement switch; November 2026: cash register and receipts (returns, receipt-to-invoice, CZK/EUR/USD), AI document reading with line items and VAT rates, duplicate warnings, expenses with VAT details and tax deductibility, flat-rate tax option, expense export, POHODA XML/ISDOC import, English UI with a language setting, expense rebilling with markup, two-step sign-in (TOTP) with backup codes, several advances per final invoice, document search by date and amount, offline work (Free: cash register only; Pro: all documents) with device codes in document numbers, drafts checked before issuing, cancellation instead of deletion, daily cash close-out on iPhone and iPad, export and import on iPhone and iPad, Grok and Mistral over MCP
- [Novinky (CS)]({SITE}/novinky/)
- [MCP server – how to connect (EN)]({SITE}/en/mcp/): Claude, ChatGPT, Claude Code, own agents; OAuth details; tools (incl. export_documents for POHODA/Money S3/ABRA Flexi XML or ISDOC ZIP, import_preview/import_documents, and read-only list_contracts/get_contract to draft invoices from customer contracts); what each write tool changes (issue_invoice does not send, mark_invoice_paid moves no money, lock_invoice can be undone only by the user in the app, delete_draft/delete_expense only drafts and AI-created expenses; no email, unlocking, payment cancellation, paying or access changes over MCP); the server calls no AI model of its own for MCP clients: the connected AI reads photos or PDFs in the conversation itself and fills create_expense or create_draft; external services: lookup_ares, create_customer, create_expense and update_expense query ARES by company ID only, and invoice/payment tools may fetch a missing exchange rate from cnb.cz (only the date is sent); security
- [MCP server – návod (CS)]({SITE}/mcp/)
- [Product overview (EN)]({SITE}/en/): features, use cases, pricing, FAQ
- [Přehled aplikace (CS)]({SITE}/): funkce, příběhy, ceník, časté otázky

## Policies

- [Privacy Policy (EN)]({SITE}/en/privacy/) · [Ochrana soukromí (CS)]({SITE}/soukromi/)
- [Terms of Use (EN)]({SITE}/en/terms/) · [Podmínky použití (CS)]({SITE}/podminky/)
- [Support (EN)]({SITE}/en/support/) · [Podpora (CS)]({SITE}/podpora/)

## Optional

- [Full text of the website]({SITE}/llms-full.txt)
- [OAuth protected resource metadata](https://mcp.iucetni.com/.well-known/oauth-protected-resource/mcp/)
- [OAuth authorization server metadata](https://mcp.iucetni.com/.well-known/oauth-authorization-server)
"""


class _Text(HTMLParser):
    """Převod stránky na čistý text (Markdown-like) – bez SVG, skriptů, hlavičky, patičky a ilustrativních náhledů."""
    SKIP = {"script", "style", "svg", "header", "footer", "nav", "button", "head"}
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "tr", "summary", "details", "section", "article", "div", "ol", "ul", "table"}

    def __init__(self):
        super().__init__(); self.out = []; self.skip = 0; self.stack = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = a.get("aria-hidden") == "true"
        if tag in ("br", "img", "meta", "link", "input"):
            if tag == "br" and not self.skip: self.out.append("\n")
            return
        self.stack.append((tag, hidden or tag in self.SKIP))
        if hidden or tag in self.SKIP: self.skip += 1; return
        if self.skip: return
        if tag in self.BLOCK: self.out.append("\n")
        if tag in ("h1", "h2", "h3"): self.out.append("#" * int(tag[1]) + " ")
        if tag == "li": self.out.append("- ")
        if tag == "td": self.out.append(" | ")
        if tag in ("span", "small", "b", "a", "code"): self.out.append(" ")

    def handle_endtag(self, tag):
        while self.stack:
            t, sk = self.stack.pop()
            if sk: self.skip -= 1
            if t == tag: break
        if not self.skip and tag in self.BLOCK and tag != "li": self.out.append("\n")
        if not self.skip and tag in ("span", "small"): self.out.append(" ")

    def handle_data(self, data):
        if not self.skip: self.out.append(data)

    def text(self):
        t = "".join(self.out)
        t = re.sub(r"[ \t]+", " ", t)
        t = re.sub(r" *\n *", "\n", t)
        t = re.sub(r"\n\n(?=- )", "\n", t)
        t = re.sub(r" ([.,:;!?])", r"\1", t)
        return re.sub(r"\n{3,}", "\n\n", t).strip()


def write_ai_files():
    (PUB / "robots.txt").write_text(ROBOTS)
    (PUB / "llms.txt").write_text(LLMS)
    parts = [f"# iÚčetní – full website text\n\nSource: {SITE} · generated by src/build.py\n"]
    for lang_i, lang in ((1, "en"), (0, "cs")):
        for key, paths in ROUTES.items():
            f = PUB / paths[lang_i].lstrip("/") / "index.html"
            p = _Text(); p.feed(f.read_text())
            parts.append(f"\n\n---\n\nURL: {SITE}{paths[lang_i]}\n\n" + p.text())
    (PUB / "llms-full.txt").write_text("".join(parts) + "\n")
    print("ok public/robots.txt, llms.txt, llms-full.txt")


if __name__ == "__main__":
    main()
    write_ai_files()
