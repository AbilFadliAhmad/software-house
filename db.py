from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

db = SQLAlchemy()


class AdminUser(db.Model):
    __tablename__ = "admin_users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    icon_name = db.Column(db.String(50), default="layers")  # Nama ikon Lucide

    # Relasi satu-ke-banyak ke Portfolio
    portfolios = db.relationship("Portfolio", backref="category", lazy=True)


class Portfolio(db.Model):
    __tablename__ = "portfolios"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False)
    client_name = db.Column(db.String(120), default="Internal / Confidential")
    summary = db.Column(db.String(300), nullable=False)
    problem = db.Column(db.Text, nullable=True)
    solution = db.Column(db.Text, nullable=True)
    result_impact = db.Column(db.String(255), nullable=True)
    tech_stack = db.Column(db.String(255), nullable=True)  # Pisahkan dengan koma
    image_url = db.Column(db.String(500), nullable=True)
    demo_url = db.Column(db.String(500), nullable=True)
    is_featured = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)


class Article(db.Model):
    __tablename__ = "articles"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    meta_description = db.Column(db.String(300), nullable=False)  # Untuk SEO
    topic = db.Column(db.String(80), default="Engineering")
    author = db.Column(db.String(100), default="Engineering Team")
    cover_url = db.Column(db.String(500), nullable=True)
    content = db.Column(db.Text, nullable=False)
    is_published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def init_db(app):
    """Inisialisasi SQLite dan buat seed data awal jika database masih kosong."""
    db.init_app(app)

    with app.app_context():
        db.create_all()

        # 1. Buat akun admin default jika belum ada
        if not AdminUser.query.filter_by(username="admin").first():
            default_admin = AdminUser(
                username="admin",
                password_hash=generate_password_hash("admin123"),  # Segera ganti saat production
            )
            db.session.add(default_admin)

        # 2. Seed kategori awal yang siap ditambah kapan saja
        if Category.query.count() == 0:
            default_categories = [
                Category(
                    name="Web Application",
                    slug="web-application",
                    description="Sistem web skalabel, dashboard bisnis, dan e-commerce custom.",
                    icon_name="globe",
                ),
                Category(
                    name="Android & Mobile",
                    slug="android-mobile",
                    description="Aplikasi mobile responsif untuk operasional lapangan dan pelanggan.",
                    icon_name="smartphone",
                ),
                Category(
                    name="Desktop App",
                    slug="desktop-app",
                    description="Aplikasi desktop performa tinggi untuk monitoring dan otomasi internal.",
                    icon_name="monitor",
                ),
                Category(
                    name="AI Automation",
                    slug="ai-automation",
                    description="Integrasi LLM, chatbot RAG internal, dan otomasi alur kerja cerdas.",
                    icon_name="sparkles",
                ),
            ]
            db.session.add_all(default_categories)
            db.session.commit()

        # 3. Seed 2 portofolio contoh agar tampilan langsung hidup
        if Portfolio.query.count() == 0:
            web_cat = Category.query.filter_by(slug="web-application").first()
            ai_cat = Category.query.filter_by(slug="ai-automation").first()

            samples = [
                Portfolio(
                    title="Auto-Deploy VPS Platform",
                    slug="auto-deploy-vps-platform",
                    client_name="Enterprise DevOps",
                    summary="Dashboard otomatisasi deployment repository GitHub ke VPS dengan konfigurasi Nginx, systemd, dan masking .env.",
                    problem="Proses deployment manual memakan waktu lama, rawan human error, dan sulit dilacak saat terjadi rollback.",
                    solution="Membangun platform deployment berbasis Python & Flask yang mengotomatisasi Nginx reverse proxy, log Grafana Loki, serta deteksi aplikasi eksisting.",
                    result_impact="Waktu rilis turun dari 30 menit menjadi di bawah 2 menit.",
                    tech_stack="Python, Flask, Nginx, systemd, Grafana Loki",
                    image_url="https://images.unsplash.com/photo-1555066931-4365d14bab8c?auto=format&fit=crop&w=1000&q=80",
                    demo_url="#",
                    is_featured=True,
                    category_id=web_cat.id,
                ),
                Portfolio(
                    title="Enterprise RAG Knowledge Assistant",
                    slug="enterprise-rag-knowledge-assistant",
                    client_name="Internal Operations",
                    summary="Chatbot AI berbasis dokumen internal dengan kontrol akses peran (RBAC) dan sitasi sumber otomatis.",
                    problem="Tim operasional kesulitan mencari data akurat dari ratusan dokumen PDF, spreadsheet, dan database SQL.",
                    solution="Mengintegrasikan pipeline ingestion multi-sumber dengan vector database ChromaDB dan LLM embedding.",
                    result_impact="Pencarian informasi internal 5x lebih cepat dengan jawaban yang dapat diverifikasi.",
                    tech_stack="Python, Flask, ChromaDB, Gemini API, Pandas",
                    image_url="https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=1000&q=80",
                    demo_url="#",
                    is_featured=True,
                    category_id=ai_cat.id,
                ),
            ]
            db.session.add_all(samples)

        # 4. Seed 1 artikel SEO contoh
        if Article.query.count() == 0:
            sample_article = Article(
                title="Arsitektur RAG Aman untuk Chatbot Internal Perusahaan",
                slug="arsitektur-rag-aman-chatbot-internal-perusahaan",
                meta_description="Panduan membangun chatbot AI RAG yang akurat, memiliki sitasi sumber, dan menerapkan kontrol akses berbasis peran untuk data perusahaan.",
                topic="AI Automation",
                author="Engineering Team",
                cover_url="https://images.unsplash.com/photo-1620712943543-bcc4688e7485?auto=format&fit=crop&w=1000&q=80",
                content=(
                    "Banyak perusahaan ingin mengadopsi AI untuk mempercepat akses dokumen internal, "
                    "tetapi khawatir soal halusinasi jawaban dan kebocoran data sensitif.\n\n"
                    "Kunci utamanya ada pada tiga lapisan: pemisahan hak akses sebelum proses retrieval (RBAC), "
                    "penyimpanan embedding yang terisolasi di vector database, serta kewajiban menampilkan sitasi sumber "
                    "pada setiap jawaban yang dihasilkan.\n\n"
                    "Dengan pendekatan ini, tim non-teknis maupun manajemen bisa memverifikasi setiap angka dan kebijakan "
                    "secara langsung tanpa mengorbankan keamanan informasi."
                ),
                is_published=True,
            )
            db.session.add(sample_article)

        db.session.commit()