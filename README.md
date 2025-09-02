
# Auto Import Profit System — Pro Template

هيكل احترافي جاهز (FastAPI + SQLAlchemy) مع دعم Postgres وDocker، ويتضمن نفس منطق الحسابات (USD/LYD، Margin/ROI، التعادل، سعر مستهدف).

## طريقتان للتشغيل

### 1) تشغيل سريع على iPad عبر GitHub Codespaces
1. ارفع هذا القالب إلى مستودع على GitHub.
2. أنشئ Codespace.
3. في الطرفية:
   ```bash
   pip install -r requirements.txt
   echo "DATABASE_URL=sqlite:///./data.db" > .env
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
4. افتح الرابط وأضف `/docs` للتجربة.

### 2) تشغيل باستخدم Docker + Postgres (محليًا أو على سيرفر)
1. انسخ `.env.example` إلى `.env` وعدّل `DATABASE_URL` إذا رغبت.
2. ثم:
   ```bash
   docker compose up --build
   ```
3. الواجهة التفاعلية على `http://localhost:8000/docs`.

## أهم الواجهات
- `POST /vehicles/intake` — إنشاء مركبة وجلب مواصفات VIN من vPIC.
- `POST /vehicles/{id}/costs` — إضافة أسطر التكاليف.
- `PUT /vehicles/{id}/fx` — تحديث سعر الصرف للسيارة.
- `POST /vehicles/{id}/ask` و`/sold` — تحديد سعر مطلوب أو تسجيل البيع.
- `GET /vehicles/{id}/metrics?target_margin=0.2` — كل المؤشرات (تكاليف/ربح/نِسب/تعادل/سعر مستهدف/أيام مخزون).

## تطوير لاحق
- إضافة مصادقة مستخدمين وRoles.
- مهام مجدولة لتحديث بيانات المزادات.
- تقارير ولوحات UI جاهزة (React أو HTMX).
