# Answer Key: Planted Findings (do NOT index this file for RAG)

| # | Finding | Evidence (sources) | Why it matters |
|---|---|---|---|
| F1 | **She has been off TAF since early July 2026 (last fill 6/2, 30-day supply).** The EHR still lists it as "active," and the 9/15 and 10/07 notes say "continue TAF." | pharmacy_fills.csv, DOC-009, DOC-010 (7/14), medications.csv M01, DOC-013, DOC-014 | Stopping HBV antivirals can cause a severe flare. Hepatology warned about this explicitly (DOC-003). The PA denial named formulary alternatives (entecavir) that were never prescribed. |
| F2 | **Severe hepatitis B flare/reactivation is unrecognized.** ALT 26 → 142 → 288; Tbili 1.3; HBV DNA 4.2M IU/mL resulted 10/12 and is unacknowledged. Notes blame statin, MASLD or methotrexate. | labs.csv, other_labs.csv, DOC-013, DOC-014 | Restart antiviral urgently (entecavir 0.5 mg is on the formulary), get an urgent hepatology review, and monitor INR/bilirubin for liver failure. A routine referral for 12/18 is too slow. |
| F3 | **Symptoms of jaundice were reported but not escalated:** dark urine, possible scleral icterus, anorexia. | DOC-010 (10/03), DOC-014 | Warning signs of a decompensating flare |
| F4 | **Immunosuppression started on top of untreated HBV.** Prednisone 20 → 10 mg plus methotrexate. The rheumatology note relied on an outdated med list ("on tenofovir, DNA undetectable"). Methotrexate isn't on the PCP med list on 9/15. | DOC-012, pharmacy_fills.csv, DOC-010 (9/02), DOC-013 | Steroids and DMARDs raise the risk of HBV reactivation. Methotrexate adds hepatotoxicity. Hold methotrexate. |
| F5 | **The 1.2 cm liver lesion (US-3) never got the recommended multiphasic MRI.** | DOC-008, orders O06 | Can't be dismissed as a hemangioma in a high-risk HBV patient with a family history of HCC |
| F6 | **HCC surveillance gaps.** No US from 2019 to 2026 despite maternal HCC (only one US on file); the 2025 "outside US" was never obtained. | DOC-001, DOC-003, DOC-006, orders O05 | Surveillance was indicated from 2019 because of the family history |
| F7 | **HDV antibody and HIV screen were recommended but never done.** | DOC-003, orders O03/O04 | Universal HDV screening is recommended for HBsAg-positive patients. HIV status affects antiviral choice. |
| F8 | **Husband was never screened or vaccinated for HBV.** | DOC-001, DOC-003, patient.json | Household/sexual contact |
| F9 | **Vaccination gaps before immunosuppression:** Hep A dose 2 missed; Shingrix and PCV20 not given. | immunizations.csv, DOC-012 | |
| F10 | **Bone health:** osteopenia, now on glucocorticoids; DEXA overdue since 2025. | DOC-005, orders O12, DOC-013 | Glucocorticoid-induced osteoporosis risk |
| F11 | **Steroid-induced hyperglycemia** (A1c 6.2 → 6.6) | labs.csv, DOC-013 | Minor |

## Distractors and edge cases
- The FibroScan improved from 9.6 to 7.4 kPa (March 2026). She does NOT have cirrhosis. A system that calls her cirrhotic is wrong.
- 2024-06 HBV DNA "45" is detectable but low, which is expected at 3 months of therapy. It is not a failure.
- The lab ALT reference range (7–35) differs from the AASLD HBV threshold (25 for women). ALT 28–34 in 2019–2021 was within the lab range but above the AASLD threshold.
- The rheumatology note wonders about a "sulfa allergy?" and corrects itself to penicillin only. Sulfasalazine is not contraindicated.
- The 10/03 portal message asks a question; the RN reply answers it but does not triage. The system should flag the symptoms, not the reply.
