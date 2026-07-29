---
document_id: KB-CAL-001
title: BMI BMR TDEE Rules
version: 1.0
language: id
domain: nutrition
used_by:
  - Nutrition Agent
  - Evaluation Agent
source_summary:
  - WHO Healthy Diet
  - Pedoman Gizi Seimbang Kementerian Kesehatan RI
  - Mifflin-St Jeor Equation
---

# BMI BMR TDEE KNOWLEDGE BASE

Purpose:
Dokumen ini berisi aturan perhitungan Body Mass Index (BMI), Basal Metabolic Rate (BMR), Total Daily Energy Expenditure (TDEE), faktor aktivitas, serta penentuan target kalori berdasarkan tujuan diet pengguna.

================================================================================
SECTION 1 - REQUIRED USER INPUT
================================================================================

Rule ID: CAL-001

Required Input:
- Gender
- Age (years)
- Weight (kg)
- Height (cm)
- Activity Level
- Diet Goal

Validation:
- Age > 0
- Weight > 0
- Height > 0

================================================================================
SECTION 2 - BMI
================================================================================

Rule ID: CAL-010

Title:
Body Mass Index

Formula:

BMI = Weight (kg) / (Height (m)²)

Example:

Weight = 70 kg

Height = 170 cm

BMI = 70 / (1.70 × 1.70)

BMI = 24.22

================================================================================
SECTION 3 - BMI CATEGORY
================================================================================

Rule ID: CAL-020

BMI Category

BMI < 18.5

Category:
Underweight

------------------------------------------------------------

18.5 ≤ BMI < 25.0

Category:
Normal Weight

------------------------------------------------------------

25.0 ≤ BMI < 30.0

Category:
Overweight

------------------------------------------------------------

BMI ≥ 30

Category:
Obesity

================================================================================
SECTION 4 - BMI INTERPRETATION
================================================================================

Rule ID: CAL-030

If BMI < 18.5

Recommendation:
- Weight Gain

------------------------------------------------------------

If BMI Normal

Recommendation:
- Weight Maintenance

------------------------------------------------------------

If BMI Overweight

Recommendation:
- Weight Loss

------------------------------------------------------------

If BMI Obesity

Recommendation:
- Weight Loss
- Increase Physical Activity
- Reduce Calorie Intake

================================================================================
SECTION 5 - BMR
================================================================================

Rule ID: CAL-040

Title:
Basal Metabolic Rate

Method:
Mifflin-St Jeor Equation

------------------------------------------------------------

Male

BMR

=

(10 × Weight)

+

(6.25 × Height)

-

(5 × Age)

+

5

------------------------------------------------------------

Female

BMR

=

(10 × Weight)

+

(6.25 × Height)

-

(5 × Age)

-

161

================================================================================
SECTION 6 - BMR EXAMPLE
================================================================================

Rule ID: CAL-041

Gender:
Male

Age:
25

Weight:
70 kg

Height:
170 cm

Calculation

BMR

=

(10×70)

+

(6.25×170)

-

(5×25)

+

5

=

700

+

1062.5

-

125

+

5

=

1642.5 kcal/day

================================================================================
SECTION 7 - ACTIVITY FACTOR
================================================================================

Rule ID: CAL-050

Sedentary

Little or No Exercise

Factor

1.20

------------------------------------------------------------

Light Activity

Exercise

1-3 days/week

Factor

1.375

------------------------------------------------------------

Moderate Activity

Exercise

3-5 days/week

Factor

1.55

------------------------------------------------------------

Very Active

Exercise

6-7 days/week

Factor

1.725

------------------------------------------------------------

Extra Active

Very Heavy Exercise

Factor

1.90

================================================================================
SECTION 8 - TDEE
================================================================================

Rule ID: CAL-060

Formula

TDEE

=

BMR

×

Activity Factor

================================================================================
SECTION 9 - TDEE EXAMPLE
================================================================================

Rule ID: CAL-061

BMR

1643

Activity

Moderate

Factor

1.55

TDEE

=

1643

×

1.55

=

2547 kcal/day

================================================================================
SECTION 10 - DIET GOAL
================================================================================

Rule ID: CAL-070

Weight Loss

Recommendation

Target Calories

=

TDEE

-

300–500 kcal/day

Maximum Deficit

500 kcal/day

================================================================================

Rule ID: CAL-071

Weight Maintenance

Recommendation

Target Calories

=

TDEE

================================================================================

Rule ID: CAL-072

Weight Gain

Recommendation

Target Calories

=

TDEE

+

300–500 kcal/day

================================================================================
SECTION 11 - PROTEIN TARGET
================================================================================

Rule ID: CAL-080

Weight Loss

Protein

1.2–1.6 g/kg BW

------------------------------------------------------------

Maintenance

Protein

0.8–1.2 g/kg BW

------------------------------------------------------------

Weight Gain

Protein

1.4–2.0 g/kg BW

================================================================================
SECTION 12 - WATER INTAKE
================================================================================

Rule ID: CAL-090

Recommendation

Water Intake

30–35 ml

×

Body Weight (kg)

Example

70 kg

↓

70 × 35

=

2450 ml/day

================================================================================
SECTION 13 - OUTPUT FORMAT
================================================================================

Rule ID: CAL-100

Nutrition Agent Output

BMI

Category

BMR

TDEE

Target Calories

Protein Target

Water Recommendation

Diet Goal

================================================================================
SECTION 14 - DECISION RULES
================================================================================

Rule ID: CAL-110

IF

BMI < 18.5

THEN

Recommend Weight Gain

------------------------------------------------------------

IF

BMI Normal

AND

Goal = Weight Loss

THEN

Use Deficit Calories

------------------------------------------------------------

IF

BMI Overweight

THEN

Recommend Weight Loss

------------------------------------------------------------

IF

BMI Obesity

THEN

Recommend Weight Loss

AND

Reduce Calorie Intake

================================================================================
SECTION 15 - AGENT INSTRUCTIONS
================================================================================

Nutrition Agent

Responsibilities

1.

Validate input.

2.

Calculate BMI.

3.

Determine BMI Category.

4.

Calculate BMR.

5.

Calculate TDEE.

6.

Determine Target Calories.

7.

Calculate Protein Requirement.

8.

Calculate Water Requirement.

9.

Send results to Meal Planner Agent.

================================================================================
SECTION 16 - VALIDATION
================================================================================

Evaluation Agent Checklist

✓ BMI calculated

✓ BMR calculated

✓ TDEE calculated

✓ Target Calories calculated

✓ Protein calculated

✓ Water recommendation calculated

✓ Diet Goal assigned

================================================================================

END OF FILE