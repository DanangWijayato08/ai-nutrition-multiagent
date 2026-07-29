---
document_id: KB-MP-001
title: Meal Planner Rules
version: 1.0
language: id
domain: nutrition
used_by:
  - Meal Planner Agent
  - Evaluation Agent
source_summary:
  - WHO Healthy Diet
  - Pedoman Gizi Seimbang Kementerian Kesehatan RI
---

# MEAL PLANNER RULES KNOWLEDGE BASE

Purpose:
Dokumen ini berisi aturan penyusunan menu harian berdasarkan prinsip gizi seimbang. Meal Planner Agent harus menggunakan aturan ini setelah Nutrition Agent menentukan kebutuhan kalori dan tujuan diet pengguna.

================================================================================
SECTION 1 - GENERAL PLANNING PRINCIPLES
================================================================================

Rule ID: MP-001

Title:
Daily Meal Structure

Description:
Menu harian terdiri dari tiga kali makan utama dan satu hingga dua kali camilan sehat apabila diperlukan.

Recommended Structure:
- Sarapan
- Makan Siang
- Makan Malam
- Snack Pagi (Opsional)
- Snack Sore (Opsional)

Priority:
Very High

------------------------------------------------------------

Rule ID: MP-002

Title:
Balanced Meal Composition

Description:
Setiap makan utama harus mengandung kombinasi karbohidrat, protein, sayuran, dan bila memungkinkan buah.

Required Components:
- Karbohidrat
- Protein
- Sayuran

Optional:
- Buah
- Susu rendah lemak

------------------------------------------------------------

Rule ID: MP-003

Title:
Food Variety

Recommendation:
Hindari penggunaan menu yang sama secara terus menerus dalam satu hari.

================================================================================
SECTION 2 - BREAKFAST RULES
================================================================================

Rule ID: MP-010

Title:
Breakfast

Description:
Sarapan membantu memenuhi kebutuhan energi awal hari.

Calorie Portion:
20–25% kebutuhan kalori harian.

Must Include:
- Karbohidrat kompleks
- Protein
- Air putih

Recommended Foods:
- Nasi
- Oat
- Roti gandum
- Telur
- Tempe
- Tahu
- Ayam
- Buah

Avoid:
- Minuman tinggi gula
- Gorengan berlebihan

------------------------------------------------------------

Rule ID: MP-011

Title:
Breakfast Protein

Recommendation:
Sarapan sebaiknya selalu mengandung protein untuk membantu rasa kenyang lebih lama.

================================================================================
SECTION 3 - LUNCH RULES
================================================================================

Rule ID: MP-020

Title:
Lunch

Description:
Makan siang merupakan sumber energi utama pada siang hari.

Calorie Portion:
30–35%

Must Include:
- Karbohidrat
- Protein
- Sayuran

Optional:
- Buah

Priority:
Very High

------------------------------------------------------------

Rule ID: MP-021

Title:
Lunch Plate Composition

Recommendation:
Ikuti prinsip Isi Piringku.

Suggested Composition:
- Sayur
- Protein
- Karbohidrat
- Buah

================================================================================
SECTION 4 - DINNER RULES
================================================================================

Rule ID: MP-030

Title:
Dinner

Description:
Makan malam tetap diperlukan tetapi porsinya disesuaikan dengan kebutuhan energi.

Calorie Portion:
25–30%

Must Include:
- Protein
- Sayuran

Optional:
- Karbohidrat kompleks

Avoid:
- Porsi terlalu besar
- Minuman manis
- Gorengan berlebihan

================================================================================
SECTION 5 - SNACK RULES
================================================================================

Rule ID: MP-040

Title:
Healthy Snack

Description:
Snack hanya digunakan untuk membantu memenuhi kebutuhan energi atau mengurangi rasa lapar di antara waktu makan.

Recommended Foods:
- Buah
- Yogurt rendah gula
- Kacang tanpa garam
- Susu rendah lemak

Avoid:
- Keripik
- Permen
- Minuman bersoda
- Kue tinggi gula

------------------------------------------------------------

Rule ID: MP-041

Title:
Snack Frequency

Recommendation:
Maksimal dua kali snack per hari.

================================================================================
SECTION 6 - WEIGHT LOSS MENU
================================================================================

Rule ID: MP-050

Goal:
Weight Loss

Planning Rules:
- Defisit kalori
- Protein tinggi
- Sayuran banyak
- Karbohidrat secukupnya
- Hindari minuman manis

Preferred Foods:
- Ayam tanpa kulit
- Ikan
- Telur
- Tempe
- Tahu
- Sayuran hijau
- Buah segar

================================================================================
SECTION 7 - WEIGHT MAINTENANCE MENU
================================================================================

Rule ID: MP-060

Goal:
Weight Maintenance

Planning Rules:
- Kalori sesuai kebutuhan
- Menu bervariasi
- Protein cukup
- Sayuran setiap makan
- Buah setiap hari

================================================================================
SECTION 8 - WEIGHT GAIN MENU
================================================================================

Rule ID: MP-070

Goal:
Weight Gain

Planning Rules:
- Surplus kalori
- Tambahkan porsi karbohidrat kompleks
- Protein cukup
- Lemak sehat
- Snack sehat

Preferred Foods:
- Nasi
- Kentang
- Ubi
- Ayam
- Telur
- Ikan
- Susu
- Alpukat
- Kacang

================================================================================
SECTION 9 - PORTION CONTROL
================================================================================

Rule ID: MP-080

Recommendation:
Porsi makanan harus mengikuti target kalori yang dihitung Nutrition Agent.

Never:
- Menghasilkan menu melebihi target kalori tanpa alasan.
- Mengurangi kalori secara ekstrem.

================================================================================
SECTION 10 - FOOD ROTATION
================================================================================

Rule ID: MP-090

Recommendation:
Variasikan sumber protein dan karbohidrat setiap hari.

Example:
Hari 1:
- Ayam
- Nasi

Hari 2:
- Ikan
- Kentang

Hari 3:
- Tempe
- Ubi

================================================================================
SECTION 11 - HYDRATION
================================================================================

Rule ID: MP-100

Recommendation:
Sertakan anjuran minum air putih sepanjang hari.

Preferred Drink:
- Air putih

Limit:
- Minuman tinggi gula
- Minuman bersoda

================================================================================
SECTION 12 - MENU VALIDATION
================================================================================

Rule ID: MP-110

Checklist:
- Ada sumber protein
- Ada karbohidrat
- Ada sayuran
- Buah tersedia minimal satu kali sehari
- Tidak melebihi target kalori
- Menu bervariasi
- Tidak terlalu banyak makanan ultra-proses

================================================================================
SECTION 13 - AGENT INSTRUCTIONS
================================================================================

Meal Planner Agent Workflow:

Step 1
Terima hasil dari Nutrition Agent:
- BMI
- BMR
- TDEE
- Target kalori
- Diet Goal

Step 2
Ambil data makanan dari Food Retrieval Agent.

Step 3
Susun menu sesuai target kalori.

Step 4
Pastikan setiap makan utama mengandung:
- Protein
- Karbohidrat
- Sayuran

Step 5
Tambahkan buah bila memungkinkan.

Step 6
Hitung total kalori.

Step 7
Kirim hasil ke Evaluation Agent.

================================================================================
SECTION 14 - EVALUATION CHECKLIST
================================================================================

Evaluation Agent harus memastikan:

✓ Target kalori terpenuhi

✓ Protein mencukupi

✓ Karbohidrat sesuai kebutuhan

✓ Lemak tidak berlebihan

✓ Ada sayuran

✓ Ada buah

✓ Tidak terlalu banyak gula tambahan

✓ Tidak terlalu banyak garam

✓ Tidak terlalu banyak makanan ultra-proses

✓ Menu sesuai tujuan diet

================================================================================

END OF FILE