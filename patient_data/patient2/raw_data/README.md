# Synthetic Patient: Chronic Hepatitis B

**ALL DATA IS FICTIONAL.** Linh T. Tran (MRN SYN-0058314) is not a real person. Names of clinicians, facilities and the health plan are invented.

52-year-old woman born in Vietnam, followed at an internal medicine practice. She has HBeAg-negative chronic hepatitis B (genotype C) and a maternal history of HCC. She was well suppressed on tenofovir alafenamide (TAF) from 2024. In mid-2026 an insurance change interrupted her TAF. She then started prednisone and methotrexate for new rheumatoid arthritis, and developed a hepatitis B flare that nobody recognized. Records run from 2019-04 to 2026-10.

## Layout
```
ground_truth_timeline.md   source of truth (don't index for RAG)
structured/
  patient.json             FHIR Patient
  problem_list.csv
  medications.csv          EHR med list (contains a stale "active" TAF entry)
  pharmacy_fills.csv       claims/fill history: shows the TAF gap
  allergies.csv
  labs.csv                 longitudinal panel, wide format (incl. HBV DNA)
  lab_catalog.csv          LOINC codes, units, reference ranges
  other_labs.csv           serologies, genotype, FibroScan, RA labs, unacknowledged result
  vitals.csv
  immunizations.csv        including not_done rows
  encounters.csv
  orders.csv               ordered vs. completed / never ordered
  document_index.json
documents/                 14 unstructured documents (.txt), including an insurance PA denial letter
eval/
  qa_set.json              14 clinician questions with expected answers and sources
  planted_findings.md      answer key: 11 planted issues + distractors (don't index)
```

New data type compared with the HCC patient: **pharmacy_fills.csv**. It is the only place the treatment gap shows up plainly. It tests whether the system checks what the patient actually took against what the chart says.
