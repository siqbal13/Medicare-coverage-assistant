# Milestone 2: retrieval strategy comparison

**Research results only — not current-policy presentation or coverage answers.** Entries marked retired or removed must never be presented as current. Other entries are text from the CMS manual snapshot dated 2026-12-23, not marked retired and not independently verified as current.

Five fixed questions; top 5 chunks per strategy, ranked independently by cosine similarity using the same local `sentence-transformers/all-MiniLM-L6-v2` model (revision `d13954661f83248295ba75c1ed411eef3b7b936e`), CPU inference and scoring. Scores are similarity values, not probabilities or coverage determinations.

**Fixed overlap:** section-bounded windows, including their heading, of up to 160 tokens with a target of 32 overlapping tokens, adjusted to word boundaries (1997 chunks). **Section-aware:** group whole extracted paragraphs within a section up to 160 tokens including the heading; split longer paragraphs into non-overlapping token windows (2118 chunks). Both index the same section text, including Part 1 section 70.2.1; the unnumbered foreword is excluded.

PDF page numbers are 1-based positions, not verified printed page numbers. Links open live CMS PDFs, which may change; the included snapshots are hash-verified. Excerpts are raw retrieved source text, not answers. Multiple results can come from the same section. Titles and boundaries are heuristic and may need review. Five examples do not establish retrieval accuracy or select a winning strategy. The Part 4 PDF page 106 flowchart is image-only and not embedded; NCD 280.3 uses written text only, with the [flowchart linked for reference](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106), not to decide individual eligibility.

## Top-ranked section by question

| Question | Fixed overlap | Section-aware |
|---|---|---|
| What does the manual say about mobility assistive equipment and wheelchair use in the home? | Part 4 §280.3 (0.7112, unknown) | Part 4 §280.3 (0.7185, unknown) |
| What does the manual say about foot exams for diabetic sensory neuropathy and loss of protective sensation? | Part 1 §70.2.1 (0.8161, unknown) | Part 1 §70.2.1 (0.8568, unknown) |
| What does the manual say about acupuncture for chronic low back pain? | Part 1 §30.3 (0.7593, unknown) | Part 1 §30.3.3 (0.7743, unknown) |
| What does the manual say about transcutaneous electrical nerve stimulation for chronic low back pain? | Part 2 §160.27 (0.7840, unknown) | Part 2 §160.27 (0.7843, unknown) |
| What does the manual say about FDG PET for lung cancer? | Part 4 §220.6.2 (0.8031, retired) | Part 4 §220.6.2 (0.8031, retired) |

## What does the manual say about mobility assistive equipment and wheelchair use in the home?

### Fixed overlap

1. **0.7112** — Part 4, section **280.3** (Mobility Assistive Equipment (MAE) (Effective May 5, 2005)); PDF page(s) [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=104); **unknown — not marked retired; current status unverified**.
   > resolved by the prescription of a cane or walker? a. The cane or walker should be appropriately fitted to the beneficiary for this evaluation. b. Assess the beneficiary’s ability to safely use a cane or walker. 6. Does the beneficiary’s typical environment support the use of wheelchairs including scooters/power-operated vehicles (POVs)? a. Determine wheth...

2. **0.6866** — Part 4, section **280.3** (Mobility Assistive Equipment (MAE) (Effective May 5, 2005)); PDF page(s) [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=104), [105](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=105); **unknown — not marked retired; current status unverified**.
   > beneficiary’s ability to safely use a manual wheelchair. NOTE: If the beneficiary is unable to self-propel a manual wheelchair, and if there is a caregiver who is available, willing, and able to provide assistance, a manual wheelchair may be appropriate. 8. Does the beneficiary have sufficient strength and postural stability to operate a POV/scooter? a. A...

3. **0.6866** — Part 4, section **280.3** (Mobility Assistive Equipment (MAE) (Effective May 5, 2005)); PDF page(s) [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=104); **unknown — not marked retired; current status unverified**.
   > such factors as physical layout, surfaces, and obstacles, which may render MAE unusable in the beneficiary’s home. 7. Does the beneficiary have sufficient upper extremity function to propel a manual wheelchair in the home to participate in MRADLs during a typical day? The manual wheelchair should be optimally configured (seating options, wheelbase, device...

4. **0.6646** — Part 4, section **280.15** (INDEPENDENCE iBOT 4000 Mobility System (Effective July 27, 2006)); PDF page(s) [118](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=118), [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > as a wheelchair used in the patient’s home that is reasonable and necessary for beneficiaries who have a personal mobility deficit sufficient to impair their participation in mobility-related activities of daily living (MRADL), such as toileting, feeding, dressing, grooming, and bathing in customary locations in the home. Determination of the presence of...

5. **0.6608** — Part 4, section **280.3** (Mobility Assistive Equipment (MAE) (Effective May 5, 2005)); PDF page(s) [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=104); **unknown — not marked retired; current status unverified**.
   > deformity in one or both upper extremities are relevant. b. A beneficiary with sufficient upper extremity function may qualify for a manual wheelchair. The appropriate type of manual wheelchair, i.e. light weight, etc., should be determined based on the beneficiary’s physical characteristics and anticipated intensity of use. c. The beneficiary's home shou...

### Section-aware

1. **0.7185** — Part 4, section **280.3** (Mobility Assistive Equipment (MAE) (Effective May 5, 2005)); PDF page(s) [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=104); **unknown — not marked retired; current status unverified**.
   > 6. Does the beneficiary’s typical environment support the use of wheelchairs including scooters/power-operated vehicles (POVs)? a. Determine whether the beneficiary’s environment will support the use of these types of MAE. b. Keep in mind such factors as physical layout, surfaces, and obstacles, which may render MAE unusable in the beneficiary’s home.

2. **0.7076** — Part 4, section **280.3** (Mobility Assistive Equipment (MAE) (Effective May 5, 2005)); PDF page(s) [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=104); **unknown — not marked retired; current status unverified**.
   > b. A beneficiary with sufficient upper extremity function may qualify for a manual wheelchair. The appropriate type of manual wheelchair, i.e. light weight, etc., should be determined based on the beneficiary’s physical characteristics and anticipated intensity of use. c. The beneficiary's home should provide adequate access, maneuvering space and surface...

3. **0.6910** — Part 4, section **280.3** (Mobility Assistive Equipment (MAE) (Effective May 5, 2005)); PDF page(s) [105](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=105), [107](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=107); **unknown — not marked retired; current status unverified**.
   > c. The beneficiary's home should provide adequate access, maneuvering space and surfaces for the operation of a power wheelchair. d. Assess the beneficiary’s ability to safely use a power wheelchair. NOTE: If the beneficiary is unable to use a power wheelchair, and if there is a caregiver who is available, willing, and able to provide assistance, a manual...

4. **0.6690** — Part 4, section **280.15** (INDEPENDENCE iBOT 4000 Mobility System (Effective July 27, 2006)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > wheelchair used in the patient’s home that is reasonable and necessary for beneficiaries who have a personal mobility deficit sufficient to impair their participation in mobility-related activities of daily living (MRADL), such as toileting, feeding, dressing, grooming, and bathing in customary locations in the home. Determination of the presence of a mob...

5. **0.6670** — Part 4, section **280.3** (Mobility Assistive Equipment (MAE) (Effective May 5, 2005)); PDF page(s) [104](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=104); **unknown — not marked retired; current status unverified**.
   > a. Safety considerations include personal risk to the beneficiary as well as risk to others. The determination of safety may need to occur several times during the process as the consideration focuses on a specific device. b. A history of unsafe behavior in other venues may be considered. 5. Can the functional mobility deficit be sufficiently resolved by...

## What does the manual say about foot exams for diabetic sensory neuropathy and loss of protective sensation?

### Fixed overlap

1. **0.8161** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > LOPS shall be diagnosed through sensory testing with the 5.07 monofilament using established guidelines, such as those developed by the National Institute of Diabetes and Digestive and Kidney Diseases guidelines. Five sites should be tested on the plantar surface of each foot, according to the National Institute of Diabetes and Digestive and Kidney Diseas...

2. **0.8109** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > history, and 2. A physical examination that must consist of at least the following elements: • Visual inspection of forefoot and hindfoot (including toe web spaces); • Evaluation of protective sensation; • Evaluation of foot structure and biomechanics; • Evaluation of vascular status and skin integrity; • Evaluation of the need for special footwear; and 3...

3. **0.8096** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > may get clues if the test is done rhythmically. Heavily callused areas should be avoided. As suggested by the American Podiatric Medicine Association, an absence of sensation at two or more sites out of 5 tested on either foot when tested with the 5.07 Semmes- Weinstein monofilament must be present and documented to diagnose peripheral neuropathy with los...

4. **0.7928** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > complications that typically afflict diabetics with the disease. Effective for services furnished on or after July 1, 2002, Medicare covers, as a physician service, an evaluation (examination and treatment) of the feet no more often than every six months for individuals with a documented diagnosis of diabetic sensory neuropathy and LOPS, as long as the be...

5. **0.7763** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [118](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=118), [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > the reduction in autonomic nerve functions may also inhibit wound healing. Diabetic sensory neuropathy with LOPS is a localized illness of the feet and falls within the regulation’s exception to the general exclusionary rule (see 42 CFR 411.15(l)(1)(i)). Foot exams for people with diabetic sensory neuropathy with LOPS are reasonable and necessary to allow...

### Section-aware

1. **0.8568** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > The examination includes: 1. A patient history, and 2. A physical examination that must consist of at least the following elements: • Visual inspection of forefoot and hindfoot (including toe web spaces); • Evaluation of protective sensation; • Evaluation of foot structure and biomechanics; • Evaluation of vascular status and skin integrity; • Evaluation...

2. **0.8174** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > Effective for services furnished on or after July 1, 2002, Medicare covers, as a physician service, an evaluation (examination and treatment) of the feet no more often than every six months for individuals with a documented diagnosis of diabetic sensory neuropathy and LOPS, as long as the beneficiary has not seen a foot care specialist for some other reas...

3. **0.7876** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > on the plantar surface of each foot, according to the National Institute of Diabetes and Digestive and Kidney Diseases guidelines. The areas must be tested randomly since the loss of protective sensation may be patchy in distribution, and the patient may get clues if the test is done rhythmically. Heavily callused areas should be avoided. As suggested by...

4. **0.7603** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [118](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=118); **unknown — not marked retired; current status unverified**.
   > Presently, peripheral neuropathy, or diabetic sensory neuropathy, is the most common factor leading to amputation in people with diabetes. In diabetes, sensory neuropathy is an anatomically diffuse process primarily affecting sensory and autonomic fibers; however, distal motor findings may be present in advanced cases. Long nerves are affected first, with...

5. **0.7480** — Part 1, section **70.2.1** (Services Provided for the Diagnosis and Treatment of Diabetic Sensory Neuropathy with Loss of Protective Sensation (aka Diabetic Peripheral Neuropathy)); PDF page(s) [119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119); **unknown — not marked retired; current status unverified**.
   > Diabetic sensory neuropathy with LOPS is a localized illness of the feet and falls within the regulation’s exception to the general exclusionary rule (see 42 CFR 411.15(l)(1)(i)). Foot exams for people with diabetic sensory neuropathy with LOPS are reasonable and necessary to allow for early intervention in serious complications that typically afflict dia...

## What does the manual say about acupuncture for chronic low back pain?

### Fixed overlap

1. **0.7593** — Part 1, section **30.3** (Acupuncture); PDF page(s) [103](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=103); **unknown — not marked retired; current status unverified**.
   > 30.3 - Acupuncture (Rev. 10337, Issued: 08-27-20, Effective: 01-21-20, Implementation: 06-24 - 20 - A/B MACs; 10-05-20-SSM Edits; 01- 04-21 - BR 13 CWF only) A. General Acupuncture is the selection and manipulation of specific acupuncture points by a variety of needling and non-needling techniques. B. Nationally Covered Indications Effective for claims wi...

2. **0.7380** — Part 1, section **30.3.3** (Acupuncture for Chronic Lower Back Pain (cLBP)); PDF page(s) [105](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=105); **unknown — not marked retired; current status unverified**.
   > 30.3.3 – Acupuncture for Chronic Lower Back Pain (cLBP) (Rev. 10337, Issued: 08-27-20, Effective: 01-21-20, Implementation: 06-24 - 20 - A/B MACs; 10-05-20-SSM Edits; 01- 04-21 - BR 13 CWF only) A. General Acupuncture is the selection and manipulation of specific acupuncture points by a variety of needling and non-needling techniques. B. Nationally Covere...

3. **0.7160** — Part 1, section **30.3.3** (Acupuncture for Chronic Lower Back Pain (cLBP)); PDF page(s) [105](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=105), [106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=106); **unknown — not marked retired; current status unverified**.
   > -needling techniques. B. Nationally Covered Indications Effective for services performed on or after January, 21, 2020, CMS will cover acupuncture for Medicare patients with chronic Lower Back Pain (cLBP.) Up to 12 visits in 90 days are covered for Medicare beneficiaries under the following circumstance: • For the purpose of this decision, cLBP is defined...

4. **0.7151** — Part 1, section **30.3.3** (Acupuncture for Chronic Lower Back Pain (cLBP)); PDF page(s) [105](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=105), [106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=106); **unknown — not marked retired; current status unverified**.
   > , not associated with metastatic, inflammatory, infectious, etc. disease); o not associated with surgery; and, o not associated with pregnancy. • An additional 8 sessions will be covered for those patients demonstrating an improvement. • No more than 20 acupuncture treatments may be administered annually. • Treatment must be discontinued if the patient is...

5. **0.7083** — Part 1, section **30.3.3** (Acupuncture for Chronic Lower Back Pain (cLBP)); PDF page(s) [106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=106); **unknown — not marked retired; current status unverified**.
   > accordance with applicable state requirements. Physician assistants (PAs), nurse practitioners (NPs)/clinical nurse specialists (CNSs) (as identified in 1861(aa)(5) of the Act), and auxiliary personnel may furnish acupuncture if they meet all applicable state requirements and have: • a masters or doctoral level degree in acupuncture or Oriental Medicine f...

### Section-aware

1. **0.7743** — Part 1, section **30.3.3** (Acupuncture for Chronic Lower Back Pain (cLBP)); PDF page(s) [106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=106); **unknown — not marked retired; current status unverified**.
   > Medicine (ACAOM); and,

2. **0.7644** — Part 1, section **30.3.3** (Acupuncture for Chronic Lower Back Pain (cLBP)); PDF page(s) [105](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=105), [106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=106); **unknown — not marked retired; current status unverified**.
   > • For the purpose of this decision, cLBP is defined as: o Lasting 12 weeks or longer; o nonspecific, in that it has no identifiable systemic cause (i.e., not associated with metastatic, inflammatory, infectious, etc. disease); o not associated with surgery; and, o not associated with pregnancy. • An additional 8 sessions will be covered for those patients...

3. **0.7639** — Part 1, section **30.3** (Acupuncture); PDF page(s) [103](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=103); **unknown — not marked retired; current status unverified**.
   > A. General Acupuncture is the selection and manipulation of specific acupuncture points by a variety of needling and non-needling techniques. B. Nationally Covered Indications Effective for claims with dates of service on and after January 21, 2020, acupuncture is only covered for chronic low back pain under section 1862(a)(1)(A) of the Social Security Ac...

4. **0.7380** — Part 1, section **30.3.3** (Acupuncture for Chronic Lower Back Pain (cLBP)); PDF page(s) [105](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=105); **unknown — not marked retired; current status unverified**.
   > 30.3.3 – Acupuncture for Chronic Lower Back Pain (cLBP) (Rev. 10337, Issued: 08-27-20, Effective: 01-21-20, Implementation: 06-24 - 20 - A/B MACs; 10-05-20-SSM Edits; 01- 04-21 - BR 13 CWF only) A. General Acupuncture is the selection and manipulation of specific acupuncture points by a variety of needling and non-needling techniques. B. Nationally Covere...

5. **0.7316** — Part 1, section **30.3.3** (Acupuncture for Chronic Lower Back Pain (cLBP)); PDF page(s) [106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=106); **unknown — not marked retired; current status unverified**.
   > • Treatment must be discontinued if the patient is not improving or is regressing. Physicians (as defined in 1861(r)(1) of the Social Security Act (the Act) may furnish acupuncture in accordance with applicable state requirements. Physician assistants (PAs), nurse practitioners (NPs)/clinical nurse specialists (CNSs) (as identified in 1861(aa)(5) of the A...

## What does the manual say about transcutaneous electrical nerve stimulation for chronic low back pain?

### Fixed overlap

1. **0.7840** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [78](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=78); **unknown — not marked retired; current status unverified**.
   > , through metastatic spread to the spine or pelvis, may elicit pain in the lower back as a symptom; and certain systemic diseases such as rheumatoid arthritis and multiple sclerosis manifest many debilitating symptoms of which low back pain is not the primary focus. B. Nationally Covered Indications Effective June 8, 2012, the Centers for Medicare & Medic...

2. **0.7657** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [77](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=77), [78](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=78); **unknown — not marked retired; current status unverified**.
   > 160.27 – Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP) (Rev. 149, Issued: 11-30-12, Effective: 06-08-12, Implementation: 01-07-13) The TENS is a type of electrical nerve stimulator that is employed to treat chronic intractable pain. This stimulator is attached to the surface of the patient’s skin over the peripheral n...

3. **0.7493** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [78](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=78); **unknown — not marked retired; current status unverified**.
   > all of the following conditions are met. In order to support additional research on the use of TENS for CLBP, we will cover this item under section 1862(a)(1)(E) of the Social Security Act (the Act) subject to all of the following conditions: 1. Coverage under this section expires three years after the publication of this decision on the CMS website. 2. T...

4. **0.7399** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [78](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=78); **unknown — not marked retired; current status unverified**.
   > of settings (in the patient’s home, a physician’s office, or in an outpatient clinic). Payment for TENS may be made under the durable medical equipment benefit. A. General For the purposes of this decision chronic low back pain (CLBP) is defined as: 1. an episode of low back pain that has persisted for three months or longer; and 2. is not a manifestation...

5. **0.7310** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [80](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=80); **unknown — not marked retired; current status unverified**.
   > effective use of TENS. See §160.7.1 for an explanation of coverage for assessing patients suitability for electrical nerve stimulation therapy. See §10.2 for an explanation of coverage of transcutaneous electrical nerve stimulation (TENS) for acute post-operative pain. Please note, §280.13Transcutaneous Electrical Nerve Stimulators (TENS) NCD has been rem...

### Section-aware

1. **0.7843** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [79](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=79); **unknown — not marked retired; current status unverified**.
   > i. The clinical research study is not designed to exclusively test toxicity or disease pathophysiology in healthy individuals. Trials of all medical technologies measuring therapeutic outcomes as one of the objectives meet this standard only if the disease or condition being studied is life threatening as defined in 21 CFR §312.81(a) and the patient has n...

2. **0.7712** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [78](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=78); **unknown — not marked retired; current status unverified**.
   > 2. is not a manifestation of a clearly defined and generally recognizable primary disease entity. For example, there are cancers that, through metastatic spread to the spine or pelvis, may elicit pain in the lower back as a symptom; and certain systemic diseases such as rheumatoid arthritis and multiple sclerosis manifest many debilitating symptoms of whi...

3. **0.7585** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [80](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=80); **unknown — not marked retired; current status unverified**.
   > m. The research study protocol explicitly discusses how the results are or are not expected to be generalizable to the Medicare population to infer whether Medicare patients may benefit from the intervention. Separate discussions in the protocol may be necessary for populations eligible for Medicare due to age, disability or Medicaid eligibility. C. Natio...

4. **0.7583** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [78](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=78); **unknown — not marked retired; current status unverified**.
   > In order to support additional research on the use of TENS for CLBP, we will cover this item under section 1862(a)(1)(E) of the Social Security Act (the Act) subject to all of the following conditions: 1. Coverage under this section expires three years after the publication of this decision on the CMS website.

5. **0.7457** — Part 2, section **160.27** (Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP)); PDF page(s) [77](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=77); **unknown — not marked retired; current status unverified**.
   > 160.27 – Transcutaneous Electrical Nerve Stimulation (TENS) for Chronic Low Back Pain (CLBP) (Rev. 149, Issued: 11-30-12, Effective: 06-08-12, Implementation: 01-07-13) The TENS is a type of electrical nerve stimulator that is employed to treat chronic intractable pain. This stimulator is attached to the surface of the patient’s skin over the

## What does the manual say about FDG PET for lung cancer?

### Fixed overlap

1. **0.8031** — Part 4, section **220.6.2** (FDG PET for Lung Cancer (RETIRED)); PDF page(s) [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.2 - FDG PET for Lung Cancer (RETIRED) (Rev. 11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.2 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

2. **0.7432** — Part 4, section **220.6.15** (FDG PET for All Other Cancer Indications Not Previously Specified (RETIRED)); PDF page(s) [46](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=46), [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.15- FDG PET for All Other Cancer Indications Not Previously Specified (RETIRED) (Rev.11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.15 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

3. **0.7217** — Part 4, section **220.6.14** (FDG PET for Brain, Cervical, Ovarian, Pancreatic, Small Cell Lung, and Testicular Cancers (RETIRED)); PDF page(s) [46](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=46); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.14- FDG PET for Brain, Cervical, Ovarian, Pancreatic, Small Cell Lung, and Testicular Cancers (RETIRED) (Rev. 11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.14 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

4. **0.7092** — Part 4, section **220.6.3** (FDG PET for Esophageal Cancer (RETIRED)); PDF page(s) [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.3 - FDG PET for Esophageal Cancer (RETIRED) (Rev.11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.3 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

5. **0.6970** — Part 4, section **220.6.7** (FDG PET for Head and Neck Cancers (RETIRED)); PDF page(s) [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.7- FDG PET for Head and Neck Cancers (RETIRED) (Rev. 11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.7 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

### Section-aware

1. **0.8031** — Part 4, section **220.6.2** (FDG PET for Lung Cancer (RETIRED)); PDF page(s) [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.2 - FDG PET for Lung Cancer (RETIRED) (Rev. 11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.2 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

2. **0.7432** — Part 4, section **220.6.15** (FDG PET for All Other Cancer Indications Not Previously Specified (RETIRED)); PDF page(s) [46](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=46), [47](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.15- FDG PET for All Other Cancer Indications Not Previously Specified (RETIRED) (Rev.11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.15 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

3. **0.7217** — Part 4, section **220.6.14** (FDG PET for Brain, Cervical, Ovarian, Pancreatic, Small Cell Lung, and Testicular Cancers (RETIRED)); PDF page(s) [46](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=46); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.14- FDG PET for Brain, Cervical, Ovarian, Pancreatic, Small Cell Lung, and Testicular Cancers (RETIRED) (Rev. 11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.14 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

4. **0.7092** — Part 4, section **220.6.3** (FDG PET for Esophageal Cancer (RETIRED)); PDF page(s) [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.3 - FDG PET for Esophageal Cancer (RETIRED) (Rev.11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.3 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.

5. **0.6970** — Part 4, section **220.6.7** (FDG PET for Head and Neck Cancers (RETIRED)); PDF page(s) [43](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=43); **retired — retired/removed, not current**; explicit replacement: [220.6.17](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=47).
   > 220.6.7- FDG PET for Head and Neck Cancers (RETIRED) (Rev. 11892; Issued: 03-09-23; Effective: 04-10-23; Implementation:04-10-23) Please note section 220.6.7 has been removed from the NCD Manual and replaced with section 220.6.17 effective April 3, 2009.
