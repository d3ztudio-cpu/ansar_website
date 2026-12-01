from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_BREAK
from pathlib import Path
from datetime import date
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"G:\ANSAR WEBSITE\ansar_website\ansar_website")
OUT = ROOT / "output" / "documentation" / "Ansar_English_School_Website_Architecture_and_Operations_Report.docx"
LOGO = ROOT / "public" / "school-logo.png"
GRAPHICS = ROOT / "tmp" / "docx_graphics"
GRAPHICS.mkdir(parents=True, exist_ok=True)

def font(size, bold=False):
    candidates = [
        r"C:\\Windows\\Fonts\\segoeuib.ttf" if bold else r"C:\\Windows\\Fonts\\segoeui.ttf",
        r"C:\\Windows\\Fonts\\arialbd.ttf" if bold else r"C:\\Windows\\Fonts\\arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def make_graphics():
    # Cover banner
    cover = Image.new("RGB", (1600, 520), "#173F43")
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, 1600, 18), fill="#C48A2A")
    cd.rectangle((0, 470, 1600, 520), fill="#B06D18")
    cd.ellipse((1150, -230, 1730, 350), fill="#1F7770")
    cd.ellipse((1280, 160, 1750, 630), fill="#0E3437")
    cd.text((110, 135), "ANSAR ENGLISH SCHOOL", fill="#DCEFEA", font=font(40, True))
    cd.text((110, 205), "Website Architecture", fill="#FFFFFF", font=font(60, True))
    cd.text((110, 285), "and Operations Report", fill="#F7D58A", font=font(60, True))
    cd.text((110, 380), "Frontend · Backend · Data · Administration · Workflows", fill="#DCEFEA", font=font(22))
    cover.save(GRAPHICS / "cover-banner.png")

    # System layer diagram
    im = Image.new("RGB", (1400, 760), "#F5F8F7")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, 1370, 730), radius=24, fill="#FFFFFF", outline="#B7D1CC", width=3)
    d.text((70, 58), "Ansar English School Website System Layers", fill="#173F43", font=font(30, True))
    layers = [
        ("Experience", "React pages, responsive UI, forms, cards, portal views", "#E8F3F1"),
        ("Routing and state", "React Router, SettingsContext, authentication state, collection hooks", "#DDEFEA"),
        ("Application services", "Firestore, Firebase Auth, Storage, Analytics, Google Sheets bridge", "#FCECCF"),
        ("Operations", "Cloud Functions, Hosting, rewrites, security rules, deployment releases", "#F6E1D2"),
    ]
    y = 140
    for title, body, fill in layers:
        d.rounded_rectangle((100, y, 1300, y+105), radius=18, fill=fill, outline="#9AB9B2", width=2)
        d.text((135, y+18), title, fill="#173F43", font=font(23, True))
        d.text((135, y+56), body, fill="#334E52", font=font(17))
        if y < 560:
            d.polygon([(700,y+108),(688,y+125),(712,y+125)], fill="#B06D18")
        y += 140
    im.save(GRAPHICS / "system-layers.png")

    # Module inventory chart
    im = Image.new("RGB", (1400, 820), "#F5F8F7")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, 1370, 790), radius=24, fill="#FFFFFF", outline="#B7D1CC", width=3)
    d.text((70, 58), "Functional Module Inventory", fill="#173F43", font=font(30, True))
    labels = [("Public content", 18, "#1F7770"), ("Administration", 21, "#B06D18"), ("Academic and student", 12, "#4C78A8"), ("Media and documents", 9, "#7A5195"), ("Assessment and careers", 8, "#D95F02")]
    maxv = max(v for _, v, _ in labels)
    y = 145
    for label, value, color in labels:
        d.text((100, y+8), label, fill="#334E52", font=font(19, True))
        d.rounded_rectangle((430, y, 430 + int(720*value/maxv), y+46), radius=12, fill=color)
        d.text((1180, y+8), str(value), fill="#173F43", font=font(19, True))
        y += 100
    d.text((100, 690), "Indicative count based on the documented route and admin-module inventory", fill="#64777A", font=font(16))
    im.save(GRAPHICS / "module-inventory.png")

make_graphics()

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcPr.append(shd)
    shd.set(qn("w:fill"), fill)

def borders(cell, color="D9D9D9", size="6"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge in ("top","left","bottom","right","insideH","insideV"):
        tag = "w:" + edge
        el = borders.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            borders.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), size)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)

def set_cell_text(cell, text, bold=False, color="000000", size=9.5):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(str(text))
    r.bold = bold
    r.font.name = "Aptos"
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

def set_cell_margins(cell, top=90, start=100, bottom=90, end=100):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tcMar.find(qn("w:" + m))
        if node is None:
            node = OxmlElement("w:" + m)
            tcMar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")

def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        shade(c, "173F43")
        borders(c)
        set_cell_text(c, h, True, "FFFFFF", 9)
        set_cell_margins(c)
    for ridx, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            c = cells[i]
            shade(c, "F4F7F7" if ridx % 2 else "FFFFFF")
            borders(c)
            set_cell_text(c, val, False, "1F2933", 8.8)
            set_cell_margins(c)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def flow(doc, title, lines):
    p = doc.add_paragraph()
    p.style = "Heading 3"
    p.add_run(title)
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0,0)
    shade(c, "F1F6F5")
    borders(c, "B7D1CC", "8")
    set_cell_margins(c, 180, 180, 180, 180)
    c.text = ""
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    for i, line in enumerate(lines):
        r = p.add_run(line + ("\n" if i < len(lines)-1 else ""))
        r.font.name = "Consolas"
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor.from_string("173F43")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.add_run(text)
    return p

def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.add_run(text)
    return p

def add_toc(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run()
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    placeholder = OxmlElement('w:t')
    placeholder.text = 'Update this table in Word to refresh page numbers.'
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(placeholder)
    run._r.append(fld_end)

def heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.add_run(text)
    return p

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.68)
sec.bottom_margin = Inches(0.65)
sec.left_margin = Inches(0.78)
sec.right_margin = Inches(0.78)

styles = doc.styles
styles["Normal"].font.name = "Aptos"
styles["Normal"].font.size = Pt(10.5)
styles["Normal"].font.color.rgb = RGBColor(31,41,51)
styles["Normal"].paragraph_format.space_after = Pt(6)
styles["Normal"].paragraph_format.line_spacing = 1.08
for name, size, color in [("Title", 25, "173F43"), ("Heading 1", 17, "173F43"), ("Heading 2", 13, "B06D18"), ("Heading 3", 11, "173F43")]:
    st = styles[name]
    st.font.name = "Aptos Display"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string(color)
    st.paragraph_format.space_before = Pt(12 if name != "Title" else 0)
    st.paragraph_format.space_after = Pt(5)

# Footer
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
rr = footer.add_run("Ansar English School | Website Architecture and Operations Report | 30 November 2026")
rr.font.name = "Aptos"
rr.font.size = Pt(8)
rr.font.color.rgb = RGBColor(100,116,139)

# Cover
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
if (GRAPHICS / "cover-banner.png").exists():
    p.add_run().add_picture(str(GRAPHICS / "cover-banner.png"), width=Inches(6.75))
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
if LOGO.exists():
    p.add_run().add_picture(str(LOGO), width=Inches(0.9))
p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Ansar English School Website Architecture and Operations Report")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Frontend, backend, user interface, data, administration, features, and operational workflows")
r.bold = True
r.font.size = Pt(13)
r.font.color.rgb = RGBColor.from_string("B06D18")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("As built and documented on 30 November 2026").font.size = Pt(10)
doc.add_paragraph()
table(doc, ["Report field", "Value"], [
    ("Website", "Ansar English School, Perumpilavu"),
    ("Primary public domain", "https://ansarschool.in"),
    ("Admissions portal domain", "https://admissions.ansarschool.in"),
    ("Hosting", "Firebase Hosting"),
    ("Primary frontend", "React with Vite and React Router"),
    ("Primary data services", "Cloud Firestore, Firebase Authentication, Firebase Storage, Google Sheets bridge"),
    ("Current admission portal status", "Waiting for management approval. Not accessible yet."),
], [2.0, 4.6])
doc.add_page_break()

# Table of contents page. The TOC is a native Word field and updates when the
# document is opened or when the reader chooses Update Field.
heading(doc, "Table of Contents", 1)
doc.add_paragraph("This table is generated from the report heading structure. In Microsoft Word, right-click the table and choose Update Field to refresh page numbers after editing.")
add_toc(doc)
doc.add_page_break()

# Executive summary
heading(doc, "Executive Summary", 1)
doc.add_paragraph("This report explains the complete structure of the Ansar English School website as implemented in the current codebase. It describes the public website, private administration panel, Firebase services, Google Sheets synchronization, storage and document handling, user interface patterns, navigation, content update workflows, and the admission portal boundary.")
doc.add_paragraph("The website is a responsive React single-page application delivered through Firebase Hosting. Public pages are routed by React Router, content is hydrated from Firestore and selected Google Sheets tabs, and administrator-only routes are protected by Firebase Authentication plus Firestore rules. The platform also contains specialist areas for the library, quizzes, staff examinations, careers, school media, notices, SOPs, policies, academics, sports, alumni, and school communications.")
p = doc.add_paragraph()
r = p.add_run("Management approval status. ")
r.bold = True
p.add_run("The admission portal is documented as a future-facing module with a defined working structure, but it must be treated as waiting for management approval and not accessible to ordinary visitors until the school authorizes its launch.")

heading(doc, "Developer Profile", 1)
doc.add_paragraph("The website was designed and developed by D3ZTUDIO, a Government of India MSME-registered digital solutions and media enterprise established in 2020 and headquartered in Thrissur, Kerala. D3ZTUDIO provides software and web development, commercial photography and videography, physical photo framing and performance marketing services. Its approach emphasizes quality, transparency and innovation.")
table(doc, ["Company detail", "Information"], [
    ("Website design and development", "D3ZTUDIO"),
    ("MSME registration", "UDYAM-KL-13-0124284"),
    ("Official website", "https://d3ztudio.in"),
    ("Business contact", "+91 9188081324"),
], [2.3, 4.3])

heading(doc, "What this report covers", 2)
for x in ["System architecture and request flow", "Public pages and navigation", "Private admin panel and content controls", "Frontend UI and responsive behavior", "Firestore, Storage, Authentication, Analytics, and Google Sheets", "Data movement, publishing, and rollback considerations", "Admission portal approval boundary and proposed operating model", "Maintenance, security, testing, and deployment guidance"]:
    add_bullet(doc, x)

# system overview
heading(doc, "1 System Overview", 1)
doc.add_paragraph("The website is organized as a content-driven school platform rather than a single static brochure. The public interface presents school information and services. The private interface lets authorized administrators maintain content. Firebase provides the application runtime services, while a Google Sheets Apps Script endpoint is used for selected operational collections.")
flow(doc, "High level request flow", [
    "Visitor browser",
    "      |",
    "      v",
    "Firebase Hosting CDN -> index.html -> React entry point -> React Router",
    "                                      |",
    "                                      +--> public page component",
    "                                      +--> Firestore / Google Sheets content",
    "                                      +--> Firebase Storage or public document asset",
    "                                      +--> Analytics and service worker"
])
table(doc, ["Layer", "Responsibility", "Main implementation evidence"], [
    ("Presentation", "Responsive page layout, navigation, cards, forms, banners, modals, print templates", "React components, Tailwind utility classes, styles.css, theme.css"),
    ("Routing", "Maps URLs to public, portal, and administrator views", "App.jsx with BrowserRouter, Routes, Route, Navigate"),
    ("Application state", "Settings, authentication state, content snapshots, form state, filters", "React hooks, SettingsContext, useContentCollection"),
    ("Data access", "Read and write structured content", "firebase-init.js, Firestore SDK, googleSheetsAdminApi.js"),
    ("Identity", "Admin authentication and authorized user checks", "firebase-auth.js, App.jsx auth gate, firestore.rules"),
    ("Storage", "Public assets, images, PDFs, uploaded documents", "public directory, Firebase Storage helpers, Drive-linked resources"),
    ("Hosting", "Static build delivery, rewrites, redirects, headers, CDN caching", "firebase.json, dist output"),
    ("Server automation", "Notifications, protected upload endpoints, Firestore triggers", "functions/index.js"),
], [1.15, 2.2, 3.25])
doc.add_picture(str(GRAPHICS / "system-layers.png"), width=Inches(6.55))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph("Figure 1. System layers from browser experience to hosted operations")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.runs[0].italic = True
cap.runs[0].font.size = Pt(8.5)

heading(doc, "2 Technology Stack", 1)
table(doc, ["Technology", "Role in this website"], [
    ("React 19", "Component-based user interface and stateful page behavior"),
    ("Vite", "Development server and production bundler"),
    ("React Router", "Client-side navigation and route matching"),
    ("Tailwind CSS", "Utility-first layout, color, spacing, responsive and state styles"),
    ("Firebase Hosting", "Production static hosting and CDN delivery"),
    ("Cloud Firestore", "Structured data, settings, applications, users, content, activity and admin records"),
    ("Firebase Authentication", "Google sign-in and private administrator session management"),
    ("Firebase Storage", "Storage service configured for application assets and media workflows"),
    ("Google Sheets plus Apps Script", "Operational content bridge used for selected collections such as updates, events, forms, SOPs and contact submissions"),
    ("Firebase Cloud Functions", "Protected endpoints, notifications, Firestore-triggered automation and application workflows"),
    ("GA4 Firebase Analytics", "Browser analytics where supported"),
    ("Service worker and manifest", "Installable/PWA-like behavior, caching and messaging support"),
], [1.8, 4.8])

# frontend
heading(doc, "3 Frontend Structure", 1)
doc.add_paragraph("The main entry point is main.jsx, which mounts the React application. App.jsx provides the global routing shell, authentication-aware layout behavior, page metadata handling and the protected administration boundary. SettingsProvider wraps the application and hydrates global settings from Firestore without blocking the first render.")
heading(doc, "3.1 Core frontend responsibilities", 2)
for x in ["Render the school brand, navigation and footer consistently across public pages.", "Load secondary pages lazily so the home page does not wait for every module.", "Use route-aware metadata and SEO descriptions for public pages.", "Keep admin and specialist portal routes separate from the public website experience.", "Support responsive layouts for mobile, tablet and desktop widths.", "Show loading, empty, error, success and access-denied states rather than failing silently."]:
    add_bullet(doc, x)
heading(doc, "3.2 Reusable UI patterns", 2)
table(doc, ["Pattern", "Where it is used", "Purpose"], [
    ("Shared Layout", "Layout.jsx, Navbar.jsx, Footer.jsx", "Consistent navigation, page width, footer and public shell"),
    ("Content cards", "News, events, achievements, library, SOPs, policies, gallery", "Repeatable scan-friendly information blocks"),
    ("Search and filters", "SOPs, policies, library, admin collections", "Reduce large collections to relevant records"),
    ("Admin forms", "Admin modules and settings", "Create, edit, publish, hide, archive or remove content"),
    ("Lazy route loading", "Secondary public pages and admin modules", "Reduce initial load cost"),
    ("Status and approval states", "Admissions, careers, exams, admin data", "Communicate workflow progress and access constraints"),
    ("Print overlay", "AdmissionPrintTemplate.jsx", "Generate a formal A4 application print view"),
], [1.55, 2.2, 3.05])

# pages
heading(doc, "4 Public Website Pages and Navigation", 1)
doc.add_paragraph("The public routes are defined in App.jsx. Some pages are direct components, while dynamic page and article routes are resolved from slugs or IDs.")
table(doc, ["Route", "Page or module", "Primary purpose"], [
    ("/", "Home", "School overview, hero, highlights, announcements, leadership and calls to action"),
    ("/about", "About", "School identity, vision, mission, leadership and institutional story"),
    ("/academics", "Academics", "Academic approach, curriculum and learning information"),
    ("/admission", "Admission", "Public admission information, policies, prospectus and journey"),
    ("/news", "News", "School news and updates"),
    ("/events", "Events", "Events and event detail views"),
    ("/achievements", "Achievements", "Achievement listings and article views"),
    ("/sports-page", "Sports", "Sports and athletics information"),
    ("/gallery", "Gallery", "Photo and media gallery"),
    ("/library", "Library", "Library content, posts, media and add-ons"),
    ("/forms", "Forms", "Public school forms and downloads"),
    ("/sop", "SOP library", "Standard operating procedures with search, categories and PDF actions"),
    ("/school-policies", "Policy library", "School policies with search and categories"),
    ("/mandatory-public-disclosure", "Disclosure", "Mandatory public disclosure information"),
    ("/ansar-sprouts", "Ansar Sprouts", "Early years and activity content"),
    ("/ansar-times", "Ansar Times", "School magazine and edition content"),
    ("/ansar-family", "Staff", "Staff and school family information"),
    ("/alumni", "Alumni", "Alumni information and section detail"),
    ("/counseling", "Counseling", "Counseling team and support information"),
    ("/field-trips", "Field trips", "Trip listings and detail pages"),
    ("/life-at-ansar", "Life at Ansar", "Student life and campus experience"),
    ("/learning/:slug", "Learning feature", "Feature pages for learning facilities and programs"),
    ("/hiring", "Careers", "Public recruitment and careers entry point"),
], [1.65, 1.8, 3.35])

heading(doc, "4.1 Public page supporting systems", 2)
for x in ["Navbar and Footer establish consistent sitewide navigation and contact identity.", "SchoolChatbot and support widgets provide assistance from the public shell when the route permits.", "NoticePopup, NotificationsBell, InstallPrompt, FloatingSocials and ShareButton support engagement and communication.", "SEO utilities generate titles, descriptions and structured page metadata.", "Sitemap, robots.txt, Open Graph assets and cache headers support discoverability and performance."]:
    add_bullet(doc, x)

# Admin
heading(doc, "5 Administration Panel", 1)
doc.add_paragraph("The admin panel is a protected route family under /admin. Access starts with Firebase Authentication and then checks whether the signed-in account is authorized by the admins collection or the configured allow-list logic. The admin shell provides a sidebar, route content area, session actions and redirects for unknown routes.")
flow(doc, "Administrator update flow", [
    "Administrator signs in with Firebase Authentication",
    "              |",
    "              v",
    "Admin authorization check -> allowed? -- no --> restricted access message",
    "              | yes",
    "              v",
    "Select module -> load current records -> create/edit/publish/hide",
    "              |",
    "              v",
    "Write Firestore or Google Sheets -> clear cache / refresh snapshot",
    "              |",
    "              v",
    "Public page reads the new record and renders the update"
])
heading(doc, "5.1 Admin modules and controls", 2)
table(doc, ["Admin area", "Controls and content maintained"], [
    ("Dashboard", "Operational overview, users, platform status and activity feed"),
    ("Analytics and SEO", "Analytics views, SEO information and reporting"),
    ("News and Updates", "Create, edit, publish, reorder and remove news or updates"),
    ("Events", "Event records, dates, descriptions, media and publication"),
    ("Achievements and Sports", "Achievement records, sports items and detail content"),
    ("Gallery", "Gallery categories, images and public presentation"),
    ("Pages and Academics", "Page content, academic sections, learning features and structured text"),
    ("Admission Policy and Prospectus", "Admission policy content, prospectus links and descriptions"),
    ("SOP", "Create, edit, publish and delete SOP library records"),
    ("Library", "Library settings, posts, media, magazines and quiz add-ons"),
    ("Ansar Sprouts", "Activity records, content and facilities"),
    ("Ansar Times", "Magazine editions and publication content"),
    ("Field Trips", "Trip records and detail content"),
    ("Leadership and Alumni", "Leadership, trustees, staff and alumni content"),
    ("Testimonials and Notices", "Public testimonials, notices and alerts"),
    ("Forms and Contact Submissions", "Public forms, submissions and follow-up data"),
    ("Settings", "Global branding, social links, messages, images, prospectus and page settings"),
    ("Academic Calendar", "Calendar events and public schedule content"),
    ("Staff Exams and Quiz", "Exam sessions, questions, attempts, scoring and quiz workflows"),
    ("Careers", "Vacancies, recruitment applications and HR workflows"),
], [1.9, 4.9])
doc.add_picture(str(GRAPHICS / "module-inventory.png"), width=Inches(6.55))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph("Figure 2. Indicative functional module inventory")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.runs[0].italic = True
cap.runs[0].font.size = Pt(8.5)

heading(doc, "5.2 Admin update lifecycle", 2)
for x in ["Draft the content with the module form.", "Validate required fields, links, dates and image or document references.", "Save to the target data service.", "Refresh the module snapshot and clear the Google Sheets cache where applicable.", "Verify the public route, mobile layout and any related SEO or navigation state.", "Use the existing undo or trash mechanisms where the module supports recovery."]:
    add_number(doc, x)

# backend/data
heading(doc, "6 Backend and Data Architecture", 1)
doc.add_paragraph("The application uses Firebase as its main backend. The browser connects to Firebase through the Web SDK. Firestore rules provide the primary data access boundary; the UI also hides private routes from visitors.")
heading(doc, "6.1 Firebase services", 2)
table(doc, ["Service", "Configured use", "Operational note"], [
    ("Authentication", "Google sign-in and administrator identity", "Admin routes require an authenticated and authorized user"),
    ("Firestore", "Settings, admins, users, applications, content, exams, analytics and site records", "Offline persistence is enabled through persistentLocalCache"),
    ("Storage", "Storage service configured for media and uploads", "Some current flows prefer public links or Drive-backed documents"),
    ("Hosting", "Production delivery of dist", "firebase.json defines redirects, rewrites, headers and cache behavior"),
    ("Analytics", "GA4 browser measurement", "Starts when Firebase Analytics is supported in the browser"),
    ("Cloud Functions", "Notifications, secure upload endpoints and triggers", "functions/index.js uses Admin SDK and protected request handling"),
], [1.35, 2.7, 2.75])

heading(doc, "6.2 Firestore collections", 2)
table(doc, ["Collection group", "Examples of records"], [
    ("Identity and administration", "admins, users, settings"),
    ("Public content", "pages, news, events, updates, gallery, testimonials, carousel, notices"),
    ("Academic and institutional", "publicDisclosure, leadership, counselingTeam, sports, learningLabs, fieldTrips"),
    ("Media and library", "ansarTimes, schoolMagazines, librarySettings, libraryPosts, libraryOneFact"),
    ("Admissions and forms", "admissionApplications, careersApplications, careersVacancies, forms-related records"),
    ("Assessment", "quizSessions and subcollections, staffExamSessions and subcollections"),
    ("Operations and telemetry", "analyticsSnapshots, analyticsReports, siteMetrics, pushSubscriptions, hrPushSubscriptions"),
    ("Recovery", "adminTrash and undo-related records"),
], [1.8, 5.0])

heading(doc, "6.3 Google Sheets bridge", 2)
doc.add_paragraph("googleSheetsConfig.js defines a shared spreadsheet and an Apps Script write endpoint. The bridge is used for selected collections including updates, events, achievements, sports achievements, learning features, transport staff, Sprouts activities, contact submissions, Ansar Times, school magazines, forms and SOPs. useContentCollection reads and normalizes sheet rows, applies aliases, handles list fields and maintains a short cache.")
doc.add_paragraph("This creates a hybrid content model: administrators may work through the admin UI while some collections are synchronized through Google Sheets. The documentation should therefore treat Firestore and Sheets as separate source paths and verify which system owns a field before changing it.")

# security
heading(doc, "7 Security and Access Control", 1)
table(doc, ["Control", "How it works", "Important boundary"], [
    ("Admin authentication", "Firebase Auth session and authorization checks", "A signed-in user is not automatically a permitted administrator"),
    ("Firestore rules", "Rules cover admins, content, applications, exams, analytics, storage-linked records and user-owned records", "Rules are the authoritative backend boundary"),
    ("User-owned admissions data", "Admission applications are associated with ownerUid and owner email", "Applicants should only see their own applications"),
    ("Protected functions", "Functions verify ID tokens and permitted email identities before sensitive operations", "Do not expose service-account behavior to browser code"),
    ("Hosting headers", "Admin and core pages receive no-cache and robots controls; assets receive long cache lifetimes", "New asset filenames or versioning are required after significant builds"),
    ("Public document links", "Some PDFs and images are public paths or Drive links", "Do not put confidential documents in public storage"),
])
doc.add_paragraph("Security review should be repeated after changes to firestore.rules, storage.rules, admin authorization, admission applications, staff exams or Cloud Functions.")

# UI
heading(doc, "8 User Interface and Experience", 1)
doc.add_paragraph("The design system uses a school-focused palette built around deep teal and emerald surfaces with lime or amber accents. Public content is presented through wide responsive sections, rounded cards, generous whitespace, readable headings and action buttons. The administration panel uses denser utility layouts to support high-volume editing.")
heading(doc, "8.1 Responsive behavior", 2)
for x in ["Desktop layouts use max-width containers, multi-column cards and sticky sidebars where useful.", "Tablet layouts reduce grid columns and preserve readable line lengths.", "Mobile layouts collapse grids to one column, wrap actions and keep controls touch-friendly.", "Forms use native labels and validation states, with camera or file input support in the admission application flow.", "Reduced-motion media queries are used for animation-sensitive components."]:
    add_bullet(doc, x)
heading(doc, "8.2 UI states that should be preserved", 2)
for x in ["Loading: show a short status instead of a blank page.", "Empty: explain what is missing and what the user can do next.", "Error: communicate whether the problem is validation, network, authorization or missing content.", "Success: confirm the saved or submitted result and provide a next action.", "Restricted: make the boundary explicit and avoid leaking private record details.", "Approval pending: use an amber status with a plain-language explanation."]:
    add_bullet(doc, x)

# admission
heading(doc, "9 Admission Portal", 1)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(4)
r = p.add_run("WAITING FOR MANAGEMENT APPROVAL")
r.bold = True
r.font.size = Pt(14)
r.font.color.rgb = RGBColor.from_string("8A4B08")
p.add_run("  The admission portal is not accessible yet.").bold = True
p = doc.add_paragraph()
p.add_run("Current implementation status. ").bold = True
p.add_run("The codebase contains a working portal component, an admission desk area and a developer-only control that can show a temporary 403 page. This does not mean the portal is approved for public use. Management approval, operational ownership, admission policy confirmation, privacy review and final access testing should happen before the portal is enabled.")
heading(doc, "9.1 Current portal routes and gating", 2)
table(doc, ["Route or host", "Current role", "Approval status"], [
    ("/admissions-portal", "Portal component route inside the main application", "Keep restricted until approval"),
    ("admissions.ansarschool.in", "Portal host route resolves to AdmissionPortal", "Waiting for management approval"),
    ("/admissions-desk", "Private desk workflow for assigned admission staff", "Restricted to authorized users"),
])
heading(doc, "9.2 Simple working structure of the portal", 2)
flow(doc, "Admission portal proposed operating flow", [
    "Management approval",
    "      |",
    "      v",
    "Management-approved portal controls + authorized desk users",
    "      |",
    "      v",
    "Applicant opens portal -> approval gate -> Google sign-in",
    "      |                              |",
    "      |                              +--> not approved -> temporary 403 / pending message",
    "      v",
    "Applicant home -> start application -> complete guided sections",
    "      |",
    "      v",
    "Validate identity, student, guardian, academic, family and health fields",
    "      |",
    "      v",
    "Declaration and consent -> submit -> create admissionApplications record",
    "      |",
    "      v",
    "Applicant sees own reference and status",
    "      |",
    "      v",
    "Admission desk reviews -> updates status -> applicant sees latest status"
])
table(doc, ["Portal area", "Simple working behavior"], [
    ("Approval gate", "Show a clear pending approval or temporary 403 state until management enables access"),
    ("Applicant sign-in", "Use Google sign-in so the application can be linked to ownerUid and ownerEmail"),
    ("Applicant home", "Show only the signed-in applicant’s own submitted applications"),
    ("Guided application", "Student details, parent or guardian, academic history, family, health and interests, declaration and review"),
    ("Validation", "Required fields, photo requirement, declaration consent, information consent and photo consent"),
    ("Submission", "Create a reference number, save status as Under Review and timestamp the submission"),
    ("Admission desk", "Authorized staff review applications, maintain status and communicate next steps"),
    ("Audit and privacy", "Keep owner-based access, authorization checks, status history and document-handling rules"),
])
heading(doc, "9.3 Approval checklist", 2)
for x in ["Management approves the portal scope and launch date.", "School confirms the responsible admission desk team and email IDs.", "School confirms academic year, eligibility rules, required documents and consent language.", "Privacy and security review approves the data fields and applicant access model.", "Admin tests temporary 403, applicant sign-in, submission, desk review and status update.", "A production smoke test is completed on the admissions subdomain before public promotion."]:
    add_bullet(doc, x)

# storage
heading(doc, "10 Storage and Document Handling", 1)
doc.add_paragraph("The repository contains a public asset tree and a generated dist tree. Public PDFs, icons, images, manifests, service-worker files and verification files are served as static assets. The application also uses Drive-backed URLs for certain documents and a Firebase Storage configuration for media workflows.")
table(doc, ["Asset class", "Typical location or source", "Handling guidance"], [
    ("Static public assets", "public/ and public subfolders", "Use stable names; deploy after adding or changing files"),
    ("Build output", "dist/", "Generated by Vite; do not edit manually"),
    ("School documents", "public PDFs or Drive URLs", "Confirm whether the document is public before linking it"),
    ("Images", "public assets, image URLs, Firebase Storage or external approved hosts", "Prefer optimized formats and meaningful alt text"),
    ("User uploads", "Firebase Storage or protected upload function", "Apply rules and avoid exposing private files"),
    ("Generated prints", "AdmissionPrintTemplate and browser print flow", "Verify A4 layout before operational use"),
])
heading(doc, "10.1 SOP and policy document libraries", 2)
doc.add_paragraph("The SOP and policy pages use searchable, categorized document cards with View and Download actions. The admin SOP module can manage records and publication state, while the public library can fall back to catalog defaults when no saved collection is available.")

# operations
heading(doc, "11 Deployment and Operations", 1)
flow(doc, "Deployment flow", [
    "Source changes",
    "    |",
    "    v",
    "npm run build / vite build -> dist/",
    "    |",
    "    v",
    "Firebase Hosting deploy --only hosting",
    "    |",
    "    v",
    "CDN release -> public URL and subdomains",
    "    |",
    "    v",
    "Smoke test routes, auth, documents, admin and service worker"
])
table(doc, ["Operational task", "Expected action"], [
    ("Feature change", "Edit source component, run build, check console warnings and test the affected route"),
    ("Content change", "Use the relevant admin module or approved Sheets workflow; verify the public result"),
    ("Document change", "Add the file to the intended public asset path or approved Drive location, then test View and Download"),
    ("Database change", "Review Firestore rules and data ownership before changing fields or collection shape"),
    ("Admin change", "Test authorization with an allowed account and a non-authorized account"),
    ("Release", "Deploy hosting, verify the release URL, purge or bypass stale client caches where needed"),
    ("Incident", "Preserve evidence, check Firebase logs and rules, then use a reversible change or rollback"),
])

# testing
heading(doc, "12 Testing and Quality Assurance", 1)
table(doc, ["Test category", "Minimum checks"], [
    ("Build", "Vite production build completes without errors"),
    ("Routing", "Open every primary public route directly and through in-app navigation"),
    ("Responsive", "Check 390px mobile, tablet width and desktop width"),
    ("Authentication", "Allowed admin, unauthorized user, signed-out visitor and applicant states"),
    ("Data", "Read, create, update, publish, hide and delete where supported"),
    ("Documents", "View, download, correct file name, PDF opens and no confidential file is exposed"),
    ("Accessibility", "Labels, headings, keyboard focus, button names, contrast and reduced motion"),
    ("Performance", "Initial home load, lazy routes, image sizes, cache headers and service worker behavior"),
    ("Admission approval", "Verify the pending status and temporary 403 before enabling the portal"),
])
doc.add_paragraph("A release is ready only when the build passes and the changed public route is verified from a fresh browser session, an authenticated admin session where relevant, and a mobile viewport.")

# maintenance
heading(doc, "13 Maintenance Model", 1)
doc.add_paragraph("The website should be maintained as a collection of bounded modules. Each module owns its public presentation, admin editing surface, data source, rules and release checks. This keeps updates understandable and reduces the chance that a change to one area breaks unrelated content.")
table(doc, ["Owner role", "Recommended responsibility"], [
    ("Management", "Approve public scope, admission launch, policy language and sensitive workflow changes"),
    ("Website administrator", "Maintain content, documents, settings, navigation and publication status"),
    ("Admission desk", "Own applicant review, status updates, required document instructions and communications"),
    ("Technical maintainer", "Maintain code, Firebase services, security rules, deployments and backups"),
    ("Content reviewer", "Review wording, dates, links, PDFs, images and mobile presentation"),
])

heading(doc, "14 Key Risks and Recommendations", 1)
table(doc, ["Risk or dependency", "Recommendation"], [
    ("Hybrid Firestore and Sheets content", "Document source ownership per collection and avoid competing edits"),
    ("Public document links", "Review every PDF for privacy, version and access requirements"),
    ("Admin authorization", "Keep allow-lists and admins records current; test denied access"),
    ("Admission portal readiness", "Keep portal gated until management approval and operational sign-off"),
    ("Large JavaScript bundle", "Continue route-level splitting and consider manual chunking for large dependencies"),
    ("Service worker caching", "Use versioned assets and clear cache headers for HTML and release metadata"),
    ("Manual content quality", "Use consistent naming, dates, categories, alt text and publication status"),
    ("Data retention", "Define retention and deletion rules for applications, careers, contact submissions and exam records"),
])

heading(doc, "Appendix A Project Structure", 1)
table(doc, ["File or directory", "Role"], [
    ("App.jsx", "Application shell, routing, auth gate, metadata and admin boundary"),
    ("main.jsx", "React mount point"),
    ("Layout.jsx, Navbar.jsx, Footer.jsx", "Public shell and sitewide navigation"),
    ("SettingsContext.jsx", "Global settings hydration from Firestore"),
    ("AdmissionPortal.jsx", "Applicant portal flow and approval/403 gate"),
    ("AdmissionDesk.jsx", "Private admission desk experience"),
    ("Admin*.jsx", "Administrator modules for content and operations"),
    ("firebase-init.js", "Firebase application, Firestore, Storage and Analytics setup"),
    ("firebase-auth.js", "Authentication initialization and helpers"),
    ("firestore.rules, storage.rules", "Backend security boundaries"),
    ("googleSheetsConfig.js, googleSheetsAdminApi.js", "Sheets database bridge and admin writes"),
    ("useContentCollection.js", "Content normalization, cache and collection reads"),
    ("functions/index.js", "Cloud Functions and protected service endpoints"),
    ("public/", "Static site assets and public documents"),
    ("dist/", "Generated production build output"),
    ("firebase.json", "Hosting, rewrites, redirects and headers"),
], [2.3, 4.5])

heading(doc, "Appendix B Current Decision Register", 1)
table(doc, ["Decision", "Current position"], [
    ("Website delivery", "Firebase Hosting with the Vite dist output"),
    ("Public content model", "React pages with Firestore and selected Google Sheets-backed collections"),
    ("Private administration", "Firebase Auth plus Firestore rules and admin route gating"),
    ("SOP library", "Public searchable library with PDF view and download actions"),
    ("Admission portal", "Waiting for management approval; not accessible yet"),
    ("Portal access control", "The portal remains gated until management approval and final operational sign-off"),
    ("Portal data", "Applicant-owned admissionApplications records with review status"),
])

# Expanded implementation and operations manual sections
expanded = [
    ("Appendix C Public Page Operating Notes", "Public pages should be treated as communication products, not only route targets. Each page needs an owner, a purpose, a source of truth, a review date and a clear call to action. Home, Admission, Academics, About and Contact are high-impact pages because they are the most likely entry points for families. News, Events, Achievements, Gallery, Ansar Times and Sprouts are recurring content pages and should be reviewed for stale dates and broken media links before every academic term.", [
        ("Home", "The home page should answer who the school is, what it offers, why families should trust it and where to take the next step. The hero, notices, leadership, achievements and calls to action should be reviewed as one narrative."),
        ("Admission", "The public admission page is information-first. It should explain the admission window, policy, prospectus, documentation and contact route without implying that the separate application portal is open."),
        ("News and events", "Use consistent date formats, meaningful titles, visible publication status and a clear distinction between past, current and upcoming items."),
        ("Library and media", "Keep downloadable resources discoverable, verify file access and avoid exposing internal or draft files."),
    ]),
    ("Appendix D Component Ownership Map", "A maintainable React site depends on clear component ownership. The application shell owns routing and global boundaries. Layout components own the public frame. Page components own page-specific content and interaction. Admin components own editing forms and save workflows. Data hooks own normalization and cache behavior. This separation helps a maintainer decide where a change belongs before editing code.", [
        ("App.jsx", "Route registration, auth lifecycle, global redirects, metadata coordination and administrator boundary."),
        ("Layout.jsx and shell components", "Public navigation, responsive container, footer, global widgets and sitewide support actions."),
        ("Page components", "A single public page or feature area, including its loading, empty and error states."),
        ("Admin modules", "The editor for a specific collection or operational area. Avoid placing unrelated writes in an admin module."),
        ("Hooks and helpers", "Normalization, date formatting, media URL handling, caching, undo and reusable service behavior."),
    ]),
    ("Appendix E Content Record Lifecycle", "Every managed content item should move through an intentional lifecycle. The website currently supports different variations of this lifecycle depending on the module and source system. The consistent conceptual model is draft, review, publish, update, archive and recover. A record should not be considered complete merely because it was saved; it is complete when its public presentation, links, images, dates and access behavior have been verified.", [
        ("Draft", "The editor creates the record and provides the minimum fields required by the module."),
        ("Review", "A content reviewer checks accuracy, spelling, dates, image rights, links and audience suitability."),
        ("Publish", "The record becomes available to the public route or is included in the collection query."),
        ("Update", "The editor changes the record while preserving its identifier, relationships and publication intent."),
        ("Archive or recover", "The item is hidden or moved to a recovery structure when no longer current; deletion should be deliberate."),
    ]),
    ("Appendix F Firestore Data Dictionary", "The following dictionary is an operational guide rather than a replacement for firestore.rules. Field names should remain stable because page components, admin forms, functions and reports may depend on them. When a field is renamed, update its readers, writers, rules, normalization aliases and any Sheets headers in the same change.", [
        ("settings/global", "Branding, social links, prospectus data, page messages, event countdowns, sports and academic configuration, admission portal flags and other global settings."),
        ("admins/{emailId}", "Authorized administrator identity and role data used by access checks."),
        ("users/{userId}", "Application account and last-login information used by the administrative user view."),
        ("admissionApplications/{applicationId}", "Applicant-owned application data, reference number, status, timestamps and consent fields."),
        ("news, events, updates, achievements", "Public publication records with title, body, dates, media, category and publication state."),
        ("quizSessions and staff exam collections", "Structured assessment sessions, questions, participants, answers, scores and review data."),
    ]),
    ("Appendix G Google Sheets Data Dictionary", "The Google Sheets bridge is useful for structured content operations, but it adds an additional source boundary. Sheet headers must be normalized consistently and list fields must be handled predictably. Administrators should record the tab name and row identifier when troubleshooting a content item. Cache refresh events should be triggered after writes so another browser does not continue showing an old snapshot.", [
        ("SOPs", "SOP catalog records, publication state, order, category, file path and document links."),
        ("Updates and events", "Time-sensitive school announcements, event records and public dates."),
        ("Achievements and sports achievements", "Achievement stories, participants, dates, categories and media."),
        ("Forms and contact submissions", "Public form metadata and submitted information requiring restricted handling."),
        ("Ansar Times and school magazines", "Edition records, cover media, links and publication metadata."),
    ]),
    ("Appendix H Admin Module Runbook", "An administrator should begin every update by identifying the correct module and confirming the intended public route. Before saving, review whether the record is a new item or an edit to an existing item. After saving, stay on the module long enough to confirm the new record appears in the list and then open the public route in a fresh tab. If the content is time-sensitive, confirm the timezone and date format used by the page.", [
        ("Before editing", "Confirm the source file, image, link, title, publication date, category, owner and approval status."),
        ("During editing", "Use plain language, preserve required fields, avoid accidental whitespace and do not paste private credentials or sensitive data."),
        ("After saving", "Confirm success feedback, list order, published state and the public rendering at desktop and mobile widths."),
        ("If a change is wrong", "Use the module's undo or recovery function where available; otherwise restore the prior values from the approved source."),
    ]),
    ("Appendix I SOP and Policy Publishing Runbook", "SOPs and policies are institutional documents, so their display needs more control than ordinary news content. The published card should have a clear title, document type, year or revision, file size or page count, and working View and Download actions. A file should be opened once after deployment to confirm it is not truncated or incorrectly named. The public page should not show an internal draft or an outdated revision as the current approved document.", [
        ("Prepare", "Confirm the final PDF, revision, title, effective period and whether it belongs in SOPs, policies, accreditation or another document library."),
        ("Register", "Add or update the catalog record with category, order, file path, publication state and description."),
        ("Publish", "Place the public file in the approved asset path or use the approved public Drive link."),
        ("Verify", "Test View PDF, Download, mobile card layout, browser back behavior and search or filter inclusion."),
    ]),
    ("Appendix J Admission Portal Data Flow", "The admission portal is a controlled workflow because it collects personal and academic information. The intended data flow begins with an approved access state and an authenticated applicant. The applicant completes a guided form, receives client-side validation, accepts declarations and submits. The application is stored with an owner reference and review status. The desk can then review and update the status. Each step must be covered by both UI checks and Firestore rules.", [
        ("Access", "The portal must remain behind the management approval switch. Until approval, show the waiting or temporary 403 state."),
        ("Identity", "Use the authenticated account as the owner identity and do not trust a browser-supplied ownerUid without rule validation."),
        ("Collection", "Keep admissionApplications records separate from general public content and restrict queries to authorized ownership or desk access."),
        ("Status", "Use a controlled vocabulary such as Under Review, Needs Information, Assessment, Approved, Waitlisted and Declined."),
        ("Communication", "The portal should tell applicants what action is required without exposing internal notes or another applicant's data."),
    ]),
    ("Appendix K Admission Portal Approval Gate", "The admission portal has a working structural concept but its operational availability is a management decision. The approval gate is not a cosmetic notice. It protects the school from accepting applications before the policy, eligibility, staffing, privacy and communication procedures are ready. The developer setting should be used to test the approved experience, not as a substitute for management authorization.", [
        ("Management decision", "Approve or defer the portal, confirm the launch window and identify the responsible team."),
        ("Technical preparation", "Verify authentication, Firestore rules, portal domain, forms, reference numbers, status updates and notifications."),
        ("Content preparation", "Confirm academic year, eligibility, required documents, declaration text, privacy wording and contact details."),
        ("Pilot", "Test with internal accounts and sample records without publishing the applicant-facing link."),
        ("Launch", "Enable access, announce the route and monitor submissions and support requests."),
    ]),
    ("Appendix M Authentication and Session Runbook", "Authentication behavior differs between public browsing and private administration. Public visitors should be able to browse without signing in. Administrator routes should establish a clear session, confirm authorization, and redirect or explain the restriction when the account is not approved. The browser persistence setting is intended to avoid unnecessary reauthentication, but the application should still respond correctly when a token expires or an account is removed from the allow-list.", [
        ("Signed out", "Render public content; protect private routes and do not show private data."),
        ("Signed in but unauthorized", "Show a clear restriction message and provide a safe path back to the public site."),
        ("Signed in and authorized", "Render the admin shell, load the requested module and allow only permitted writes."),
        ("Session failure", "Clear stale state, show a recoverable message and require the user to sign in again."),
    ]),
    ("Appendix N Security Rules Review Matrix", "Security rules should be reviewed by collection rather than as one large file. For each collection, identify who can read, who can create, who can update, who can delete, which fields may be changed, and whether the record contains personal information. A rule that permits an admin write should still prevent an unauthorized user from reading the record. A rule that permits a public read should expose only content intended for public use.", [
        ("Public content", "Public read may be allowed for published records; writes should be limited to authorized administrators or the approved Sheets bridge."),
        ("Settings", "Read behavior should match what the public application needs; writes should be restricted to administrators."),
        ("Applications", "Applicants may read their own records; admission desk users may read assigned records; arbitrary users must be denied."),
        ("Exams and answers", "Participants should not be able to read protected answers or alter scores; controllers and administrators require separate checks."),
        ("Uploads", "Storage rules should enforce size, type, ownership and administrative permission where files are private."),
    ]),
    ("Appendix O Frontend Performance Runbook", "The application already uses lazy imports for many secondary routes. Further performance work should preserve page quality and reduce unnecessary work on the first visit. Measure before optimizing. Check the first load with a clean browser, then check a repeat load with cached assets. Confirm that the service worker does not serve an outdated index or stale configuration after deployment.", [
        ("Bundle", "Review the largest chunks, identify rarely used dependencies and preserve route-level splitting."),
        ("Images", "Use responsive sizes, modern formats where possible, meaningful dimensions and lazy loading for below-the-fold media."),
        ("Data", "Avoid fetching a large collection when a filtered or paginated query is enough; use the existing cache intentionally."),
        ("Hosting", "Keep immutable cache headers for versioned assets and no-cache headers for HTML and release metadata."),
    ]),
    ("Appendix P Accessibility and Content Quality Checklist", "Accessibility is part of the website structure, not a final decoration. Every interactive control should have a visible or screen-reader label. Headings should follow a meaningful hierarchy. Link text should explain the destination. Forms should connect labels to inputs and show errors in context. Color should not be the only way to communicate state. Documents should be checked for readable titles and meaningful file names.", [
        ("Keyboard", "Navigate menus, filters, forms, dialogs and admin controls without a mouse."),
        ("Screen reader", "Confirm headings, landmarks, button names, link destinations, table headers and form errors."),
        ("Contrast", "Check body text, muted labels, status badges, amber approval states and dark hero surfaces."),
        ("Motion", "Respect reduced-motion preferences and avoid essential information being conveyed only through animation."),
        ("Documents", "Use descriptive names and provide both View and Download actions where a file is intended for public access."),
    ]),
    ("Appendix Q Release Verification Script", "A release should be verified in the same order each time so regressions are easier to identify. Start with the public home page, then test the changed route, then test a direct URL, then test the administrator path if the change is administrative. Finally check the release in a private or clean browser session to avoid confusing local state with production behavior.", [
        ("Step 1", "Open the public domain and confirm the page shell, logo, navigation and footer."),
        ("Step 2", "Open the changed route directly and verify the content, buttons, links and responsive layout."),
        ("Step 3", "Open the same route in a private session and confirm public/private behavior."),
        ("Step 4", "Sign in as an authorized administrator and verify the module's read and write behavior."),
        ("Step 5", "Check browser console errors, PDF opens, downloads, cache behavior and service-worker version."),
    ]),
    ("Appendix R Backup and Recovery Plan", "A content-driven school website needs a recovery plan for both code and data. Source code should be versioned. Firestore exports or equivalent backups should be scheduled according to the sensitivity and change rate of each collection. Public documents should be retained in an approved source folder and not only in a browser upload history. Recovery tests should use a non-production environment where possible.", [
        ("Code", "Keep source changes in version control and record the deployed release date."),
        ("Firestore", "Maintain a documented export and restore procedure for settings, content, applications and exam data."),
        ("Documents", "Keep approved PDFs and media in a controlled source library with revision names."),
        ("Access", "Maintain at least two approved administrators and a documented recovery path for authentication."),
        ("Incident", "Record what changed, when it changed, who approved the recovery and what was verified afterward."),
    ]),
    ("Appendix S Troubleshooting Guide", "Most incidents can be classified quickly if the symptom is mapped to the layer that owns it. A page that is blank may be a JavaScript build error, a route fallback problem or a data listener that never resolves. A page that shows old content may be cache, Sheets cache or a stale record. A denied write may be a missing admin record, a Firestore rule or an expired authentication token.", [
        ("Blank or broken page", "Check the browser console, build output, route registration and the first failing network request."),
        ("Old content", "Check publication state, source collection, Sheets cache, service worker and hosting release version."),
        ("Admin access denied", "Check Firebase Auth account, admins record, domain authorization, rules and session state."),
        ("PDF will not open", "Check the file path, file name, deployment inclusion, public permissions and browser response type."),
        ("Admission portal appears too early", "Check the admissionsPortal403 setting, portal host detection and the management approval state."),
    ]),
]

for title, intro, items in expanded:
    doc.add_page_break()
    heading(doc, title, 1)
    doc.add_paragraph(intro)
    for label, body in items:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(5)
        r = p.add_run(label + ". ")
        r.bold = True
        p.add_run(body)
    if len(items) >= 4:
        flow(doc, "Operational sequence", [
            "Identify owner -> confirm source -> validate change -> save or deploy",
            "        |             |                 |                |",
            "        +-------------+-----------------+----------------+",
            "                         verify public result and record outcome",
        ])

doc.save(OUT)
print(OUT)

