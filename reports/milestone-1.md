# Milestone 1: CMS Chapter 1 extraction audit

Snapshots retrieved from the [CMS publication catalog](https://www.cms.gov/regulations-and-guidance/guidance/manuals/internet-only-manuals-ioms-items/cms014961). Links below point to the live CMS PDFs, which may change; compare against the included snapshots and hashes.

**Scope and limits:** This is a machine-assisted heading comparison, not a clinical or human-verified completeness assessment. It checks numbered TOC entries against headings identified by title similarity or a following revision line; it cannot guarantee correct reading order, tables, symbols, omitted text, or semantic boundaries. The Part 1 foreword is outside the numbered count. The transmittal appendix is excluded from section boundaries but retained in page text. Sections with missing or ambiguous headings can affect neighboring boundaries. A title mismatch means similarity below 0.6; differences below 0.85 are listed for review. Extra headings without a revision line may not be detected.

Page references are **1-based PDF page positions**, not printed page numbers; the snapshots expose no embedded page labels. Character offsets in the JSON are zero-based Python string offsets into extracted page text, with end positions exclusive.

**Total:** 393 numbered TOC entries; 393 matched by ID and heuristic title similarity, 0 missing, 0 ambiguous, 0 below the title similarity threshold; 394 numbered body heading candidates, including 1 extra, plus the unnumbered Foreword. 1 page returned empty text. No page extraction exceptions were raised.

**Known extraction gap:** [Part 4, PDF page 106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106) is an image-only clinical-criteria flowchart; its contents are not in the extracted text. No OCR or diagram interpretation was performed.

[Compare representative extracted pages](sample-pages.md). All raw page text and machine-readable boundaries are in `data/extracted/`; source metadata and hashes are in `data/snapshots/manifest.json`.

## Part 1

- [CMS PDF](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf) | 139 PDF pages | TOC PDF pages 1–4 | body PDF pages 5–131 | transmittal appendix starts at PDF page 132.
- Retrieved 2026-12-23T20:58:15.660266+00:00; SHA-256 `9ced1d3c48181ceeb6f5780b9d02e9bce6828b0e15efe55921b4abd65a34d33b`.
- PDF 1.6; created `D:20261202160327-05'00'`, modified `D:20261202160417-05'00'`; HTTP Last-Modified `Thu, 03 Dec 2026 14:15:54 GMT`.
- 111 numbered TOC entries: 111 matched, 0 missing, 0 ambiguous, 0 below the title similarity threshold. 112 numbered body heading candidates, including 1 extra; duplicate TOC IDs: none; duplicate body IDs: none; empty-text PDF pages: none; image-only PDF pages: none (no OCR performed).

- The unnumbered Foreword is also extracted, beginning at [PDF page 5](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=5).

**Extra body heading candidates not listed in the TOC:**
- 70.2.1 – Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy) ([PDF page 118](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=118))

**Title differences to review:**
- 20.9.1: TOC “Ventricular Assist Devices (Various Effective Dates Below)”; body “Ventricular Assist Devices (VADs)” ([PDF page 34](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=34)).

**TOC entries and detected body headings**

| ID | TOC title | Result / body PDF page |
|---|---|---|
| 10 | Anesthesia and Pain Management | matched; [6](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=6) |
| 10.1 | Use of Visual Tests Prior to and General Anesthesia During Cataract Surgery | matched; [6](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=6) |
| 10.2 | Transcutaneous Electrical Nerve Stimulation (TENS) for Acute Post- Operative Pain | matched; [7](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=7) |
| 10.3 | Inpatient Hospital Pain Rehabilitation Programs | matched; [7](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=7) |
| 10.4 | Outpatient Hospital Pain Rehabilitation Programs | matched; [9](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=9) |
| 10.5 | Autogenous Epidural Blood Graft | matched; [9](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=9) |
| 10.6 | Anesthesia in Cardiac Pacemaker Surgery | matched; [9](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=9) |
| 20 | Cardiovascular System | matched; [10](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=10) |
| 20.1 | Vertebral Artery Surgery | matched; [10](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=10) |
| 20.2 | Extracranial - Intracranial (EC-IC) Arterial Bypass Surgery | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=12) |
| 20.3 | Thoracic Duct Drainage (TDD) in Renal Transplants | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=12) |
| 20.4 | Implantable Cardioverter Defibrillators (ICDs) | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=12) |
| 20.5 | Extracorporeal Immunoadsorption (ECI) Using Protein A Columns (RETIRED) | matched; [16](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=16) |
| 20.6 | Transmyocardial Revascularization (TMR) | matched; [16](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=16) |
| 20.7 | Percutaneous Transluminal Angioplasty (PTA) (Various Effective Dates Below) | matched; [17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=17) |
| 20.8 | Cardiac Pacemakers (Various Effective Dates Below) | matched; [20](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=20) |
| 20.8.1 | Cardiac Pacemaker Evaluation Services | matched; [25](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=25) |
| 20.8.1.1 | Transtelephonic Monitoring of Cardiac Pacemakers | matched; [26](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=26) |
| 20.8.2 | Self-Contained Pacemaker Monitors | matched; [29](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=29) |
| 20.8.3 | Single Chamber and Dual Chamber Permanent Cardiac Pacemakers | matched; [30](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=30) |
| 20.8.4 | Leadless Pacemakers | matched; [32](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=32) |
| 20.9 | Artificial Hearts And Related Devices (RETIRED) | matched; [34](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=34) |
| 20.9.1 | Ventricular Assist Devices (Various Effective Dates Below) | matched; [34](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=34) |
| 20.10 | Cardiac Rehabilitation Programs(RETIRED) | matched; [38](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=38) |
| 20.10.1 | Cardiac Rehabilitation Programs for Chronic Heart Failure | matched; [38](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=38) |
| 20.11 | Intraoperative Ventricular Mapping | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=39) |
| 20.12 | Diagnostic Endocardial Electrical Stimulation (Pacing) | matched; [40](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=40) |
| 20.13 | HIS Bundle Study | matched; [40](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=40) |
| 20.14 | Plethysmography | matched; [41](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=41) |
| 20.15 | Electrocardiographic Services | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=43) |
| 20.16 | Cardiac Output Monitoring By Thoracic Electrical Bioimpedance (TEB) – Various Effective Dates Below | matched; [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=47) |
| 20.17 | Noninvasive Tests of Carotid Function | matched; [49](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=49) |
| 20.18 | Carotid Body Resection/Carotid Body Denervation | matched; [49](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=49) |
| 20.19 | Ambulatory Blood Pressure Monitoring | matched; [50](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=50) |
| 20.20 | External Counterpulsation (ECP) Therapy for Severe Angina (Effective March 20, 2006) | matched; [51](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=51) |
| 20.21 | Chelation Therapy for Treatment of Atherosclerosis | matched; [52](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=52) |
| 20.22 | Ethylenediamine-Tetra-Acetic (EDTA) Chelation Therapy for Treatment of Atherosclerosis | matched; [53](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=53) |
| 20.23 | Fabric Wrapping of Abdominal Aneurysms | matched; [53](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=53) |
| 20.24 | Displacement Cardiography | matched; [53](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=53) |
| 20.25 | Cardiac Catheterization Performed in Other Than a Hospital Setting (RETIRED) | matched; [54](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=54) |
| 20.26 | Partial Ventriculectomy | matched; [54](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=54) |
| 20.27 | Cardiointegram (CIG) as an Alternative to Stress Test or Thallium Stress Test | matched; [55](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=55) |
| 20.28 | Therapeutic Embolization | matched; [55](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=55) |
| 20.29 | Hyperbaric Oxygen Therapy | matched; [55](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=55) |
| 20.30 | Microvolt T-Wave Alternans (MTWA) | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=57) |
| 20.31 | Intensive Cardiac Rehabilitation (ICR) Programs | matched; [58](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=58) |
| 20.31.1 | Pritikin Program (Effective August 12, 2010) | matched; [59](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=59) |
| 20.31.2 | Ornish Program for Reversing Heart Disease (Effective August 12, 2010 | matched; [59](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=59) |
| 20.31.3 | Benson-Henry Institute Cardiac Wellness Program (Effective May 6, 2014) | matched; [60](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=60) |
| 20.32 | Transcatheter Aortic Valve Replacement (TAVR) | matched; [61](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=61) |
| 20.33 | Transcatheter Edge-to-Edge Repair (TEER) for Mitral Valve Regurgitation | matched; [66](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=66) |
| 20.34 | Percutaneous Left Atrial Appendage Closure (LAAC) | matched; [72](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=72) |
| 20.35 | Supervised Exercise Therapy (SET) for Symptomatic Peripheral Artery Disease (PAD) | matched; [77](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=77) |
| 20.36 | Implantable Pulmonary Artery Pressure Sensors for Heart Failure Management | matched; [78](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=78) |
| 20.37 | Transcatheter Tricuspid Valve Replacement (TTVR) | matched; [84](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=84) |
| 20.38 | Transcatheter Edge-to-Edge Repair for Tricuspid Valve Regurgitation (T-TEER) | matched; [88](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=88) |
| 20.39 | Cardiac Contractility Modulation (CCM) for Heart Failure (HF) | matched; [92](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=92) |
| 20.40 | Renal Denervation for Uncontrolled Hypertension | matched; [96](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=96) |
| 30 | Complementary and Alternative Medicine | matched; [102](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=102) |
| 30.1 | Biofeedback Therapy | matched; [102](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=102) |
| 30.1.1 | Biofeedback Therapy for the Treatment of Urinary Incontinence | matched; [102](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=102) |
| 30.2 | Thermogenic Therapy | matched; [103](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=103) |
| 30.3 | Acupuncture | matched; [103](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=103) |
| 30.3.1 | Acupuncture for Fibromyalgia | matched; [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=104) |
| 30.3.2 | Acupuncture for Osteoarthritis | matched; [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=104) |
| 30.3.3 | Acupuncture for Chronic Lower Back Pain (cLBP) | matched; [105](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=105) |
| 30.4 | Electrosleep Therapy (RETIRED) | matched; [106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=106) |
| 30.5 | Transcendental Meditation | matched; [107](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=107) |
| 30.6 | Intravenous Histamine Therapy | matched; [107](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=107) |
| 30.7 | Laetrile and Related Substances | matched; [107](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=107) |
| 30.8 | Cellular Therapy | matched; [108](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=108) |
| 30.9 | Transillumination Light Scanning, or Diaphanography | matched; [108](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=108) |
| 40 | Endocrine System and Metabolism | matched; [109](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=109) |
| 40.1 | Diabetes Outpatient Self-Management Training | matched; [109](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=109) |
| 40.2 | Home Blood Glucose Monitors | matched; [109](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=109) |
| 40.3 | Closed-Loop Blood Glucose Control Device (CBGCD) | matched; [110](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=110) |
| 40.4 | Insulin Syringe | matched; [111](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=111) |
| 40.5 | Treatment of Obesity | matched; [111](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=111) |
| 40.7 | Outpatient Intravenous Insulin Treatment (Effective December 23, 2009) | matched; [111](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=111) |
| 50 | Ear, Nose and Throat (ENT) | matched; [112](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=112) |
| 50.1 | Speech Generating Devices | matched; [112](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=112) |
| 50.2 | Electronic Speech Aids | matched; [114](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=114) |
| 50.3 | Cochlear Implantation (Effective April 4, 2005) | matched; [114](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=114) |
| 50.4 | Tracheostomy Speaking Valve | matched; [115](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=115) |
| 50.5 | Oxygen Treatment of Inner Ear/Carbon Therapy | matched; [116](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=116) |
| 50.6 | Tinnitus Masking (RETIRED) | matched; [116](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=116) |
| 50.7 | Cochleostomy With Neurovascular Transplant for Meniere’s Disease | matched; [116](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=116) |
| 50.8 | Ultrasonic Surgery | matched; [116](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=116) |
| 60 | Emergency Medicine | matched; [117](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=117) |
| 70 | Evaluation and Management of Patients - Office/hospital/home | matched; [117](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=117) |
| 70.1 | Consultations With a Beneficiary’s Family and Associates | matched; [117](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=117) |
| 70.2 | Consultation Services Rendered by a Podiatrist in a Skilled Nursing Facility | matched; [118](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=118) |
| 70.3 | Physician’s Office Within an Institution - Coverage of Services and Supplies Incident to a Physician’s Services | matched; [120](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=120) |
| 70.4 | Pronouncement of Death | matched; [121](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=121) |
| 70.5 | Hospital and Skilled Nursing Facility Admission Diagnostic Procedures | matched; [121](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=121) |
| 80 | Eye | matched; [122](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=122) |
| 80.1 | Hydrophilic Contact Lens for Corneal Bandage | matched; [122](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=122) |
| 80.2 | Photodynamic Therapy | matched; [122](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=122) |
| 80.2.1 | Ocular Photodynamic Therapy (OPT) - Effective April 3, 2013 | matched; [123](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=123) |
| 80.3 | Photosensitive Drugs | matched; [125](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=125) |
| 80.3.1 | Verteporfin - Effective April 3, 2013 | matched; [125](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=125) |
| 80.4 | Hydrophilic Contact Lenses | matched; [127](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=127) |
| 80.5 | Scleral Shell | matched; [127](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=127) |
| 80.6 | Intraocular Photography | matched; [128](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=128) |
| 80.7 | Refractive Keratoplasty | matched; [128](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=128) |
| 80.7.1 | Keratoplasty | matched; [129](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=129) |
| 80.8 | Endothelial Cell Photography | matched; [129](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=129) |
| 80.9 | Computer Enhanced Perimetry | matched; [129](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=129) |
| 80.10 | Phaco-Emulsification Procedure - Cataract Extraction | matched; [130](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=130) |
| 80.11 | Vitrectomy | matched; [130](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=130) |
| 80.12 | Intraocular Lenses (IOLs) | matched; [130](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=130) |

## Part 2

- [CMS PDF](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf) | 86 PDF pages | TOC PDF pages 1–3 | body PDF pages 4–80 | transmittal appendix starts at PDF page 81.
- Retrieved 2026-12-23T20:58:15.946260+00:00; SHA-256 `0464898c63e4f31d3f682d6f604121890b0b2dac648a1a9a3af5d071ff8ac35e`.
- PDF 1.6; created `D:20261005104534-04'00'`, modified `D:20261005104623-04'00'`; HTTP Last-Modified `Mon, 05 Oct 2026 15:31:15 GMT`.
- 104 numbered TOC entries: 104 matched, 0 missing, 0 ambiguous, 0 below the title similarity threshold. 104 numbered body heading candidates, including 0 extra; duplicate TOC IDs: none; duplicate body IDs: none; empty-text PDF pages: none; image-only PDF pages: none (no OCR performed).

**Title differences to review:**
- 90.2: TOC “Next-Generation Sequencing for Patients with Advanced Cancer”; body “Next Generation Sequencing (NGS) for Patients with Somatic (Acquired) and Germline (Inherited) Cancer” ([PDF page 6](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=6)).
- 110.19: TOC “Abarelix for the Treatment of Prostate Cancer (Effective March 15, 2005) (RETIRED)”; body “Abarelix for the Treatment of Prostate Cancer (RETIRED)” ([PDF page 24](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=24)).

**TOC entries and detected body headings**

| ID | TOC title | Result / body PDF page |
|---|---|---|
| 90 | Genetics | matched; [4](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=4) |
| 90.1 | Pharmacogenomic Testing to Predict Warfarin Responsiveness (Effective August 3, 2009) | matched; [4](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=4) |
| 90.2 | Next-Generation Sequencing for Patients with Advanced Cancer | matched; [6](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=6) |
| 100 | Gastrointestinal System | matched; [8](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=8) |
| 100.1 | Bariatric Surgery for Treatment of Co-morbid Conditions Related to Morbid Obesity (Effective September 24, 2013) | matched; [8](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=8) |
| 100.2 | Endoscopy | matched; [10](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=10) |
| 100.3 | 24-Hour Ambulatory Esophegeal pH Monitoring | matched; [11](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=11) |
| 100.4 | Esophageal Manometry | matched; [11](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=11) |
| 100.5 | Diagnostic Breath Analyses | matched; [11](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=11) |
| 100.6 | Gastric Freezing | matched; [11](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=11) |
| 100.7 | Colonic Irrigation | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=12) |
| 100.8 | Intestinal Bypass Surgery (RETIRED) | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=12) |
| 100.9 | Implantation of Anti-Gastroesophageal Reflux Device (RETIRED) | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=12) |
| 100.10 | Injection Sclerotherapy for Esophageal Variceal Bleeding | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=12) |
| 100.11 | Gastric Balloon for Treatment of Obesity (RETIRED) | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=12) |
| 100.12 | Gastrophotography | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=12) |
| 100.13 | Laproscopic Cholecystectomy | matched; [13](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=13) |
| 100.14 | Surgery for Diabetes (RETIRED) | matched; [13](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=13) |
| 110 | Hematology/Immunology/Oncology | matched; [13](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=13) |
| 110.1 | Hyperthermia for Treatment of Cancer | matched; [13](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=13) |
| 110.2 | Certain Drugs Distributed by the National Cancer Institute | matched; [13](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=13) |
| 110.3 | Anti-Inhibitor Coagulant Complex (AICC) | matched; [14](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=14) |
| 110.4 | Extracorporeal Photopheresis | matched; [14](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=14) |
| 110.5 | Granulocyte Transfusions | matched; [16](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=16) |
| 110.6 | Scalp Hypothermia During Chemotherapy to Prevent Hair Loss | matched; [17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=17) |
| 110.7 | Blood Transfusions | matched; [17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=17) |
| 110.8 | Blood Platelet Transfusions | matched; [18](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=18) |
| 110.8.1 | Stem Cell Transplantation (RETIRED) | matched; [18](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=18) |
| 110.9 | Antigens Prepared for Sublingual Administration | matched; [18](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=18) |
| 110.10 | Intravenous Iron Therapy | matched; [19](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=19) |
| 110.11 | Food Allergy Testing and Treatment | matched; [19](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=19) |
| 110.12 | Challenge Ingestion Food Testing | matched; [19](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=19) |
| 110.13 | Cytotoxic Food Tests | matched; [19](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=19) |
| 110.14 | Apheresis (Therapeutic Pheresis) | matched; [20](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=20) |
| 110.15 | Ultrafiltration, Hemoperfusion and Hemofiltration | matched; [21](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=21) |
| 110.16 | Nonselective (Random) Transfusions and Living Related Donor Specific Transfusions (DST) in Kidney Transplantation | matched; [22](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=22) |
| 110.17 | Anti-Cancer Chemotherapy for Colorectal Cancer (RETIRED) | matched; [22](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=22) |
| 110.18 | Aprepitant for Chemotherapy-Induced Emesis | matched; [23](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=23) |
| 110.19 | Abarelix for the Treatment of Prostate Cancer (Effective March 15, 2005) (RETIRED) | matched; [24](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=24) |
| 110.20 | Blood Brain Barrier Osmotic Disruption for Treatment of Brain Tumors (Effective March 20, 2007) | matched; [24](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=24) |
| 110.21 | Erythropoiesis Stimulating Agents (ESAs) in Cancer and Related Neoplastic Conditions | matched; [25](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=25) |
| 110.22 | Autologous Cellular Immunotherapy Treatment (Effective June 30, 2011) | matched; [26](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=26) |
| 110.23 | Stem Cell Transplantation (Formerly 110.8.1) (Various Effective Dates Below) | matched; [28](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=28) |
| 110.24 | Chimeric Antigen Receptor (CAR) T-cell therapy | matched; [34](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=34) |
| 120 | Infectious Diseases | matched; [35](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=35) |
| 130 | Mental Health | matched; [35](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=35) |
| 130.1 | Inpatient Hospital Stays for the Treatment of Alcoholism | matched; [35](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=35) |
| 130.2 | Outpatient Hospital Services for Treatment of Alcoholism | matched; [37](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=37) |
| 130.3 | Chemical Aversion Therapy for Treatment of Alcoholism | matched; [37](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=37) |
| 130.4 | Electrical Aversion Therapy for Treatment of Alcoholism | matched; [38](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=38) |
| 130.5 | Treatment of Alcoholism and Drug Abuse in a Freestanding Clinic | matched; [38](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=38) |
| 130.6 | Treatment of Drug Abuse (Chemical Dependency) | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=39) |
| 130.7 | Withdrawal Treatments for Narcotic Addictions | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=39) |
| 130.8 | Hemodialysis for Treatment of Schizophrenia | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=39) |
| 140 | Miscellaneous Surgical Procedures | matched; [40](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=40) |
| 140.1 | Abortion | matched; [40](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=40) |
| 140.2 | Breast Reconstruction Following Mastectomy | matched; [40](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=40) |
| 140.4 | Plastic Surgery to Correct “Moon Face" | matched; [40](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=40) |
| 140.5 | Laser Procedures | matched; [41](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=41) |
| 140.6 | Wrong Surgical or Other Invasive Procedure Performed on a Patient (Effective January 15, 2009) | matched; [41](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=41) |
| 140.7 | Surgical or Other Invasive Procedure Performed on the Wrong Body Part (Effective January 15, 2009) | matched; [42](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=42) |
| 140.8 | Surgical or Other Invasive Procedure Performed on the Wrong Patient (Effective January 15, 2009) | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=43) |
| 140.9 | Gender Reassignment Surgery for Gender Dysphoria | matched; [44](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=44) |
| 150 | Musculoskeletal  System | matched; [44](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=44) |
| 150.1 | Manipulation | matched; [44](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=44) |
| 150.2 | Osteogenic Stimulator | matched; [45](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=45) |
| 150.3 | Bone (Mineral) Density Studies (Effective January 1, 2007) | matched; [46](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=46) |
| 150.5 | Diathermy Treatment | matched; [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=47) |
| 150.6 | Vitamin B12 Injections to Strengthen Tendons, Ligaments, etc., of the Foot | matched; [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=47) |
| 150.7 | Prolotherapy, Joint Sclerotherapy, and Ligamentous Injections with Sclerosing Agents | matched; [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=47) |
| 150.8 | Fluidized Therapy Dry Heat for Certain Musculoskeletal Disorders | matched; [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=47) |
| 150.9 | Arthroscopic Lavage and Arthroscopic Debridement for the Osteoarthritic Knee (Effective June 11, 2004) | matched; [48](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=48) |
| 150.10 | Lumbar Artificial Disc Replacement (LADR) (Effective August 14, 2007) | matched; [49](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=49) |
| 150.11 | Thermal Intradiscal Procedures (Effective September 29, 2008) | matched; [49](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=49) |
| 150.12 | Collagen Meniscus Implant (Effective May 25, 2010) | matched; [50](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=50) |
| 150.13 | Percutaneous Image-guided Lumbar Decompression (PILD) for Lumbar Spinal Stenosis (LSS) (Various Effective Dates Below) | matched; [51](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=51) |
| 150.20 | Reserved for Future Use | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=57) |
| 160 | Nervous System | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=57) |
| 160.1 | Induced Lesions of Nerve Tracts | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=57) |
| 160.2 | Treatment of Motor Function Disorders with Electric Nerve Stimulation | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=57) |
| 160.4 | Stereotactic Cingulotomy as a Means of Psychosurgery (RETIRED) | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=57) |
| 160.5 | Stereotaxic Depth Electrode Implantation | matched; [58](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=58) |
| 160.6 | Carotid Sinus Nerve Stimulator (RETIRED) | matched; [58](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=58) |
| 160.7 | Electrical Nerve Stimulators | matched; [58](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=58) |
| 160.7.1 | Assessing Patients Suitability for Electrical Nerve Stimulation Therapy | matched; [60](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=60) |
| 160.8 | Electroencephalographic Monitoring During Surgical Procedures Involving the Cerebral Vasculature | matched; [61](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=61) |
| 160.9 | Electroencephalographic (EEG) Monitoring During Open-Heart Surgery (RETIRED) | matched; [61](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=61) |
| 160.10 | Evoked Response Tests | matched; [61](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=61) |
| 160.12 | Neuromuscular Electrical Stimulator (NMES) | matched; [62](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=62) |
| 160.13 | Supplies Used in the Delivery of Transcutaneous Electrical Nerve Stimulation (TENS) and Neuromuscular Electrical Stimulation (NMES) | matched; [64](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=64) |
| 160.14 | Invasive Intracranial Pressure Monitoring | matched; [65](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=65) |
| 160.15 | Electrotherapy for Treatment of Facial Nerve Palsy (Bell’s Palsy) | matched; [65](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=65) |
| 160.16 | Vertebral Axial Decompression (VAX-D) | matched; [65](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=65) |
| 160.17 | L-Dopa | matched; [66](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=66) |
| 160.18 | Vagus Nerve Stimulation (VNS) | matched; [68](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=68) |
| 160.19 | Phrenic Nerve Stimulator | matched; [72](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=72) |
| 160.20 | Transfer Factor for Treatment of Multiple Sclerosis | matched; [72](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=72) |
| 160.21 | Telephone Transmission of EEGs | matched; [72](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=72) |
| 160.22 | Ambulatory EEG Monitoring (RETIRED) | matched; [73](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=73) |
| 160.23 | Sensory Nerve Conduction Threshold Tests (sNCTs) | matched; [73](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=73) |
| 160.24 | Deep Brain Stimulation for Essential Tremor and Parkinson’s Disease | matched; [74](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=74) |
| 160.25 | Multiple Electroconvulsive Therapy (MECT) | matched; [76](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=76) |
| 160.26 | Cavernous Nerves Electrical Stimulation With Penile Plethysmography - Effective August 24, 2006 | matched; [77](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=77) |
| 160.27 | Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP) | matched; [77](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=77) |

## Part 3

- [CMS PDF](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf) | 47 PDF pages | TOC PDF pages 1–2 | body PDF pages 3–45 | transmittal appendix starts at PDF page 46.
- Retrieved 2026-12-23T20:58:16.204456+00:00; SHA-256 `5bec186b990048fb13537e1b24373df7e0271d56a4a25e3bb993ea908aefce65`.
- PDF 1.6; created `D:20230810122939-04'00'`, modified `D:20230810123023-04'00'`; HTTP Last-Modified `Thu, 10 Aug 2023 16:32:07 GMT`.
- 42 numbered TOC entries: 42 matched, 0 missing, 0 ambiguous, 0 below the title similarity threshold. 42 numbered body heading candidates, including 0 extra; duplicate TOC IDs: none; duplicate body IDs: none; empty-text PDF pages: none; image-only PDF pages: none (no OCR performed).

**TOC entries and detected body headings**

| ID | TOC title | Result / body PDF page |
|---|---|---|
| 170 | Nonphysician Practitioner Services (PT/OT/SLP/Audiologists/CRNA) | matched; [3](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=3) |
| 170.1 | Institutional and Home Care Patient Education Programs | matched; [3](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=3) |
| 170.2 | Melodic Intonation Therapy | matched; [3](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=3) |
| 170.3 | Speech -Language Pathology Services for the Treatment of Dysphagia | matched; [4](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=4) |
| 180 | Nutrition | matched; [4](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=4) |
| 180.1 | Medical Nutrition Therapy (MNT) | matched; [4](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=4) |
| 180.2 | Enteral and Parenteral Nutritional Therapy (RETIRED) | matched; [5](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=5) |
| 190 | Pathology and Laboratory | matched; [5](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=5) |
| 190.1 | Histocompatibility Testing | matched; [5](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=5) |
| 190.2 | Diagnostic Pap Smears | matched; [6](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=6) |
| 190.3 | Cytogenetic Studies | matched; [6](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=6) |
| 190.4 | Electron Microscope (RETIRED) | matched; [7](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=7) |
| 190.5 | Sweat Test | matched; [7](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=7) |
| 190.6 | Hair Analysis | matched; [7](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=7) |
| 190.7 | Human Tumor Stem Cell Drug Sensitivity Assays | matched; [7](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=7) |
| 190.8 | Lymphocyte Mitogen Response Assays | matched; [8](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=8) |
| 190.9 | Serologic Testing for Acquired Immunodeficiency Syndrome (AIDS) | matched; [8](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=8) |
| 190.10 | Laboratory Tests - CRD Patients | matched; [9](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=9) |
| 190.11 | Home Prothrombin Time/International Normalized Ratio (PT/INR) Monitoring for Anticoagulation Management – (Effective March 19, 2008) | matched; [10](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=10) |
| 190.12 | Urine Culture, Bacterial | matched; [12](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=12) |
| 190.13 | Human Immunodeficiency Virus (HIV) Testing (Prognosis Including Monitoring) | matched; [14](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=14) |
| 190.14 | Human Immunodeficiency Virus (HIV) Testing (Diagnosis) | matched; [15](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=15) |
| 190.15 | Blood Counts | matched; [17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=17) |
| 190.16 | Partial Thromboplastin Time (PTT) | matched; [20](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=20) |
| 190.17 | Prothrombin Time (PT) | matched; [21](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=21) |
| 190.18 | Serum Iron Studies | matched; [23](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=23) |
| 190.19 | Collagen Crosslinks, Any Method | matched; [25](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=25) |
| 190.20 | Blood Glucose Testing | matched; [27](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=27) |
| 190.21 | Glycated Hemoglobin/Glycated Protein | matched; [28](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=28) |
| 190.22 | Thyroid Testing | matched; [30](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=30) |
| 190.23 | Lipid Testing | matched; [31](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=31) |
| 190.24 | Digoxin Therapeutic Drug Assay | matched; [33](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=33) |
| 190.25 | Alpha-fetoprotein | matched; [35](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=35) |
| 190.26 | Carcinoembryonic Antigen | matched; [35](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=35) |
| 190.27 | Human Chorionic Gonadotropin | matched; [36](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=36) |
| 190.28 | Tumor Antigen by Immunoassay – CA 125 | matched; [36](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=36) |
| 190.29 | Tumor Antigen by Immunoassay CA 15-3/CA 27.29 | matched; [37](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=37) |
| 190.30 | Tumor Antigen by Immunoassay CA 19-9 | matched; [38](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=38) |
| 190.31 | Prostate Specific Antigen | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=39) |
| 190.32 | Gamma Glutamyl Transferase | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=39) |
| 190.33 | Hepatitis Panel/Acute Hepatitis Panel | matched; [41](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=41) |
| 190.34 | Fecal Occult Blood Test | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part3.pdf#page=43) |

## Part 4

- [CMS PDF](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf) | 135 PDF pages | TOC PDF pages 1–4 | body PDF pages 5–125 | transmittal appendix starts at PDF page 126.
- Retrieved 2026-12-23T20:58:16.567147+00:00; SHA-256 `42e710275d552d121e1e5531b197c5a5da9a8d557b6acaa0e3635c9d3f0a4075`.
- PDF 1.6; created `D:20260602182921-04'00'`, modified `D:20260602183051-04'00'`; HTTP Last-Modified `Wed, 03 Jun 2026 13:01:28 GMT`.
- 136 numbered TOC entries: 136 matched, 0 missing, 0 ambiguous, 0 below the title similarity threshold. 136 numbered body heading candidates, including 0 extra; duplicate TOC IDs: none; duplicate body IDs: none; empty-text PDF pages: [106]; image-only PDF pages: [106] (no OCR performed).

**Title differences to review:**
- 210.4: TOC “Smoking and Tobacco-Use Cessation Counseling (Effective March 22, 2005) (RETIRED)”; body “Smoking and Tobacco-Use Cessation Counseling (RETIRED)” ([PDF page 13](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=13)).
- 220.6: TOC “Positron Emission Tomography (PET) Scans  (Effective April 6, 2009) (RETIRED)”; body “Positron Emission Tomography (PET) Scans (RETIRED)” ([PDF page 42](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=42)).
- 220.6.16: TOC “FDG PET for Infection and Inflammation (Effective March 19, 2008) (RETIRED)”; body “FDG PET for Infection and Inflammation (RETIRED)” ([PDF page 47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47)).
- 240.2.2: TOC “Home Oxygen Use to Treat Cluster Headache (CH) (Effective January 4, 2011) (RETIRED)”; body “Home Oxygen Use to Treat Cluster Headache (CH) (RETIRED)” ([PDF page 65](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=65)).
- 250.5: TOC “Dermal Injections for the Treatment of Facila Lipodystrophy Syndrome (LDS)”; body “Dermal Injections for the Treatment of Facial Lipodystrophy Syndrome (LDS) - Effective March 23, 2010” ([PDF page 76](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=76)).

**TOC entries and detected body headings**

| ID | TOC title | Result / body PDF page |
|---|---|---|
| 200 | Pharmacology | matched; [5](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=5) |
| 200.1 | Nesiritide for Treatment of Heart Failure Patients (Effective March 2, 2006) | matched; [5](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=5) |
| 200.2 | Nebulized Beta Adrenergic Agonist Therapy for Lung Diseases - (Effective September 10, 2007) | matched; [5](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=5) |
| 200.3 | Monoclonal Antibodies Directed Against Amyloid for the Treatment of Alzheimer’s Disease (AD) | matched; [6](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=6) |
| 210 | Prevention | matched; [8](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=8) |
| 210.1 | Prostate Cancer Screening Tests | matched; [8](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=8) |
| 210.2 | Screening Pap Smears and Pelvic Examinations for Early Detection of Cervical or Vaginal Cancer | matched; [9](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=9) |
| 210.2.1 | Screening for Cervical Cancer with Human Papillomavirus (HPV) Testing (Effective July 9, 2015) | matched; [10](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=10) |
| 210.3 | Colorectal Cancer Screening Tests | matched; [11](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=11) |
| 210.4 | Smoking and Tobacco-Use Cessation Counseling (Effective March 22, 2005) (RETIRED) | matched; [13](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=13) |
| 210.4.1 | Counseling to Prevent Tobacco Use (Effective August 25, 2010) | matched; [13](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=13) |
| 210.5 | Diabetes Screening Tests (Effective January 1, 2005) | matched; [14](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=14) |
| 210.6 | Screening for Hepatitis B Virus (HBV) Infection | matched; [14](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=14) |
| 210.7 | Screening for Human Immunodeficiency Virus (HIV) | matched; [16](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=16) |
| 210.8 | Screening and Behavioral Counseling Interventions in Primary Care to Reduce Alcohol Misuse (Effective October 14, 2011) | matched; [17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=17) |
| 210.9 | Screening for Depression in Adults (Effective October 14, 2011) | matched; [19](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=19) |
| 210.10 | Screening for Sexually Transmitted Infections (STIs) and High Intensity Behavioral Counseling (HIBC) to Prevent STIs | matched; [20](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=20) |
| 210.11 | Intensive Behavioral Therapy for Cardiovascular Disease | matched; [23](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=23) |
| 210.12 | Intensive Behavioral Therapy for Obesity | matched; [25](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=25) |
| 210.13 | Screening for Hepatitis C Virus (HCV) in Adults | matched; [27](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=27) |
| 210.14 | Lung Cancer Screening with Low Dose Computed Tomography (LDCT) | matched; [28](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=28) |
| 210.15 | Pre-Exposure Prophylaxis (PrEP) for Human Immunodeficiency Virus (HIV) Prevention | matched; [30](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=30) |
| 220 | Radiology | matched; [31](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=31) |
| 220.1 | Computed Tomography (CT) | matched; [31](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=31) |
| 220.2 | Magnetic Resonance Imaging (MRI) (Various Effective Dates Below) | matched; [33](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=33) |
| 220.2.1 | Magnetic Resonance Spectroscopy (RETIRED) | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=39) |
| 220.3 | Magnetic Resonance Angiography (RETIRED) | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=39) |
| 220.4 | Mammograms | matched; [39](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=39) |
| 220.5 | Ultrasound Diagnostic Procedures (Effective May 22, 2007) | matched; [40](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=40) |
| 220.6 | Positron Emission Tomography (PET) Scans  (Effective April 6, 2009) (RETIRED) | matched; [42](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=42) |
| 220.6.1 | PET for Perfusion of the Heart (Various Effective Dates) | matched; [42](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=42) |
| 220.6.2 | FDG PET for Lung Cancer (RETIRED) | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43) |
| 220.6.3 | FDG PET for Esophageal Cancer (RETIRED) | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43) |
| 220.6.4 | FDG PET for Colorectal Cancer (RETIRED) | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43) |
| 220.6.5 | FDG PET for Lymphoma (RETIRED) | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43) |
| 220.6.6 | FDG PET for Melanoma (RETIRED) | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43) |
| 220.6.7 | FDG PET for Head and Neck Cancers (RETIRED) | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43) |
| 220.6.8 | FDG PET for Myocardial Viability | matched; [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43) |
| 220.6.9 | FDG PET for Refractory Seizures | matched; [44](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=44) |
| 220.6.10 | FDG PET for Breast Cancer (RETIRED) | matched; [44](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=44) |
| 220.6.11 | FDG PET for Thyroid Cancer (RETIRED) | matched; [44](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=44) |
| 220.6.12 | FDG PET for Soft Tissue Sarcoma (RETIRED) | matched; [44](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=44) |
| 220.6.13 | FDG Positron Emission Tomography (PET) for Dementia and Neurodegenerative Diseases (Effective September 15, 2004) | matched; [44](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=44) |
| 220.6.14 | FDG PET for Brain, Cervical, Ovarian, Pancreatic, Small Cell Lung, and Testicular Cancers (RETIRED) | matched; [46](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=46) |
| 220.6.15 | FDG PET for All Other Cancer Indications Not Previously Specified (RETIRED) | matched; [46](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=46) |
| 220.6.16 | FDG PET for Infection and Inflammation (Effective March 19, 2008) (RETIRED) | matched; [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47) |
| 220.6.17 | Positron Emission Tomography (PET) (FDG) for Oncologic Conditions - (Effective June 11, 2013) | matched; [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47) |
| 220.6.19 | Positron Emission Tomography NaF-18 (NaF-18 PET) to Identify Bone Metastasis of Cancer (Effective February 26, 2010) | matched; [49](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=49) |
| 220.6.20 | Beta Amyloid Positron Emission Tomography (PET) in Dementia and Neurodegenerative Disease (RETIRED) | matched; [50](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=50) |
| 220.7 | Xenon Scan (RETIRED) | matched; [50](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=50) |
| 220.8 | Nuclear Radiology Procedure (RETIRED) | matched; [50](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=50) |
| 220.9 | Digital Subtraction Angiography (DSA) | matched; [50](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=50) |
| 220.10 | Portable Hand-Held X-Ray Instrument | matched; [50](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=50) |
| 220.11 | Thermography | matched; [51](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=51) |
| 220.12 | Single Photon Emission Computed Tomograph (SPECT) | matched; [51](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=51) |
| 220.13 | Percutaneous Image-Guided Breast Biopsy | matched; [51](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=51) |
| 230 | Renal and Genitourinary System - ESRD Services | matched; [52](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=52) |
| 230.1 | Treatment of Kidney Stones | matched; [52](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=52) |
| 230.2 | Uroflowmetric Evaluations | matched; [52](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=52) |
| 230.3 | Sterilization | matched; [52](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=52) |
| 230.4 | Diagnosis and Treatment of Impotence | matched; [53](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=53) |
| 230.5 | Gravlee Jet Washer | matched; [53](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=53) |
| 230.6 | Vabra Aspirator | matched; [53](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=53) |
| 230.7 | Water Purification and Softening Systems Used in Conjunction With Home Dialysis | matched; [54](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=54) |
| 230.8 | Non-Implantable Pelvic Floor Electrical Stimulator | matched; [55](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=55) |
| 230.9 | Cryosurgery of Prostate | matched; [55](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=55) |
| 230.10 | Incontinence Control Devices | matched; [56](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=56) |
| 230.11 | Diagnostic Pap Smears (RETIRED) | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=57) |
| 230.12 | Dimethyl Sulfoxide (DMSO) | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=57) |
| 230.13 | Peridex CAPD Filter Set | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=57) |
| 230.14 | Ultrafiltration Monitor | matched; [57](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=57) |
| 230.15 | Electrical Continence Aid | matched; [58](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=58) |
| 230.16 | Bladder Stimulators (Pacemakers) | matched; [58](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=58) |
| 230.17 | Urinary Drainage Bags | matched; [58](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=58) |
| 230.18 | Sacral Nerve Stimulation for Urinary Incontinence | matched; [58](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=58) |
| 230.19 | Levocarnitine for Use in the Treatment of Carnitine Deficiency in ESRD Patients | matched; [59](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=59) |
| 240 | Respiratory System | matched; [60](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=60) |
| 240.1 | Lung Volume Reduction Surgery (Reduction Pneumoplasty) (Various Effective Dates Below) | matched; [60](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=60) |
| 240.2 | Home Use of Oxygen | matched; [62](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=62) |
| 240.2.1 | Home Use of Oxygen in Approved Clinical Trials (Effective March 20, 2006) | matched; [64](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=64) |
| 240.2.2 | Home Oxygen Use to Treat Cluster Headache (CH) (Effective January 4, 2011) (RETIRED) | matched; [65](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=65) |
| 240.3 | Heat Treatment, Including the Use of Diathermy and Ultra-Sound for Pulmonary Conditions | matched; [65](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=65) |
| 240.4 | Continuous Positive Airway Pressure (CPAP) Therapy for Obstructive Sleep Apnea (OSA) (Effective March 13, 2008) | matched; [65](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=65) |
| 240.4.1 | Sleep Testing for Obstructive Sleep Apnea (OSA) (Effective March 3, 2009) | matched; [68](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=68) |
| 240.5 | Intrapulmonary Percussive Ventilator (IPV) | matched; [69](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=69) |
| 240.6 | Transvenous (Catheter) Pulmonary Embolectomy (RETIRED) | matched; [69](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=69) |
| 240.7 | Postural Drainage Procedures and Pulmonary Exercises | matched; [69](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=69) |
| 240.8 | Pulmonary Rehabilitation Services | matched; [70](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=70) |
| 240.9 | Noninvasive Positive Pressure Ventilation (NIPPV) in the Home for the Treatment of Chronic Respiratory Failure (CRF) Consequent to Chronic Obstructive Pulmonary Disease (COPD) | matched; [71](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=71) |
| 250 | Skin | matched; [75](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=75) |
| 250.1 | Treatment of Psoriasis | matched; [75](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=75) |
| 250.2 | Hemorheograph | matched; [75](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=75) |
| 250.3 | Intravenous Immune Globulin for the Treatment of Autoimmune Mucocutaneous Blistering Diseases | matched; [75](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=75) |
| 250.4 | Treatment of Actinic Keratosis | matched; [76](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=76) |
| 250.5 | Dermal Injections for the Treatment of Facila Lipodystrophy Syndrome (LDS) | matched; [76](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=76) |
| 260 | Transplantation - Solid Organ Transplants | matched; [77](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=77) |
| 260.1 | Adult Liver Transplantation | matched; [77](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=77) |
| 260.2 | Pediatric Liver Transplantation | matched; [79](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=79) |
| 260.3 | Pancreas Transplants (Effective April 26, 2006) | matched; [79](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=79) |
| 260.3.1 | Islet Cell Transplantation in the Context of a Clinical Trial | matched; [81](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=81) |
| 260.4 | Reserved | matched; [82](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=82) |
| 260.5 | Intestinal and Multi-Visceral Transplantation (Effective May 11, 2006) | matched; [82](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=82) |
| 260.6 | Dental Examination Prior to Kidney Transplantation | matched; [83](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=83) |
| 260.7 | Lymphocyte Immune Globulin, Anti-Thymocyte Globulin (Equine) | matched; [84](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=84) |
| 260.8 | Reserved | matched; [84](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=84) |
| 260.9 | Heart Transplants | matched; [84](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=84) |
| 260.10 | Heartsbreath Test for Heart Transplant Rejection (Effective December 8, 2008) | matched; [86](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=86) |
| 270 | Wound Treatment | matched; [87](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=87) |
| 270.1 | Electrical Stimulation (ES) and Electromagnetic Therapy for the Treatment of Wounds – (Effective July 1, 2004) | matched; [87](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=87) |
| 270.2 | Noncontact Normothermic Wound Therapy (NNWT) | matched; [88](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=88) |
| 270.3 | Blood-Derived Products for Chronic Non-Healing Wounds – (Various Effective Dates Below) | matched; [88](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=88) |
| 270.4 | Treatment of Decubitus Ulcers | matched; [90](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=90) |
| 270.5 | Porcine Skin and Gradient Pressure Dressings | matched; [90](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=90) |
| 270.6 | Infrared Therapy Devices (Effective October 24, 2006) | matched; [90](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=90) |
| 280 | Medical and Surgical Supplies | matched; [91](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=91) |
| 280.1 | Durable Medical Equipment Reference List (Effective May 5, 2005) | matched; [91](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=91) |
| 280.2 | White Cane for Use by a Blind Person | matched; [101](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=101) |
| 280.3 | Mobility Assistive Equipment (MAE) (Effective May 5, 2005) | matched; [102](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=102) |
| 280.4 | Seat Lift | matched; [107](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=107) |
| 280.6 | Pneumatic Compression Devices | matched; [107](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=107) |
| 280.7 | Hospital Beds | matched; [109](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=109) |
| 280.8 | Air-Fluidized Bed | matched; [110](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=110) |
| 280.10 | Prosthetic Shoe | matched; [112](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=112) |
| 280.11 | Corset Used as Hernia Support | matched; [113](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=113) |
| 280.12 | Sykes Hernia Control | matched; [113](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=113) |
| 280.13 | Transcutaneous Electrical Nerve Stimulators (TENS) (RETIRED) | matched; [113](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=113) |
| 280.14 | Infusion Pumps | matched; [113](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=113) |
| 280.15 | INDEPENDENCE iBOT 4000 Mobility System (Effective July 27, 2006) | matched; [118](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=118) |
| 280.16 | Seat Elevation Equipment (Power Operated) on Power Wheelchairs (Effective May 16, 2023) | matched; [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=119) |
| 290 | Nursing Services | matched; [120](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=120) |
| 290.1 | Home Health Visits to a Blind Diabetic | matched; [120](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=120) |
| 290.2 | Home Health Nurses’ Visits to Patients Requiring Heparin Injections | matched; [122](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=122) |
| 300 | Diagnostic Tests Not Otherwise Classified | matched; [122](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=122) |
| 300.1 | Obsolete or Unreliable Diagnostic Tests | matched; [122](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=122) |
| 310 | Clinical Trials | matched; [124](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=124) |
| 310.1 | Routine Costs in Clinical Trials (Effective July 9, 2007) | matched; [124](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=124) |
