# Synthetic Patient: Stage II Hepatocellular Carcinoma

**ALL DATA IS FICTIONAL.** Harold M. Vance (MRN SYN-0042187) is not a real person. Names of clinicians and facilities are invented.

68-year-old man followed at an internal medicine practice. He has compensated cirrhosis (post-HCV, prior alcohol use, metabolic risk factors). Two HCC lesions were found on surveillance: AJCC T2N0M0 **Stage II**, BCLC A. Treated with microwave ablation in 7/2026. Records run from 2021-05 to 2026-11.

## Layout
```
ground_truth_timeline.md   source of truth for all facts (don't index for RAG)
structured/                tabular / FHIR-like data
  patient.json             FHIR Patient resource
  problem_list.csv         ICD-10 coded
  medications.csv          including an outside NSAID from a claims feed
  allergies.csv
  labs.csv                 longitudinal panel, wide format (one row per draw)
  lab_catalog.csv          LOINC codes, units, reference ranges for labs.csv
  other_labs.csv           one-off tests (hepatitis serologies, tumor markers)
  vitals.csv
  immunizations.csv        including not_done rows
  encounters.csv           links encounters to documents
  orders.csv               ordered vs. completed (care-gap detection)
  document_index.json      metadata for retrieval filtering and citations
documents/                 17 unstructured clinical documents (.txt)
eval/
  qa_set.json              15 clinician questions with expected answers and sources
  planted_findings.md      answer key: 11 planted issues + distractors (don't index)
```

## Suggested next steps
- Convert a few documents to PDF, or a scanned image (e.g. DOC-014, the faxed outside record) to test OCR ingestion.
- Clone the timeline with different parameters to make more patients.
