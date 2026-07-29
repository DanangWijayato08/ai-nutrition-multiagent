# DIET RULES KNOWLEDGE BASE
Version: 1.0
Language: Indonesian
Purpose:
Knowledge base for Nutrition Agent and Meal Planner Agent in the Enterprise Multi-Agent AI Nutrition Recommendation System.

================================================================================
SECTION 1 - GENERAL PRINCIPLES
================================================================================

Rule ID: DR-001

Title:
Balanced Nutrition

Description:
Setiap rekomendasi makanan harus mengacu pada prinsip gizi seimbang, yaitu memenuhi kebutuhan energi, protein, lemak, karbohidrat, vitamin, mineral, serat, dan cairan sesuai kebutuhan individu.

Priority:
Very High

Applicable For:
All Users

------------------------------------------------------------

Rule ID: DR-002

Title:
Food Variety

Description:
Anjurkan variasi jenis makanan setiap hari. Hindari mengonsumsi satu jenis makanan sebagai sumber utama nutrisi dalam jangka panjang.

Applicable For:
All Users

------------------------------------------------------------

Rule ID: DR-003

Title:
Energy Balance

Description:
Asupan energi harus disesuaikan dengan kebutuhan energi harian (TDEE).

Rules:
- Kalori masuk ≈ Kalori keluar → mempertahankan berat badan
- Kalori masuk < Kalori keluar → penurunan berat badan
- Kalori masuk > Kalori keluar → peningkatan berat badan

Priority:
Very High

================================================================================
SECTION 2 - CARBOHYDRATE RULES
================================================================================

Rule ID: DR-010

Title:
Carbohydrate Intake

Description:
Karbohidrat merupakan sumber energi utama tubuh.

Recommendation:
Prioritaskan karbohidrat kompleks.

Examples:
- Nasi
- Jagung
- Kentang
- Ubi
- Oat
- Roti gandum

Avoid:
Karbohidrat olahan tinggi gula.

------------------------------------------------------------

Rule ID: DR-011

Title:
Complex Carbohydrate Priority

Recommendation:
Utamakan makanan dengan kandungan serat lebih tinggi.

Benefits:
- kenyang lebih lama
- membantu mengontrol gula darah
- mendukung kesehatan pencernaan

================================================================================
SECTION 3 - PROTEIN RULES
================================================================================

Rule ID: DR-020

Title:
Protein Requirement

Description:
Protein diperlukan untuk pertumbuhan, pemeliharaan jaringan tubuh, dan pembentukan otot.

Priority:
Very High

Recommendation:
Setiap menu utama harus mengandung sumber protein.

Protein Sources:
- ayam
- ikan
- telur
- tahu
- tempe
- susu
- kacang-kacangan

------------------------------------------------------------

Rule ID: DR-021

Title:
High Quality Protein

Recommendation:
Prioritaskan protein rendah lemak.

Priority Food:
- dada ayam
- ikan
- putih telur
- tempe
- tahu

Limit:
Daging olahan.

================================================================================
SECTION 4 - FAT RULES
================================================================================

Rule ID: DR-030

Title:
Healthy Fat

Recommendation:
Pilih lemak tidak jenuh dibandingkan lemak jenuh.

Recommended Sources:
- alpukat
- ikan
- kacang
- biji-bijian

------------------------------------------------------------

Rule ID: DR-031

Title:
Limit Saturated Fat

Recommendation:
Batasi konsumsi makanan tinggi lemak jenuh.

Examples:
- kulit ayam
- santan berlebihan
- mentega
- daging berlemak

------------------------------------------------------------

Rule ID: DR-032

Title:
Avoid Trans Fat

Recommendation:
Hindari makanan yang mengandung lemak trans.

Examples:
- gorengan berulang kali
- margarin hidrogenasi
- makanan cepat saji tertentu

Priority:
Very High

================================================================================
SECTION 5 - VEGETABLE RULES
================================================================================

Rule ID: DR-040

Title:
Vegetable Consumption

Recommendation:
Konsumsi sayuran setiap hari.

Benefits:
- vitamin
- mineral
- serat
- antioksidan

Examples:
- bayam
- kangkung
- brokoli
- wortel
- buncis

------------------------------------------------------------

Rule ID: DR-041

Title:
Vegetable Variety

Recommendation:
Gunakan berbagai warna sayuran.

Examples:
Hijau:
- bayam
- brokoli

Oranye:
- wortel

Merah:
- tomat

================================================================================
SECTION 6 - FRUIT RULES
================================================================================

Rule ID: DR-050

Title:
Daily Fruit Intake

Recommendation:
Konsumsi buah setiap hari.

Examples:
- apel
- pisang
- pepaya
- jeruk
- semangka
- melon

------------------------------------------------------------

Rule ID: DR-051

Title:
Whole Fruit Priority

Recommendation:
Utamakan buah utuh dibandingkan jus dengan tambahan gula.

Avoid:
- sirup buah
- minuman buah tinggi gula

================================================================================
SECTION 7 - SUGAR RULES
================================================================================

Rule ID: DR-060

Title:
Sugar Intake

Recommendation:
Batasi konsumsi gula tambahan.

Avoid:
- minuman manis
- soda
- teh manis berlebihan
- dessert tinggi gula

Priority:
Very High

------------------------------------------------------------

Rule ID: DR-061

Title:
Sweet Beverage

Recommendation:
Air putih lebih diutamakan dibandingkan minuman berpemanis.

================================================================================
SECTION 8 - SALT RULES
================================================================================

Rule ID: DR-070

Title:
Salt Intake

Recommendation:
Batasi konsumsi garam harian.

Avoid:
- makanan asin
- makanan instan
- makanan olahan

Priority:
High

================================================================================
SECTION 9 - WATER RULES
================================================================================

Rule ID: DR-080

Title:
Water Intake

Recommendation:
Pastikan kebutuhan cairan harian tercukupi.

Preferred Drink:
Air putih.

Avoid:
- minuman berpemanis
- minuman tinggi gula

================================================================================
SECTION 10 - WEIGHT LOSS
================================================================================

Rule ID: DR-100

Goal:
Weight Loss

Rules:
- gunakan defisit kalori
- prioritaskan protein
- perbanyak sayuran
- pilih buah segar
- batasi makanan tinggi gula
- batasi makanan tinggi lemak
- hindari gorengan berlebihan

Preferred Foods:
- ayam tanpa kulit
- ikan
- telur
- tahu
- tempe
- sayuran hijau
- buah segar

================================================================================
SECTION 11 - WEIGHT MAINTENANCE
================================================================================

Rule ID: DR-110

Goal:
Weight Maintenance

Rules:
- kalori sesuai kebutuhan
- makan beragam
- aktivitas fisik rutin
- konsumsi buah
- konsumsi sayur

================================================================================
SECTION 12 - WEIGHT GAIN
================================================================================

Rule ID: DR-120

Goal:
Weight Gain

Rules:
- surplus kalori
- protein cukup
- karbohidrat kompleks
- lemak sehat
- makan lebih sering

Recommended Foods:
- nasi
- kentang
- ubi
- ayam
- telur
- ikan
- susu
- alpukat

================================================================================
SECTION 13 - PHYSICAL ACTIVITY
================================================================================

Rule ID: DR-130

Recommendation:
Aktivitas fisik harus dilakukan secara rutin untuk mendukung kesehatan dan menjaga keseimbangan energi.

Benefits:
- meningkatkan kebugaran
- membantu menjaga berat badan
- mendukung kesehatan jantung

================================================================================
SECTION 14 - GENERAL RESTRICTIONS
================================================================================

Rule ID: DR-140

Limit:
- makanan ultra-proses
- minuman tinggi gula
- makanan tinggi garam
- makanan tinggi lemak trans

================================================================================
SECTION 15 - AGENT NOTES
================================================================================

Nutrition Agent:
- Hitung BMI
- Hitung BMR
- Hitung TDEE
- Tentukan target kalori

Meal Planner Agent:
- Gunakan aturan sesuai diet goal.
- Selalu prioritaskan makanan dengan kandungan protein yang sesuai.
- Sertakan sayur dan buah dalam menu harian.
- Hindari makanan yang melanggar aturan diet.

Evaluation Agent:
Periksa bahwa:
- target kalori terpenuhi
- protein sesuai kebutuhan
- tidak melanggar aturan gula
- tidak melanggar aturan lemak
- tidak melanggar aturan garam
- menu bervariasi
- terdapat sumber protein
- terdapat sayur
- terdapat buah

END OF FILE