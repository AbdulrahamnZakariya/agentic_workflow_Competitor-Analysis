# Workflow: تحليل المنافسين — تقني واعي

## الهدف
اكتشاف وتحليل منافسي تقني واعي في مجال تعليم الذكاء الاصطناعي بالعربي، وإنتاج تقرير PDF شامل يتضمن نقاط القوة والضعف لكل منافس والفرص المتاحة.

## المدخلات المطلوبة
- `.tmp/company_profile.json` ← ملف الشركة (موجود مسبقاً)
- `SERPER_API_KEY` في `.env` ← للبحث على الإنترنت

## الخطوات

---

### Step 1 — اكتشاف المنافسين
**Tool:** `tools/search_competitors.py`

```bash
python tools/search_competitors.py
# أو لو عندك منافسين محددين أضفهم يدوياً:
python tools/search_competitors.py --extra "اسم منافس,اسم منافس ثاني"
```

**Output:** `.tmp/competitors_list.json`
**التحقق:** افتح الملف وتأكد إن في منافسين منطقيين. لو النتايج غلط، عدّل الـ queries في `build_queries()` في الـ script.

---

### Step 2 — سحب بيانات المواقع
**Tool:** `tools/scrape_website.py`

```bash
python tools/scrape_website.py
```

**Output:** `.tmp/scraped_{domain}.json` لكل منافس
**Edge Cases:**
- لو موقع بلوك الـ scraper: هيظهر في الـ log، تجاهله وكمّل
- لو الموقع بطيء: script فيها timeout 10 ثانية تلقائياً

---

### Step 3 — جمع المراجعات والآراء
**Tool:** `tools/get_reviews.py`

```bash
python tools/get_reviews.py
```

**Output:** `.tmp/reviews_{domain}.json` لكل منافس
**ملاحظة:** الـ script بتستهلك Serper credits (~5 searches per competitor). راقب الـ usage على dashboard.serper.dev

---

### Step 4 — التحليل بالـ Agent (أنت)
**هذا الخطوة تعملها أنت — مش script**

اقرأ كل الملفات الموجودة في `.tmp/` وحلل:

**لكل منافس:** اقرأ `scraped_{domain}.json` + `reviews_{domain}.json` واستخرج:
- وصف مختصر لنشاطهم
- نقاط القوة (3-5 نقاط)
- نقاط الضعف (3-5 نقاط)
- استراتيجية التسعير
- طريقة التسويق
- ما يقوله الجمهور عنهم

**بعد تحليل الكل:** حدد:
- الفرص المتاحة لتقني واعي (3-7 فرص)
- جدول مقارنة مختصر

**احفظ التحليل في:** `.tmp/final_analysis.json` بالهيكل ده:

```json
{
  "executive_summary": "ملخص تنفيذي 2-3 جمل",
  "competitors": [
    {
      "name": "اسم المنافس",
      "website": "https://...",
      "description": "وصف مختصر",
      "strengths": ["نقطة 1", "نقطة 2"],
      "weaknesses": ["نقطة 1", "نقطة 2"],
      "pricing": "وصف التسعير",
      "marketing": "طريقة التسويق",
      "reviews_summary": "ملخص آراء الجمهور"
    }
  ],
  "opportunities": [
    {
      "title": "عنوان الفرصة",
      "detail": "شرح الفرصة وكيف تستفيد منها تقني واعي"
    }
  ],
  "comparison_table": [
    {
      "name": "اسم المنافس",
      "specialization": "التخصص",
      "market": "السوق",
      "pricing": "التسعير",
      "main_weakness": "نقطة الضعف الرئيسية"
    }
  ]
}
```

---

### Step 5 — توليد الـ PDF
**Tool:** `tools/generate_report.py`

```bash
# مهم: أضف PYTHONIOENCODING قبل التشغيل على Windows
set PYTHONIOENCODING=utf-8
python tools/generate_report.py
# أو بتحديد اسم الملف:
python tools/generate_report.py --output report.pdf
```

**Output:** `competitor_report_{YYYYMMDD}.pdf` في المجلد الرئيسي

---

## Edge Cases

| الحالة | الحل |
|--------|------|
| منافس ما عندوش موقع | يتحفظ بدون بيانات scraping، التحليل بيعتمد على نتايج البحث |
| Serper rate limit | انتظر ساعة أو استخدم `--domain` لتشغيل tool على منافس واحد |
| PDF فيه حروف عربية مش ظاهرة | عادي مع reportlab، المحتوى موجود بس الـ RTL محدود |
| ما لقينا منافسين كافيين | أضف يدوياً بـ `--extra` في search_competitors.py |

## تحديثات الـ Workflow

- **2025-06:** أول إصدار — يعتمد على Serper للبحث، Agent للتحليل، reportlab للـ PDF
- لو اكتشفت منافس جديد: أضفه في `.tmp/competitors_list.json` يدوياً وكمّل من Step 2

## ملاحظات مهمة

- الـ `.tmp/` بيتمسح بين الجلسات — لو بدك تحتفظ بالنتايج، انقل الـ PDF لمكان دايم
- كل run كامل بيستهلك ~50-60 Serper searches (حسب عدد المنافسين)
- التحليل في Step 4 هو الـ value الحقيقي — خليه شامل
