# Precision AI Nutrition — Multi-Agent Diet & Budgeting

Redesain penuh dari proyek lama agar lebih stabil untuk penggunaan berulang dan lebih hemat Gemini API free tier.

## Tujuan utama

Aplikasi tetap mempertahankan tema awal:

- rekomendasi makanan diet personal;
- perhitungan kebutuhan nutrisi;
- retrieval makanan dari `foods.xlsx` dan ChromaDB;
- Gemini sebagai Meal Planner dan Price Estimator;
- budgeting harian;
- chat asisten nutrisi;
- arsitektur multi-agent.

Perbedaannya, Gemini hanya digunakan untuk keputusan yang memang membutuhkan AI. Perhitungan, validasi, filtering, subtotal, total, dan tampilan dilakukan oleh Python.

## Arsitektur baru

```text
Recommendation Form
    ↓
NutritionAgent (Python)
    ↓
FoodRetrievalAgent (Chroma + spreadsheet fallback)
    ↓
MealPlannerAgent (1 compact Gemini request)
    ↓
MealProcessor (Python totals + rebalance)
    ↓
PriceEstimationAgent (cache → 1 Gemini batch → heuristic fallback)
    ↓
EvaluationAgent (Python)
    ↓
SQLite persistence + Streamlit cards
```

Chat menggunakan Gemini secara terpisah, hanya ketika pengguna mengirim pesan.

## Input recommendation

```python
user_data = {
    "gender": "male",                  # male | female
    "age": 25,
    "height": 170.0,                   # cm
    "weight": 65.0,                    # kg
    "activity_level": "moderate",     # sedentary | light | moderate | very_active | extra_active
    "goal": "weight_loss",            # weight_loss | weight_maintenance | weight_gain
}

preferences = {
    "daily_budget_idr": 60000,
    "city": "Surabaya",
    "diet_type": "no_restriction",    # no_restriction | vegetarian
    "allergies": ["udang"],
    "disliked_foods": ["pare"],
}
```

## Output utama

```python
{
    "recommendation_id": "...",
    "generated_at": "...",
    "nutrition_summary": {...},
    "foods": [...],
    "meal_plan": {
        "daily_meal_plan": {
            "breakfast": {"food_list": [...], "totals": {...}},
            "lunch": {...},
            "dinner": {...},
            "snack": {...}
        },
        "daily_nutrition_summary": {...},
        "estimated_daily_cost_idr": 57500,
        "budget_status": "within_budget"
    },
    "totals": {...},
    "budget": {...},
    "evaluation": {...},
    "meta": {...}
}
```

Kontrak lama `nutrition_summary`, `foods`, `meal_plan`, dan `evaluation` tetap dipertahankan agar migrasi lebih mudah.

## Instalasi

```powershell
cd "D:\KULIAH\SEM 6\DataMining_fix"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Isi `.env`:

```env
GEMINI_API_KEY=API_KEY_ANDA
GEMINI_MODEL=gemini-3-flash-preview
USE_VECTOR_DB=true
```

Model dibuat configurable karena ketersediaan free tier dapat berbeda menurut project dan waktu. Ubah `GEMINI_MODEL` sesuai model yang terlihat pada Google AI Studio Anda.

## Menjalankan aplikasi

```powershell
streamlit run app/main.py
```

atau:

```powershell
python run_app.py
```

## Membangun ulang vector database

```powershell
python build_vector_db.py
```

Jika embedding/Chroma tidak dapat dimuat, aplikasi otomatis menggunakan ranking dari spreadsheet sehingga workflow tetap berjalan.

## Halaman baru

- **Main**: landing page; tidak memanggil Gemini.
- **Recommendation**: Gemini hanya dipanggil setelah submit form.
- **After Recommendation**: kartu hasil dan tab hanya membaca data tersimpan.
- **Chat**: satu request per pesan dengan maksimal enam pesan terakhir.
- **Budget**: seluruh filter/tabel memakai data lokal dan cache.

## Pengamanan error

- structured JSON schema;
- pemeriksaan `finish_reason`;
- retry terbatas dengan exponential backoff;
- fallback meal plan deterministik;
- fallback harga heuristik;
- SQLite monthly price cache;
- exception tidak diteruskan sebagai crash ke pengguna;
- output Gemini diperkecil menjadi ID dan multiplier;
- tidak ada AI evaluation/revision loop.

## Pengujian offline

```powershell
set GEMINI_API_KEY=
set USE_VECTOR_DB=false
python tests\test_offline_workflow.py
```

Tes memastikan aplikasi tetap menghasilkan rekomendasi ketika Gemini tidak tersedia.

## Catatan keamanan

File `.env` dari proyek lama tidak disertakan. Buat `.env` baru dari `.env.example`. Apabila API key lama pernah dibagikan melalui ZIP, rotasi key tersebut dari Google AI Studio.
