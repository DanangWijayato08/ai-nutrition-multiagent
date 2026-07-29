---
document_id: KB-EVAL-001
title: Evaluation Rules
version: 1.0
language: id
domain: nutrition
used_by:
  - Evaluation Agent
source_summary:
  - WHO Healthy Diet
  - Pedoman Gizi Seimbang Kementerian Kesehatan RI
---

# EVALUATION RULES KNOWLEDGE BASE

Purpose:
Dokumen ini berisi aturan validasi hasil rekomendasi nutrisi dan meal plan sebelum dikirim kepada pengguna. Evaluation Agent bertanggung jawab memastikan bahwa rekomendasi memenuhi target nutrisi, sesuai tujuan diet, dan mengikuti prinsip gizi seimbang.

================================================================================
SECTION 1 - INPUT VALIDATION
================================================================================

Rule ID: EV-001

Title:
Required User Data

Required Input:
- Gender
- Age
- Weight
- Height
- Activity Level
- Diet Goal

Validation:
- Semua data wajib tersedia.
- Berat badan > 0 kg.
- Tinggi badan > 0 cm.
- Usia > 0 tahun.

If Validation Failed:
- Minta pengguna melengkapi data yang kurang.
- Jangan lanjutkan ke proses meal planning.

================================================================================
SECTION 2 - BMI VALIDATION
================================================================================

Rule ID: EV-010

Checklist:
✓ BMI berhasil dihitung.
✓ Kategori BMI berhasil ditentukan.
✓ BMI sesuai rumus.

If Failed:
- Hentikan proses evaluasi.
- Kirim ulang ke Nutrition Agent.

================================================================================
SECTION 3 - BMR VALIDATION
================================================================================

Rule ID: EV-020

Checklist:
✓ BMR berhasil dihitung.
✓ Rumus sesuai jenis kelamin.
✓ Nilai BMR > 0.

================================================================================
SECTION 4 - TDEE VALIDATION
================================================================================

Rule ID: EV-030

Checklist:
✓ Activity Factor digunakan.
✓ TDEE berhasil dihitung.
✓ Target kalori tersedia.

================================================================================
SECTION 5 - DIET GOAL VALIDATION
================================================================================

Rule ID: EV-040

Weight Loss

Checklist:
✓ Target kalori lebih rendah dari TDEE.
✓ Tidak menggunakan surplus kalori.

------------------------------------------------------------

Weight Maintenance

Checklist:
✓ Target kalori ≈ TDEE.

------------------------------------------------------------

Weight Gain

Checklist:
✓ Target kalori lebih tinggi dari TDEE.

================================================================================
SECTION 6 - CALORIE VALIDATION
================================================================================

Rule ID: EV-050

Recommendation:

Total kalori menu harus berada dalam rentang ±10% dari target kalori harian.

Example:

Target:
2000 kcal

Acceptable:
1800–2200 kcal

If Outside Range:
Meal Planner harus membuat ulang menu.

================================================================================
SECTION 7 - PROTEIN VALIDATION
================================================================================

Rule ID: EV-060

Checklist:
✓ Protein memenuhi target harian.
✓ Ada sumber protein pada setiap makan utama.

Preferred Sources:
- ayam
- ikan
- telur
- tahu
- tempe

================================================================================
SECTION 8 - CARBOHYDRATE VALIDATION
================================================================================

Rule ID: EV-070

Checklist:
✓ Ada sumber karbohidrat.
✓ Mengutamakan karbohidrat kompleks.

Avoid:
- terlalu banyak gula tambahan.

================================================================================
SECTION 9 - FAT VALIDATION
================================================================================

Rule ID: EV-080

Checklist:
✓ Lemak tidak berlebihan.
✓ Mengutamakan lemak tidak jenuh.

Avoid:
- lemak trans
- makanan ultra-proses

================================================================================
SECTION 10 - VEGETABLE VALIDATION
================================================================================

Rule ID: EV-090

Checklist:
✓ Sayuran tersedia minimal pada makan siang dan makan malam.

================================================================================
SECTION 11 - FRUIT VALIDATION
================================================================================

Rule ID: EV-100

Checklist:
✓ Buah tersedia minimal satu kali sehari.

================================================================================
SECTION 12 - WATER VALIDATION
================================================================================

Rule ID: EV-110

Checklist:
✓ Rekomendasi kebutuhan air tersedia.

================================================================================
SECTION 13 - MENU VARIETY
================================================================================

Rule ID: EV-120

Checklist:
✓ Tidak menggunakan menu yang sama pada semua waktu makan.
✓ Variasi sumber protein.
✓ Variasi sumber karbohidrat.

================================================================================
SECTION 14 - FOOD SAFETY
================================================================================

Rule ID: EV-130

Checklist:
✓ Tidak mengandung makanan yang bertentangan dengan tujuan diet.
✓ Tidak terlalu banyak makanan ultra-proses.
✓ Tidak terlalu banyak gorengan.
✓ Tidak terlalu banyak minuman manis.

================================================================================
SECTION 15 - PORTION VALIDATION
================================================================================

Rule ID: EV-140

Checklist:
✓ Sarapan sekitar 20–25% target kalori.
✓ Makan siang sekitar 30–35%.
✓ Makan malam sekitar 25–30%.
✓ Snack sesuai kebutuhan.

================================================================================
SECTION 16 - NUTRITION BALANCE
================================================================================

Rule ID: EV-150

Checklist:
✓ Protein tersedia.
✓ Karbohidrat tersedia.
✓ Lemak sehat tersedia.
✓ Sayur tersedia.
✓ Buah tersedia.
✓ Air putih direkomendasikan.

================================================================================
SECTION 17 - DECISION RULES
================================================================================

Rule ID: EV-160

IF
Total Calories sesuai target
AND
Protein memenuhi target
AND
Menu sesuai Diet Goal
AND
Semua checklist terpenuhi

THEN

Status:
PASS

------------------------------------------------------------

ELSE

Status:
REVISE

Reason:
Kirim kembali ke Meal Planner Agent untuk memperbaiki menu.

================================================================================
SECTION 18 - OUTPUT FORMAT
================================================================================

Rule ID: EV-170

Evaluation Output:

Status:
PASS / REVISE

Validation Summary:
- BMI
- BMR
- TDEE
- Target Calories
- Protein
- Water
- Menu Quality
- Diet Goal

================================================================================
SECTION 19 - AGENT WORKFLOW
================================================================================

Evaluation Agent

Step 1
Terima hasil Nutrition Agent.

Step 2
Terima meal plan dari Meal Planner Agent.

Step 3
Periksa seluruh checklist.

Step 4

Jika PASS

↓

Kirim hasil ke pengguna.

Step 5

Jika REVISE

↓

Kirim kembali ke Meal Planner Agent disertai alasan revisi.

================================================================================
SECTION 20 - FINAL CHECKLIST
================================================================================

Evaluation Agent wajib memastikan:

✓ Semua input valid.

✓ BMI benar.

✓ BMR benar.

✓ TDEE benar.

✓ Target kalori benar.

✓ Menu sesuai target.

✓ Protein cukup.

✓ Ada sayuran.

✓ Ada buah.

✓ Air putih direkomendasikan.

✓ Menu sesuai tujuan diet.

✓ Tidak melanggar aturan diet.

================================================================================

END OF FILE