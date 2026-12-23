import os
import re
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    Response,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from db import AdminUser, Article, Category, Portfolio, db, init_db

app = Flask(__name__)

# Konfigurasi Keamanan & Database
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "ganti-secret-key-ini-saat-production-2026")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///software_house.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Proteksi Cookie Session
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("FLASK_ENV") == "production"

# Inisialisasi SQLAlchemy + Seed Data
init_db(app)


# ============================================================
# HELPERS & DECORATORS
# ============================================================
def slugify(text: str) -> str:
    """Ubah teks menjadi slug URL yang ramah SEO."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s-]+", "-", text)
    return text.strip("-") or "item"


def generate_unique_slug(model, title: str, existing_id=None) -> str:
    """Pastikan slug unik di dalam tabel."""
    base_slug = slugify(title)
    slug = base_slug
    counter = 1

    while True:
        query = model.query.filter_by(slug=slug)
        if existing_id is not None:
            query = query.filter(model.id != existing_id)
        if not query.first():
            return slug
        slug = f"{base_slug}-{counter}"
        counter += 1


def login_required(view_func):
    """Decorator untuk melindungi route admin menggunakan session."""
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("admin_id"):
            flash("Silakan login terlebih dahulu untuk mengakses panel admin.", "warning")
            return redirect(url_for("admin_login"))
        return view_func(*args, **kwargs)
    return wrapped_view


# Inject data global (tahun & daftar kategori) ke semua template
@app.context_processor
def inject_globals():
    return {
        "current_year": datetime.utcnow().year,
        "nav_categories": Category.query.order_by(Category.name.asc()).all(),
    }


# ============================================================
# PUBLIC ROUTES
# ============================================================
@app.route("/")
def index():
    active_category_slug = request.args.get("category", "").strip()
    categories = Category.query.order_by(Category.name.asc()).all()

    if active_category_slug:
        selected_cat = Category.query.filter_by(slug=active_category_slug).first()
        portfolios = (
            Portfolio.query.filter_by(category_id=selected_cat.id)
            .order_by(Portfolio.created_at.desc())
            .all()
            if selected_cat
            else []
        )
    else:
        portfolios = Portfolio.query.order_by(
            Portfolio.is_featured.desc(), Portfolio.created_at.desc()
        ).all()

    latest_articles = (
        Article.query.filter_by(is_published=True)
        .order_by(Article.created_at.desc())
        .limit(3)
        .all()
    )

    return render_template(
        "index.html",
        categories=categories,
        portfolios=portfolios,
        latest_articles=latest_articles,
        active_category_slug=active_category_slug,
    )


@app.route("/portfolio/<slug>")
def portfolio_detail(slug):
    portfolio = Portfolio.query.filter_by(slug=slug).first_or_404()
    related_portfolios = (
        Portfolio.query.filter(
            Portfolio.category_id == portfolio.category_id,
            Portfolio.id != portfolio.id,
        )
        .limit(3)
        .all()
    )
    tech_list = [t.strip() for t in (portfolio.tech_stack or "").split(",") if t.strip()]

    return render_template(
        "portfolio_detail.html",
        portfolio=portfolio,
        related_portfolios=related_portfolios,
        tech_list=tech_list,
    )


@app.route("/articles")
def articles():
    topic = request.args.get("topic", "").strip()
    query = Article.query.filter_by(is_published=True)

    if topic:
        query = query.filter_by(topic=topic)

    all_articles = query.order_by(Article.created_at.desc()).all()
    topics = [
        row[0]
        for row in db.session.query(Article.topic)
        .filter_by(is_published=True)
        .distinct()
        .all()
    ]

    return render_template(
        "articles.html",
        articles=all_articles,
        topics=topics,
        active_topic=topic,
    )


@app.route("/articles/<slug>")
def article_detail(slug):
    article = Article.query.filter_by(slug=slug, is_published=True).first_or_404()
    recent_articles = (
        Article.query.filter(Article.is_published.is_(True), Article.id != article.id)
        .order_by(Article.created_at.desc())
        .limit(4)
        .all()
    )
    return render_template(
        "article_detail.html",
        article=article,
        recent_articles=recent_articles,
    )


@app.route("/sitemap.xml")
def sitemap():
    """Generate sitemap XML dinamis untuk mendukung SEO."""
    base_url = request.url_root.rstrip("/")
    urls = [
        f"{base_url}{url_for('index')}",
        f"{base_url}{url_for('articles')}",
    ]

    for p in Portfolio.query.all():
        urls.append(f"{base_url}{url_for('portfolio_detail', slug=p.slug)}")

    for a in Article.query.filter_by(is_published=True).all():
        urls.append(f"{base_url}{url_for('article_detail', slug=a.slug)}")

    xml_items = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{xml_items}"
        "</urlset>"
    )
    return Response(xml, mimetype="application/xml")


# ============================================================
# ADMIN AUTH ROUTES
# ============================================================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_id"):
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin = AdminUser.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password_hash, password):
            session.clear()
            session["admin_id"] = admin.id
            session["admin_username"] = admin.username
            flash(f"Selamat datang kembali, {admin.username}!", "success")
            return redirect(url_for("admin_dashboard"))

        flash("Username atau password salah.", "error")

    return render_template("admin_login.html")


@app.route("/admin/logout", methods=["POST", "GET"])
def admin_logout():
    session.clear()
    flash("Anda telah keluar dari panel admin.", "success")
    return redirect(url_for("admin_login"))


# ============================================================
# ADMIN DASHBOARD & CRUD ROUTES
# ============================================================
@app.route("/admin")
@login_required
def admin_dashboard():
    categories = Category.query.order_by(Category.name.asc()).all()
    portfolios = Portfolio.query.order_by(Portfolio.created_at.desc()).all()
    articles = Article.query.order_by(Article.created_at.desc()).all()

    return render_template(
        "admin_dashboard.html",
        categories=categories,
        portfolios=portfolios,
        articles=articles,
    )


# --- CRUD Kategori ---
@app.route("/admin/category/add", methods=["POST"])
@login_required
def add_category():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    icon_name = request.form.get("icon_name", "layers").strip() or "layers"

    if not name:
        flash("Nama kategori wajib diisi.", "error")
        return redirect(url_for("admin_dashboard"))

    slug = generate_unique_slug(Category, name)
    category = Category(
        name=name,
        slug=slug,
        description=description,
        icon_name=icon_name,
    )
    db.session.add(category)
    db.session.commit()

    flash(f"Kategori '{name}' berhasil ditambahkan.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/category/delete/<int:cat_id>", methods=["POST"])
@login_required
def delete_category(cat_id):
    category = Category.query.get_or_404(cat_id)
    if category.portfolios:
        flash(
            f"Kategori '{category.name}' tidak dapat dihapus karena masih memiliki portofolio terkait.",
            "error",
        )
        return redirect(url_for("admin_dashboard"))

    db.session.delete(category)
    db.session.commit()
    flash(f"Kategori '{category.name}' berhasil dihapus.", "success")
    return redirect(url_for("admin_dashboard"))


# --- CRUD Portofolio ---
@app.route("/admin/portfolio/add", methods=["POST"])
@login_required
def add_portfolio():
    title = request.form.get("title", "").strip()
    category_id = request.form.get("category_id", type=int)
    client_name = request.form.get("client_name", "").strip() or "Internal / Confidential"
    summary = request.form.get("summary", "").strip()
    problem = request.form.get("problem", "").strip()
    solution = request.form.get("solution", "").strip()
    result_impact = request.form.get("result_impact", "").strip()
    tech_stack = request.form.get("tech_stack", "").strip()
    image_url = request.form.get("image_url", "").strip()
    demo_url = request.form.get("demo_url", "").strip()
    is_featured = request.form.get("is_featured") == "on"

    if not title or not summary or not category_id:
        flash("Judul, kategori, dan ringkasan portofolio wajib diisi.", "error")
        return redirect(url_for("admin_dashboard"))

    if not Category.query.get(category_id):
        flash("Kategori yang dipilih tidak valid.", "error")
        return redirect(url_for("admin_dashboard"))

    portfolio = Portfolio(
        title=title,
        slug=generate_unique_slug(Portfolio, title),
        category_id=category_id,
        client_name=client_name,
        summary=summary,
        problem=problem,
        solution=solution,
        result_impact=result_impact,
        tech_stack=tech_stack,
        image_url=image_url or None,
        demo_url=demo_url or None,
        is_featured=is_featured,
    )
    db.session.add(portfolio)
    db.session.commit()

    flash(f"Portofolio '{title}' berhasil ditambahkan.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/portfolio/delete/<int:port_id>", methods=["POST"])
@login_required
def delete_portfolio(port_id):
    portfolio = Portfolio.query.get_or_404(port_id)
    db.session.delete(portfolio)
    db.session.commit()
    flash(f"Portofolio '{portfolio.title}' berhasil dihapus.", "success")
    return redirect(url_for("admin_dashboard"))


# --- CRUD Artikel SEO ---
@app.route("/admin/article/add", methods=["POST"])
@login_required
def add_article():
    title = request.form.get("title", "").strip()
    meta_description = request.form.get("meta_description", "").strip()
    topic = request.form.get("topic", "Engineering").strip() or "Engineering"
    author = request.form.get("author", "Engineering Team").strip() or "Engineering Team"
    cover_url = request.form.get("cover_url", "").strip()
    content = request.form.get("content", "").strip()
    is_published = request.form.get("is_published") == "on"

    if not title or not meta_description or not content:
        flash("Judul, meta description (SEO), dan isi artikel wajib diisi.", "error")
        return redirect(url_for("admin_dashboard"))

    article = Article(
        title=title,
        slug=generate_unique_slug(Article, title),
        meta_description=meta_description,
        topic=topic,
        author=author,
        cover_url=cover_url or None,
        content=content,
        is_published=is_published,
    )
    db.session.add(article)
    db.session.commit()

    flash(f"Artikel '{title}' berhasil disimpan.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/article/toggle/<int:art_id>", methods=["POST"])
@login_required
def toggle_article(art_id):
    article = Article.query.get_or_404(art_id)
    article.is_published = not article.is_published
    db.session.commit()
    status_label = "dipublikasikan" if article.is_published else "disimpan sebagai draft"
    flash(f"Artikel '{article.title}' berhasil {status_label}.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/article/delete/<int:art_id>", methods=["POST"])
@login_required
def delete_article(art_id):
    article = Article.query.get_or_404(art_id)
    db.session.delete(article)
    db.session.commit()
    flash(f"Artikel '{article.title}' berhasil dihapus.", "success")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)