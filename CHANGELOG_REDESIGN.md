# Full Redesign Changelog

- Mengganti halaman lama menjadi navigasi Main, Recommendation, Chat, dan Budget.
- Menambahkan UI kartu responsif sesuai referensi desain.
- Memindahkan seluruh kalkulasi nutrisi dan evaluasi ke Python.
- Mengubah output Meal Planner menjadi food ID + portion multiplier.
- Menghapus loop AI generate → evaluate → revise → evaluate.
- Menambahkan JSON schema, retry, finish reason detection, dan fallback.
- Menambahkan batch Price Estimation Agent dan SQLite cache bulanan.
- Menambahkan persistent recommendation store.
- Menambahkan hybrid retrieval dan spreadsheet fallback.
- Memperbaiki semua path relatif dan typo `knowladge_base`.
- Memperbaiki parameter retrieval `k` agar benar-benar digunakan.
- Mengganti `rag/_init_.py` menjadi `rag/__init__.py`.
- Menghapus API key dari paket dan menyediakan `.env.example`.
- Menambahkan offline regression test.
