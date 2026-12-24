import os, re
from pathlib import Path
from urllib.parse import quote
from fasthtml.common import *
from openpyxl import load_workbook
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

EMAIL = os.environ.get("CONTACT_EMAIL", "").strip()
# WhatsApp number for inquiries: country code + number, digits only (India example: "919876543210").
# You can also set it as an environment variable called WHATSAPP_NUMBER instead of editing this line.
WHATSAPP = re.sub(r"\D", "", os.environ.get("WHATSAPP_NUMBER", "") or "")
FONTS = "https://api.fontshare.com/v2/css?f[]=clash-grotesk@500&f[]=satoshi@400,500,700&display=swap"
CATALOG_FILE = ROOT / "catalog" / "products.xlsx"
CATALOG_COLUMNS = (
    "Slug", "Title", "Photo filename", "Design type", "Size",
    "Year", "Price (INR)", "Available", "Description",
)

def load_artworks():
    if not CATALOG_FILE.is_file():
        raise FileNotFoundError(f"Product catalog workbook not found: {CATALOG_FILE}")

    workbook = load_workbook(CATALOG_FILE, read_only=True, data_only=True)
    try:
        sheet = workbook["Products"]
        headers = tuple(cell.value for cell in sheet[1][:len(CATALOG_COLUMNS)])
        if headers != CATALOG_COLUMNS:
            raise ValueError(
                f"{CATALOG_FILE} must have these columns in row 1: "
                f"{', '.join(CATALOG_COLUMNS)}"
            )

        products, seen_slugs = [], set()
        for row_number, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            values = row[:len(CATALOG_COLUMNS)]
            if not any(value is not None and str(value).strip() for value in values):
                continue
            if len(values) < len(CATALOG_COLUMNS) or any(value is None for value in values):
                raise ValueError(f"Complete all nine fields for the product on row {row_number} of {CATALOG_FILE}")

            slug, title, photo, design_type, size, year, price, available, description = values
            slug, photo = str(slug).strip(), str(photo).strip()
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in seen_slugs:
                raise ValueError(f"Invalid or duplicate slug on row {row_number}: {slug!r}")
            if ("/" in photo or "\\" in photo or Path(photo).name != photo
                    or Path(photo).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}):
                raise ValueError(f"Use a photo filename (JPG, PNG, or WebP) on row {row_number}")
            if not all(isinstance(value, str) and value.strip()
                       for value in (title, design_type, size, description)):
                raise ValueError(f"Title, design type, size, and description must be text on row {row_number}")
            if isinstance(year, bool) or not isinstance(year, (int, float)) or not float(year).is_integer():
                raise ValueError(f"Year must be a whole number on row {row_number}")
            if isinstance(price, bool) or not isinstance(price, (int, float)) or not float(price).is_integer() or price <= 0:
                raise ValueError(f"Price must be a positive whole number of rupees on row {row_number}")
            if isinstance(available, bool):
                is_available = available
            elif isinstance(available, str) and available.strip().lower() in {"yes", "no"}:
                is_available = available.strip().lower() == "yes"
            else:
                raise ValueError(f"Available must be Yes or No on row {row_number}")

            products.append((
                slug, title.strip(), photo, design_type.strip(), size.strip(),
                int(year), int(price), is_available, description.strip(),
            ))
            seen_slugs.add(slug)
    finally:
        workbook.close()

    if not products:
        raise ValueError(f"No products found in {CATALOG_FILE}")
    return products


ARTWORKS = load_artworks()
BY_SLUG = {a[0]: i for i, a in enumerate(ARTWORKS)}
CATALOG_SIGNATURE = (CATALOG_FILE.stat().st_mtime_ns, CATALOG_FILE.stat().st_size)

def refresh_catalog():
    global ARTWORKS, BY_SLUG, CATALOG_SIGNATURE
    stat = CATALOG_FILE.stat()
    signature = (stat.st_mtime_ns, stat.st_size)
    if signature != CATALOG_SIGNATURE:
        artworks = load_artworks()
        ARTWORKS = artworks
        BY_SLUG = {a[0]: i for i, a in enumerate(artworks)}
        CATALOG_SIGNATURE = signature

INSPIRATIONS = ["Rangoli patterns", "Marigold garlands", "Lotus motifs", "Peacock feathers",
                "Traditional arches", "Decorative borders", "Festive colors", "Floral details",
                "Geometric patterns", "Welcoming words", "Indian folk motifs", "Everyday homes"]

def inr(n):
    s = str(n)
    if len(s) <= 3: return "₹" + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return "₹" + ",".join(parts + [tail])

app = fast_app(
    pico=False,
    static_path=str(ROOT),
    secret_key=os.environ.get("FASTHTML_SECRET_KEY") or os.urandom(32).hex(),
    sess_https_only=bool(os.environ.get("VERCEL")),
    hdrs=(Link(rel="preconnect", href="https://api.fontshare.com"),
          Link(rel="stylesheet", href=FONTS),
          Link(rel="stylesheet", href="/style.css"),
          Script(src="/app.js", defer=True),
          Meta(name="theme-color", content="#efe6d8")),
    exception_handlers={404: lambda req, exc: not_found()},
)[0]
rt = app.route

ICON_LI = NotStr('<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.75h4V21H3zM9.5 9.75h3.8v1.6h.06c.53-1 1.82-2.06 3.75-2.06 4 0 4.74 2.64 4.74 6.07V21h-4v-5.1c0-1.22-.02-2.78-1.7-2.78-1.7 0-1.96 1.32-1.96 2.69V21h-4z"/></svg>')
ICON_IG = NotStr('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>')

def socials():
    return Div(A(ICON_LI, href="https://www.linkedin.com/", cls="round", aria_label="LinkedIn", target="_blank", rel="noopener"),
               A(ICON_IG, href="https://www.instagram.com/", cls="round", aria_label="Instagram", target="_blank", rel="noopener"),
               cls="socials")

def navlinks(active):
    return Div(A("Work", href="/", cls="pill" + (" on" if active == "work" else "")),
               A("About", href="/about", cls="pill" + (" on" if active == "about" else "")), cls="links")

def hello(cls="pill dark"):
    if WHATSAPP:
        return A("Say hello!", href=f"https://wa.me/{WHATSAPP}", cls=cls, target="_blank", rel="noopener")
    if EMAIL:
        return Button("Say hello!", cls=f"{cls} copy-mail", data_email=EMAIL, type="button")
    return Button("Say hello!", cls=cls, type="button", disabled=True,
                  title="Set CONTACT_EMAIL or WHATSAPP_NUMBER to enable inquiries.")

COPY = P("© 1994 – 2025 Hetali Shah", cls="copy")

def page(title, desc, *content, active=""):
    side = Aside(Div(A("Hetali Shah", href="/", cls="name"), P("Doormat Designer", cls="role"), navlinks(active)),
                 Div(hello(), socials(), COPY), cls="side")
    bar = Header(A("Hetali Shah", href="/", cls="mname"),
                 Button(Span(), Span(), cls="burger", id="burger", aria_label="Menu", type="button"), cls="mbar")
    menu = Div(Div(navlinks(active), cls="m1"),
               Div(hello("pill dark big"), socials(), COPY, cls="m2"), id="mmenu", cls="mmenu")
    return (Title(f"{title} | Hetali Shah"), Meta(name="description", content=desc),
            Div(id="progress"), Div(id="cursor"), Div("Email copied to clipboard!", id="toast", role="status"),
            bar, menu, side, Main(*content, cls="main"))

def img(photo, alt, cls=""):
    return Div(Img(src=f"/catalog/photos/{quote(photo)}", alt=alt, loading="lazy", onload="this.classList.add('loaded')",
                   onerror="this.parentNode.classList.add('missing')"), cls=f"img {cls}")

def status(price, avail):
    return Div(Div(inr(price), cls="price" + ("" if avail else " sold")),
               Div(Span(cls="dot" + (" on" if avail else "")), "Available" if avail else "Sold out", cls="status"),
               cls="pricebox")

@rt("/")
def get():
    refresh_catalog()
    cards = [A(img(a[2], a[1], "ratio"),
               Div(Div(H3(a[1]), P(a[4], cls="muted")), status(a[6], a[7]), cls="strip"),
               href=f"/work/{a[0]}", cls="card rise", style=f"--i:{i}") for i, a in enumerate(ARTWORKS)]
    return page("Doormat Designs", "A collection of decorative doormat designs by Hetali Shah, an Indian doormat designer.",
                Div(*cards, cls="grid"), active="work")

@rt("/work/{slug}")
def get(req, slug: str):
    refresh_catalog()
    if slug not in BY_SLUG: return not_found()
    i = BY_SLUG[slug]
    _, title, photo, design_type, size, year, price, avail, desc = ARTWORKS[i]
    prev = ARTWORKS[i - 1] if i > 0 else None
    nxt = ARTWORKS[i + 1] if i < len(ARTWORKS) - 1 else None
    def nb(a, label, cls):
        if not a: return Span(cls="spacer")
        return A(Span(label, cls="lbl"), Span(a[1], cls="ttl"), href=f"/work/{a[0]}", cls=f"pill nb {cls}")
    msg = (f"Hello Hetali, I'm interested in this doormat design:\n\n"
           f"Title: {title}\nDesign type: {design_type}\nSize: {size}\nYear: {year}\n"
           f"Price: {inr(price)}\nStatus: {'Available' if avail else 'Sold out'}\n\n{req.url}")
    if WHATSAPP:
        inquire_btn = A("Inquire about this design", href=f"https://wa.me/{WHATSAPP}?text={quote(msg)}",
                        target="_blank", rel="noopener", cls="pill dark")
    elif EMAIL:
        inquire_btn = Button("Inquire about this design", cls="pill dark copy-mail", data_email=EMAIL, type="button")
    else:
        inquire_btn = Button("Inquire about this design", cls="pill dark", type="button", disabled=True,
                             title="Set CONTACT_EMAIL or WHATSAPP_NUMBER to enable inquiries.")
    meta = lambda k, v: Div(Span(k, cls="muted"), Span(v), cls="meta")
    return page(title, f"{title}, {design_type.lower()}, {size}, {year}. {desc.split('. ')[0]}.",
                Div(img(photo, title, "hero"), cls="rise", style="--i:0"),
                Div(Div(H1(title), P(desc), cls="l"),
                    Div(meta("Design type", design_type), meta("Size", size), meta("Year", str(year)),
                        Div(status(price, avail), cls="pb"),
                        inquire_btn,
                        cls="r"), cls="cols rise", style="--i:1"),
                Hr(), Div(nb(prev, "Previous", "prev"), nb(nxt, "Next", "next"), cls="pn"), active="work")

@rt("/about")
def get():
    paras = [
        "I’m Hetali Shah, an Indian doormat designer. I create designs that make the entrance to a home feel warm, personal and welcoming.",
        "My work brings together colors, motifs and everyday inspirations from India, from floral details to familiar patterns and festive accents.",
        "Each design is made to add character to a threshold and offer a little welcome to everyone who walks through the door.",
        "I enjoy exploring fresh combinations of pattern and color, while keeping each design practical and at home in everyday spaces.",
    ]
    ex = [Li(Span(n, cls="ul")) for n in INSPIRATIONS]
    return page("About", "Meet Hetali Shah, an Indian doormat designer creating decorative designs for welcoming homes.",
                Div(Div(Div(Img(src="/catalog/photos/hetali-shah.jpeg", alt="Hetali Shah, doormat designer", loading="lazy",
                                onload="this.classList.add('loaded')", onerror="this.parentNode.classList.add('missing')"),
                            cls="img tall"), cls="l"),
                    Div(H1("Hello, I'm Hetali"), P("Indian Doormat Designer", cls="muted"), Hr(), *[P(t) for t in paras], cls="r"),
                    cls="cols about rise", style="--i:0"),
                Section(H2("Design Inspirations"), Ul(*ex, cls="ex"), cls="rise", style="--i:1"),
                active="about")

def not_found():
    return page("Page not found", "The page you are looking for does not exist.",
                Div(H1("Page not found"), P("This page has wandered off. Let's get you back to the designs.", cls="muted"),
                    A("Back to Designs", href="/", cls="pill dark"), cls="nf"), active="")

if __name__ == "__main__":
    serve()