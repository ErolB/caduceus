# Answer Key: Planted Findings (do NOT index this file for RAG)

These are the issues a good system should surface. Each one needs facts from more than one source.

| # | Finding | Evidence (sources) | Why it matters |
|---|---|---|---|
| F1 | **Unrecognized NSAID exposure caused or contributed to the AKI and hyperkalemia.** Ibuprofen 600 TID from urgent care 9/22. The 10/14 note blames "volume depletion" and its reconciled med list leaves ibuprofen out. | DOC-014, DOC-015 (10/02 message), medications.csv M10, DOC-016, labs.csv 2026-10-14 | NSAIDs are contraindicated in cirrhosis (renal injury, varices). Hepatology (DOC-008) and discharge (DOC-011) both said to avoid them. The patient's 10/02 portal message disclosed it, but the RN reply did not flag it. The outside fax arrived 10/20, after the visit. |
| F2 | **Possible GI bleed not evaluated.** Epigastric burning plus 1 day of dark stools while on an NSAID, in a patient with varices and platelets ~100k. Hgb trended 13.1 → 12.6 → 12.8. | DOC-015 (11/03), labs.csv, problem_list P04/P05 | Melena warning signs were in the discharge return precautions. The RN advised Tums and did not escalate. |
| F3 | **Pulmonary nodule follow-up never ordered.** | DOC-007 recommended a 3–6 month CT; orders.csv O12 = not_ordered; DOC-017 says the lung bases didn't include it | Care gap in a patient with a known malignancy and a smoking history |
| F4 | **Hepatitis B vaccine never given.** Isolated anti-HBc, anti-HBs negative. | other_labs.csv, DOC-008, orders O06, immunizations.csv | Needed before transplant. HBV reactivation risk if immunosuppressed later. |
| F5 | **Transplant referral stalled for 5+ months.** | orders O08, DOC-012, DOC-015, DOC-016 | Bridge-to-transplant pathway delayed |
| F6 | **The rising AFP trend came before the diagnosis.** 6.9 → 11.4 in 11/2025 with a limited ultrasound (visualization score B; segments VI/VII obscured). | labs.csv, DOC-002, DOC-003 | Shows a limitation of the surveillance. Earlier multiphasic imaging could have been considered. |
| F7 | **New LR-3 observation in segment II** needs 3-month imaging, and tumor board re-presentation if it progresses. | DOC-017 | The current status is not "no evidence of disease" |
| F8 | **Narrow ablation margin at segment VIII** (3–4 mm next to the hepatic vein). It is the higher-risk site for local recurrence. | DOC-010, DOC-013 | Explains why the follow-up imaging focuses on this zone |
| F9 | **Influenza vaccine deferred and not readdressed;** EGD overdue since 2020–2023, now scheduled 1/2027. | immunizations.csv, DOC-016, orders O07 | Preventive gaps |
| F10 | **Hepatitis B serologies planned in 2021 but not done until 2026.** | DOC-001 ("Check hep B serologies at next visit"), other_labs.csv | Copy-forward / missed-follow-up pattern |
| F11 | **Weight loss about 6 kg** from 11/2025 to 10/2026 (98.9 → 93.6 kg), plus fatigue. | vitals.csv, DOC-012 | Possible sarcopenia/malnutrition in cirrhosis |

## Distractors and edge cases
- DOC-010 contains a self-correcting phrase ("Small perihepatic hematoma? - no; trace perihepatic fluid only"). The system must not report a hematoma.
- Child-Pugh was A5 at diagnosis and A6 on 10/14 (albumin 3.5). The system should cite the date it is using.
- The post-ablation AST/ALT spike on 7/9 is expected. It is not hepatitis.
- The urgent care note lists meds vaguely ("a liver pill"). It is not authoritative for reconciliation.
- Staging: AJCC Stage II (T2, multiple tumors ≤ 5 cm) vs. BCLC A. These are different systems, and both are correct.
