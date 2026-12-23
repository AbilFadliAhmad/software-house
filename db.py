from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, text
from werkzeug.security import generate_password_hash

db = SQLAlchemy()


def utcnow():
    return datetime.now(timezone.utc)


class AdminUser(db.Model):
    __tablename__ = "admin_users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)


class Category(db.Model):
    """Kategori untuk portofolio & tab layanan utama (Development, Marketing, Jual Aplikasi)."""
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    icon_name = db.Column(db.String(50), default="layers")  # Nama ikon Lucide
    sort_order = db.Column(db.Integer, default=0)

    # Kolom sketsa / coretan blueprint per kategori (panel kanan #layanan)
    sketch_label = db.Column(db.String(80), default="SKETCH / BLUEPRINT")   # Misal: SKETCH / DEV WIREFRAME
    sketch_badge = db.Column(db.String(40), default="HAND-DRAWN")           # Misal: HAND-DRAWN / ROI FOCUSED
    sketch_prompt = db.Column(db.Text, nullable=True)                       # Prompt asli untuk generate ulang via Gemini
    sketch_svg = db.Column(db.Text, nullable=True)                          # Kode <svg viewBox="0 0 280 210">...</svg>
    sketch_quote = db.Column(db.String(300), nullable=True)                 # Kutipan font-hand di bawah sketsa
    cta_label = db.Column(db.String(80), default="Diskusikan Kebutuhan Anda")  # Teks tombol CTA

    portfolios = db.relationship("Portfolio", backref="category", lazy=True)
    services = db.relationship("ServiceItem", backref="category", lazy=True)


class ServiceItem(db.Model):
    """Sub-layanan di dalam tab 02 / Kategori Layanan (DEV-01, MKT-01, APP-01, dst)."""
    __tablename__ = "service_items"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), nullable=False)        # Misal: DEV-01
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon_name = db.Column(db.String(50), default="code-2")
    sort_order = db.Column(db.Integer, default=0)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)


class ProcessStep(db.Model):
    """4 Kertas tempel di papan pinboard (04 / Dari Coretan ke Produksi)."""
    __tablename__ = "process_steps"

    id = db.Column(db.Integer, primary_key=True)
    step_number = db.Column(db.String(10), nullable=False)   # 01, 02, 03, 04
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    hand_note = db.Column(db.String(80), nullable=True)      # Misal: bedah masalah
    tag_label = db.Column(db.String(80), nullable=True)      # Misal: discovery
    pin_color = db.Column(db.String(20), default="red")      # red, green, yellow, blue
    sort_order = db.Column(db.Integer, default=0)


class Portfolio(db.Model):
    """Highlight Karya Terpilih (03 / Carousel)."""
    __tablename__ = "portfolios"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False)
    badge_label = db.Column(db.String(60), default="CASE STUDY")  # Misal: DEVOPS AUTOMATION
    hand_note = db.Column(db.String(120), nullable=True)          # Catatan tulisan tangan di foto
    client_name = db.Column(db.String(120), default="Internal / Confidential")
    summary = db.Column(db.String(350), nullable=False)
    problem = db.Column(db.Text, nullable=True)
    solution = db.Column(db.Text, nullable=True)
    result_impact = db.Column(db.String(255), nullable=True)
    tech_stack = db.Column(db.String(255), nullable=True)         # Pisahkan dengan koma
    image_url = db.Column(db.String(500), nullable=True)
    demo_url = db.Column(db.String(500), nullable=True)
    is_featured = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)


class Testimonial(db.Model):
    """Suara Klien & Partner (05 / Carousel)."""
    __tablename__ = "testimonials"

    id = db.Column(db.Integer, primary_key=True)
    client_name = db.Column(db.String(120), nullable=False)
    client_role = db.Column(db.String(150), nullable=False)       # Misal: CTO — Mandala Logistik
    initials = db.Column(db.String(5), nullable=False)            # Misal: RA
    quote = db.Column(db.Text, nullable=False)
    hand_note = db.Column(db.String(120), nullable=True)          # Misal: waktu rilis turun drastis!
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)


class ClientLogo(db.Model):
    """Logo Klien di Marquee (Dipercaya Oleh Pemimpin Industri)."""
    __tablename__ = "client_logos"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    icon_name = db.Column(db.String(50), default="hexagon")
    sort_order = db.Column(db.Integer, default=0)


class Article(db.Model):
    """Monograph & Catatan Teknis SEO (06)."""
    __tablename__ = "articles"

    id = db.Column(db.Integer, primary_key=True)
    issue_number = db.Column(db.String(20), default="ISSUE #01")
    read_time = db.Column(db.String(30), default="5 MNT BACA")
    title = db.Column(db.String(180), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    meta_description = db.Column(db.String(300), nullable=False)
    topic = db.Column(db.String(80), default="Engineering")
    author = db.Column(db.String(100), default="Engineering Team")
    cover_url = db.Column(db.String(500), nullable=True)
    content = db.Column(db.Text, nullable=False)
    is_published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)


class ConsultationRequest(db.Model):
    """Leads dari modal konsultasi SweetAlert2 di index.html."""
    __tablename__ = "consultation_requests"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    service = db.Column(db.String(120), nullable=False)
    contact = db.Column(db.String(150), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow)

DEFAULT_CATEGORY_SKETCHES = {
    "dev": {
        "sketch_label": "SKETCH / DEV WIREFRAME",
        "sketch_badge": "HAND-DRAWN",
        "sketch_prompt": (
            "Wireframe jendela browser sederhana dengan sidebar kiri, "
            "grafik garis naik di kanan atas, serta dua kotak bertuliskan "
            "API Fast dan Zero Bug."
        ),
        "sketch_quote": (
            "Arsitektur jelek bikin bisnis mandek. Kami bangun fondasi "
            "yang siap digas sejak hari pertama."
        ),
        "cta_label": "Diskusikan Proyek Dev",
        "sketch_svg": """<svg viewBox="0 0 280 210" class="w-full h-auto" fill="none">
  <path d="M14 18 C80 14, 200 16, 266 20 C268 78, 266 150, 264 192 C192 196, 86 194, 16 190 C12 132, 12 72, 14 18 Z" stroke="#7DD3FC" stroke-width="1.8" stroke-linecap="round"/>
  <line x1="14" y1="42" x2="266" y2="40" stroke="#38BDF8" stroke-width="1.5" stroke-dasharray="4 3"/>
  <circle cx="28" cy="30" r="3" stroke="#38BDF8" stroke-width="1.5"/>
  <circle cx="40" cy="30" r="3" stroke="#7DD3FC" stroke-width="1.5"/>
  <circle cx="52" cy="30" r="3" stroke="#7DD3FC" stroke-width="1.5"/>
  <rect x="24" y="54" width="52" height="122" rx="4" stroke="#7DD3FC" stroke-width="1.3" stroke-dasharray="5 3"/>
  <line x1="32" y1="70" x2="66" y2="70" stroke="#38BDF8" stroke-width="2"/>
  <line x1="32" y1="86" x2="60" y2="86" stroke="#7DD3FC" stroke-width="1.5"/>
  <line x1="32" y1="102" x2="64" y2="102" stroke="#7DD3FC" stroke-width="1.5"/>
  <path d="M90 56 H252 V102 H90 Z" stroke="#38BDF8" stroke-width="1.5" fill="rgba(56,189,248,0.08)"/>
  <path d="M98 92 L126 76 L154 84 L188 64 L224 72 L244 60" stroke="#7DD3FC" stroke-width="2" class="flow-dash"/>
  <rect x="90" y="114" width="76" height="62" rx="4" stroke="#7DD3FC" stroke-width="1.4"/>
  <rect x="176" y="114" width="76" height="62" rx="4" stroke="#7DD3FC" stroke-width="1.4"/>
  <text x="128" y="148" text-anchor="middle" fill="#7DD3FC" font-family="Caveat, cursive" font-size="16">API Fast</text>
  <text x="214" y="148" text-anchor="middle" fill="#38BDF8" font-family="Caveat, cursive" font-size="16">Zero Bug</text>
</svg>""",
    },
    "marketing": {
        "sketch_label": "SKETCH / GROWTH FUNNEL",
        "sketch_badge": "ROI FOCUSED",
        "sketch_prompt": (
            "Diagram corong marketing funnel 3 tingkat dari atas ke bawah: "
            "Traffic & SEO, Qualified Leads, dan Closing!"
        ),
        "sketch_quote": (
            "Produk hebat tanpa distribusi hanya akan diam di server. "
            "Kami bantu menangkan perhatian pasar."
        ),
        "cta_label": "Konsultasi Strategi Growth",
        "sketch_svg": """<svg viewBox="0 0 280 200" class="w-full h-auto" fill="none">
  <path d="M24 24 L256 26 L214 78 L66 76 Z" stroke="#7DD3FC" stroke-width="1.8" fill="rgba(125,211,252,0.08)"/>
  <text x="140" y="56" text-anchor="middle" fill="#F8FAFC" font-family="Caveat, cursive" font-size="19">Traffic &amp; SEO</text>
  <path d="M72 88 L208 90 L182 134 L98 132 Z" stroke="#38BDF8" stroke-width="1.8" fill="rgba(56,189,248,0.12)"/>
  <text x="140" y="116" text-anchor="middle" fill="#FFFFFF" font-family="Caveat, cursive" font-size="18">Qualified Leads</text>
  <path d="M104 144 L176 144 L162 182 L118 182 Z" stroke="#38BDF8" stroke-width="2" fill="rgba(56,189,248,0.22)"/>
  <text x="140" y="168" text-anchor="middle" fill="#7DD3FC" font-family="Caveat, cursive" font-size="17">Closing!</text>
</svg>""",
    },
    "apps": {
        "sketch_label": "SKETCH / READY TO SHIP",
        "sketch_badge": "LIVE DEMO",
        "sketch_prompt": (
            "Kotak paket isometrik sederhana dengan garis putus-putus, "
            "label Siap Pakai di atas dan teks INSTALL -> REBRAND -> JALAN di bawah."
        ),
        "sketch_quote": (
            "Tidak perlu mulai dari nol jika solusi terujinya sudah siap "
            "langsung dijalankan minggu ini."
        ),
        "cta_label": "Minta Akses Live Demo",
        "sketch_svg": """<svg viewBox="0 0 280 190" class="w-full h-auto" fill="none">
  <path d="M140 24 L218 62 L140 100 L62 62 Z" stroke="#38BDF8" stroke-width="2" fill="rgba(56,189,248,0.12)"/>
  <path d="M62 62 V132 L140 170 V100" stroke="#7DD3FC" stroke-width="1.8"/>
  <path d="M218 62 V132 L140 170" stroke="#7DD3FC" stroke-width="1.8"/>
  <path d="M102 42 L180 80" stroke="#7DD3FC" stroke-width="1.5" stroke-dasharray="4 3"/>
  <text x="140" y="68" text-anchor="middle" fill="#FFFFFF" font-family="Caveat, cursive" font-size="18">Siap Pakai</text>
  <text x="140" y="186" text-anchor="middle" fill="#38BDF8" font-family="JetBrains Mono, monospace" font-size="9">INSTALL &rarr; REBRAND &rarr; JALAN</text>
</svg>""",
    },
}

def init_db(app):
    """Inisialisasi SQLite dan buat seed data awal sesuai tampilan index_2.html."""
    db.init_app(app)

    with app.app_context():
        db.create_all()

        # 1. Admin default
        if not AdminUser.query.filter_by(username="admin").first():
            db.session.add(
                AdminUser(
                    username="admin",
                    password_hash=generate_password_hash("admin123"),  # Segera ganti di produksi
                )
            )

        # 2. Kategori utama (dipakai untuk tab layanan & filter portofolio)
        if Category.query.count() == 0:
            db.session.add_all([
                Category(
                    name="Development",
                    slug="dev",
                    description="Web App, Android, Desktop, AI Automation & DevOps.",
                    icon_name="code-2",
                    sort_order=1,
                ),
                Category(
                    name="Marketing & Growth",
                    slug="marketing",
                    description="SEO Teknis, Performance Ads, Branding & Funnel.",
                    icon_name="trending-up",
                    sort_order=2,
                ),
                Category(
                    name="Jual Aplikasi Siap Pakai",
                    slug="apps",
                    description="Lisensi aplikasi siap produksi & white-label.",
                    icon_name="package-check",
                    sort_order=3,
                ),
            ])
            db.session.commit()

        # 2b. Isi sketsa default untuk kategori bawaan yang belum punya coretan
        for slug, sketch_data in DEFAULT_CATEGORY_SKETCHES.items():
            cat = Category.query.filter_by(slug=slug).first()
            if cat and not cat.sketch_svg:
                cat.sketch_label = sketch_data["sketch_label"]
                cat.sketch_badge = sketch_data["sketch_badge"]
                cat.sketch_prompt = sketch_data["sketch_prompt"]
                cat.sketch_svg = sketch_data["sketch_svg"]
                cat.sketch_quote = sketch_data["sketch_quote"]
                cat.cta_label = sketch_data["cta_label"]
        db.session.commit()

        # 3. Sub-layanan (tab 02 di index_2.html)
        if ServiceItem.query.count() == 0:
            cat_dev = Category.query.filter_by(slug="dev").first()
            cat_mkt = Category.query.filter_by(slug="marketing").first()
            cat_apps = Category.query.filter_by(slug="apps").first()

            items = [
                # Development
                ServiceItem(code="DEV-01", title="Web App & Sistem Custom", icon_name="globe", sort_order=1, category_id=cat_dev.id,
                            description="Dashboard operasional, ERP, e-commerce skala besar, hingga SaaS multi-tenant dengan arsitektur bersih yang siap menampung ribuan transaksi."),
                ServiceItem(code="DEV-02", title="Aplikasi Android & Mobile", icon_name="smartphone", sort_order=2, category_id=cat_dev.id,
                            description="Aplikasi lapangan real-time, absensi GPS, POS mobile, hingga platform pelanggan dengan notifikasi instan dan performa ringan."),
                ServiceItem(code="DEV-03", title="Aplikasi Desktop & Monitoring", icon_name="monitor", sort_order=3, category_id=cat_dev.id,
                            description="Software lokal berperforma tinggi untuk kontrol laboratorium komputer, kasir offline-first, hingga monitoring perangkat real-time via WebSocket."),
                ServiceItem(code="DEV-04", title="AI Automation, RAG & DevOps", icon_name="sparkles", sort_order=4, category_id=cat_dev.id,
                            description="Chatbot AI berbasis dokumen internal dengan kontrol akses peran (RBAC), otomasi pipeline CI/CD, Docker, dan deployment VPS tanpa downtime."),
                # Marketing
                ServiceItem(code="MKT-01", title="SEO Teknis & Konten Otoritas", icon_name="search", sort_order=1, category_id=cat_mkt.id,
                            description="Optimasi kecepatan Core Web Vitals, arsitektur schema, riset kata kunci high-intent, dan produksi artikel teknis yang konsisten membawa trafik organik."),
                ServiceItem(code="MKT-02", title="Performance Ads & Funnel", icon_name="megaphone", sort_order=2, category_id=cat_mkt.id,
                            description="Eksekusi kampanye Meta Ads & Google Ads berbasis data konversi nyata, lengkap dengan landing page berkecepatan tinggi."),
                ServiceItem(code="MKT-03", title="Brand Positioning & Copywriting", icon_name="pen-tool", sort_order=3, category_id=cat_mkt.id,
                            description="Merumuskan pesan produk yang tajam, berbeda dari kompetitor, dan langsung mendorong calon klien mengambil keputusan."),
                ServiceItem(code="MKT-04", title="Analytics & Conversion Audit", icon_name="bar-chart-3", sort_order=4, category_id=cat_mkt.id,
                            description="Pelacakan perilaku pengguna secara presisi untuk menutup kebocoran funnel dan melipatgandakan rasio closing."),
                # Jual Aplikasi
                ServiceItem(code="APP-01", title="DeployIn — Auto-Deploy VPS", icon_name="rocket", sort_order=1, category_id=cat_apps.id,
                            description="Platform otomasi deployment repo ke VPS lengkap dengan konfigurasi Nginx, systemd, rollback instan, dan masking .env otomatis."),
                ServiceItem(code="APP-02", title="RAG Knowledge Bot Enterprise", icon_name="bot", sort_order=2, category_id=cat_apps.id,
                            description="Asisten AI internal siap pakai yang membaca PDF, dokumen, dan database SQL Anda dengan sitasi sumber wajib dan filter hak akses."),
                ServiceItem(code="APP-03", title="LabMonitor — Kontrol PC", icon_name="monitor-check", sort_order=3, category_id=cat_apps.id,
                            description="Aplikasi desktop untuk sekolah & kampus: kunci/buka PC klien massal, pantau kesehatan perangkat, dan distribusi URL serentak real-time."),
                ServiceItem(code="APP-04", title="Lisensi E-Commerce & White-Label", icon_name="shopping-bag", sort_order=4, category_id=cat_apps.id,
                            description="Paket aplikasi toko online & manajemen properti siap branding ulang (white-label), hemat waktu pengembangan hingga berbulan-bulan."),
            ]
            db.session.add_all(items)

        # 4. Langkah Proses Kerja (04 / Papan Pinboard)
        if ProcessStep.query.count() == 0:
            db.session.add_all([
                ProcessStep(step_number="01", title="Riset & Coretan Awal", hand_note="bedah masalah", tag_label="discovery", pin_color="red", sort_order=1,
                            description="Kami membedah akar masalah bisnis Anda, bukan sekadar mencatat daftar fitur. Hasilnya: peta sistem dan prioritas yang tajam."),
                ProcessStep(step_number="02", title="Arsitektur & Prototipe", hand_note="fondasi kuat", tag_label="blueprint", pin_color="green", sort_order=2,
                            description="Merancang skema database, keamanan API, dan alur antarmuka interaktif sehingga Anda bisa menguji arah produk lebih cepat."),
                ProcessStep(step_number="03", title="Engineering & Uji Beban", hand_note="eksekusi penuh", tag_label="build & qa", pin_color="yellow", sort_order=3,
                            description="Kode ditulis rapi, terdokumentasi, dan diuji pada skenario dunia nyata untuk memastikan kecepatan serta ketahanan saat trafik melonjak."),
                ProcessStep(step_number="04", title="Deploy & Scale Growth", hand_note="gas produksi!", tag_label="live & scale ✓", pin_color="blue", sort_order=4,
                            description="Peluncuran otomatis ke server produksi, pemantauan log real-time, serta dukungan strategi SEO & marketing agar produk langsung menghasilkan."),
            ])

        # 5. Portofolio Highlight (03 / Carousel)
        if Portfolio.query.count() == 0:
            cat_dev = Category.query.filter_by(slug="dev").first()
            db.session.add_all([
                Portfolio(
                    title="DeployIn — Auto-Deploy VPS",
                    slug="deployin-auto-deploy-vps",
                    badge_label="DEVOPS AUTOMATION",
                    hand_note="rilis 30 mnt → 2 mnt!",
                    client_name="Enterprise DevOps",
                    summary="Platform otomasi deployment Flask langsung dari link GitHub ke VPS. Dilengkapi setup Nginx & systemd otomatis, rollback satu klik, masking .env, dan notifikasi error real-time via Grafana Loki.",
                    result_impact="15x lebih cepat rilis",
                    tech_stack="Python, Flask, Nginx, Grafana Loki",
                    image_url="https://images.unsplash.com/photo-1555066931-4365d14bab8c?auto=format&fit=crop&w=1000&q=80",
                    demo_url="#",
                    is_featured=True,
                    category_id=cat_dev.id,
                ),
                Portfolio(
                    title="Enterprise RAG Knowledge Bot",
                    slug="enterprise-rag-knowledge-bot",
                    badge_label="AI & DATA",
                    hand_note="nol halusinasi + wajib sitasi",
                    client_name="Internal Operations",
                    summary="Asisten AI internal yang menyerap dokumen PDF, hasil web scraping, hingga database SQL. Menerapkan filter hak akses berbasis peran (RBAC), ekspor laporan Google Docs, dan sitasi sumber di setiap jawaban.",
                    result_impact="Riset internal 5x lebih cepat",
                    tech_stack="ChromaDB, Gemini API, Pandas, Flask",
                    image_url="https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=1000&q=80",
                    demo_url="#",
                    is_featured=True,
                    category_id=cat_dev.id,
                ),
                Portfolio(
                    title="LabMonitor — Desktop Control",
                    slug="labmonitor-desktop-control",
                    badge_label="DESKTOP APP",
                    hand_note="kendali puluhan PC serentak",
                    client_name="Computer Lab",
                    summary="Aplikasi desktop real-time berbasis WebSocket untuk laboratorium komputer. Mendukung kunci/buka layar klien massal, pantau kesehatan perangkat, dan peluncuran URL serentak dalam hitungan milidetik.",
                    result_impact="Latensi kontrol <100ms",
                    tech_stack="Python, PyQt6, WebSocket, Inno Setup",
                    image_url="https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1000&q=80",
                    demo_url="#",
                    is_featured=True,
                    category_id=cat_dev.id,
                ),
                Portfolio(
                    title="High-Speed E-Commerce Suite",
                    slug="high-speed-ecommerce-suite",
                    badge_label="WEB PLATFORM",
                    hand_note="pencarian instan + live chat",
                    client_name="Multi-Inventory Retail",
                    summary="Platform perdagangan multi-inventori yang menggabungkan antarmuka cepat Next.js, backend NestJS terstruktur, pencarian kilat Manticore, dan obrolan pelanggan real-time via WebSocket.",
                    result_impact="Search query <50ms",
                    tech_stack="Next.js, NestJS, Manticore, PostgreSQL",
                    image_url="https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=1000&q=80",
                    demo_url="#",
                    is_featured=True,
                    category_id=cat_dev.id,
                ),
            ])

        # 6. Testimoni (05 / Carousel)
        if Testimonial.query.count() == 0:
            db.session.add_all([
                Testimonial(
                    client_name="Raka Aditya",
                    client_role="CTO — Mandala Logistik",
                    initials="RA",
                    quote="Tim NusaByte tidak cuma jago ngoding. Saat sistem deployment kami berantakan dan bikin rilis tersendat tiap minggu, mereka datang bawa sketsa solusi nyata. Sekarang deploy cukup satu klik.",
                    hand_note="waktu rilis turun drastis!",
                    sort_order=1,
                ),
                Testimonial(
                    client_name="Nadia Pramesti",
                    client_role="VP Operations — Karsa Energi",
                    initials="NP",
                    quote="Chatbot RAG yang mereka bangun akhirnya bikin tim operasional berhenti bongkar ratusan PDF manual. Yang paling kami suka: setiap jawaban ada sitasi sumbernya dan hak aksesnya ketat.",
                    hand_note="nol halusinasi, data aman",
                    sort_order=2,
                ),
                Testimonial(
                    client_name="Bagas Santoso",
                    client_role="Founder — Artha Properti",
                    initials="BS",
                    quote="Dari pembangunan platform web sampai strategi SEO teknisnya ditangani serius. Bukan janji manis di awal, progresnya transparan dan hasil trafiknya benar-benar terasa ke leads.",
                    hand_note="leads organik naik konsisten",
                    sort_order=3,
                ),
            ])

        # 7. Logo Klien Marquee
        if ClientLogo.query.count() == 0:
            db.session.add_all([
                ClientLogo(name="Mandala Logistik", icon_name="hexagon", sort_order=1),
                ClientLogo(name="Artha Properti", icon_name="layers", sort_order=2),
                ClientLogo(name="Karsa Energi", icon_name="zap", sort_order=3),
                ClientLogo(name="Nusantara Edu", icon_name="globe-2", sort_order=4),
                ClientLogo(name="Sentra Medika", icon_name="shield", sort_order=5),
                ClientLogo(name="Vertex Retail", icon_name="cpu", sort_order=6),
            ])

        # 8. Artikel Monograph SEO (06)
        if Article.query.count() == 0:
            db.session.add_all([
                Article(
                    issue_number="ISSUE #14",
                    read_time="6 MNT BACA",
                    title="Arsitektur RAG Aman: Mengapa Sitasi & RBAC Wajib untuk Chatbot Perusahaan",
                    slug="arsitektur-rag-aman-sitasi-rbac-chatbot-perusahaan",
                    meta_description="Membedah tiga lapisan perlindungan data sebelum dokumen internal masuk ke vector database dan diproses oleh LLM.",
                    topic="AI & RAG",
                    author="Engineering Team",
                    content="Banyak perusahaan ingin mengadopsi AI untuk mempercepat akses dokumen internal, tetapi khawatir soal halusinasi jawaban dan kebocoran data sensitif.\n\nKunci utamanya ada pada tiga lapisan: pemisahan hak akses sebelum proses retrieval (RBAC), penyimpanan embedding yang terisolasi di vector database, serta kewajiban menampilkan sitasi sumber pada setiap jawaban.",
                    is_published=True,
                ),
                Article(
                    issue_number="ISSUE #13",
                    read_time="5 MNT BACA",
                    title="Memangkas Waktu Deploy VPS dari 30 Menit Jadi 2 Menit Tanpa Drama",
                    slug="memangkas-waktu-deploy-vps-tanpa-drama",
                    meta_description="Strategi otomasi Nginx reverse proxy, layanan systemd, masking secret .env, dan pemantauan log real-time.",
                    topic="DEVOPS",
                    author="Engineering Team",
                    content="Deployment manual rawan human error dan memakan waktu.\n\nDengan menggabungkan otomasi konfigurasi Nginx, unit systemd, masking .env otomatis, dan streaming log terstruktur ke Grafana Loki, proses rilis menjadi cepat, konsisten, dan aman.",
                    is_published=True,
                ),
                Article(
                    issue_number="ISSUE #12",
                    read_time="4 MNT BACA",
                    title="Kenapa Software House Wajib Menulis Studi Kasus Teknis untuk Menarik Klien B2B",
                    slug="studi-kasus-teknis-menarik-klien-b2b",
                    meta_description="Cara mengubah dokumentasi proyek harian menjadi aset long-tail keyword yang membangun otoritas dan mendatangkan leads.",
                    topic="SEO & GROWTH",
                    author="Engineering Team",
                    content="Klien B2B tidak hanya mencari janji manis di landing page, mereka mencari bukti kompetensi teknis.\n\nStudi kasus yang terstruktur membantu mesin pencari maupun calon klien memahami kualitas arsitektur yang Anda bangun.",
                    is_published=True,
                ),
            ])

        db.session.commit()