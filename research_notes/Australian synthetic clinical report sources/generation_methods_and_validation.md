# Generation methods and validation for longitudinally consistent synthetic clinical narratives (Australian context)

Research cut-off: 27 Nov 2026. About 19 search/fetch calls. Most sources are arXiv preprints, which are not peer reviewed. Items marked "[background, unverified this session]" come from general knowledge and were not checked against a source in this session. The report writer should treat them as leads, not citations.

## 1. Architectures: which give the best fidelity and controllability?

### Takeaway
The best-supported pattern for 2024–2026 is "structured-first, then narrate". A simulator or an ordered event timeline holds the patient state, and an LLM renders each document from that state plus all prior events, with a validator loop after each step. Two other approaches suit narrower jobs. Knowledge-graph-conditioned generation (MedSyn) helps per-document realism and rare codes. Agent-based simulated consultation (AgentClinic) is built for evaluating agents, not for producing records. No published system yet combines a real disease-progression simulator such as Synthea with LLM narration across GP, pathology, imaging and specialist documents. For this project that would be largely original work.

### Cited Findings
- **NHS England longitudinal pipeline (arXiv 2606.26879, 25 Jun 2026).** This is the closest published analogue to the target design. It has five stages:
  1. Synthea UK generates base demographics; only Synthea's initial patient-generation step is used.
  2. GPT-4o adds details such as next-of-kin.
  3. Admissions are generated from hand-picked reasons, with an LLM adding specialty, ward, medications, past history and length of stay.
  4. An LLM builds a "simple" event list (six event types), then enriches it.
  5. One note is generated per event, followed by augmentation: LLM abbreviations, typos via the `typo` package, and staff sign-offs.

  Consistency mechanisms:
  - each note is generated from the patient information plus all prior events;
  - an LLM validator loops to improve journey realism;
  - a per-note faithfulness validator checks the note against its event and the journey so far;
  - each staff member keeps a persistent writing persona and a random typo rate;
  - a temporal test checks that timestamps never go backwards.

  GPT-4o is the default model, with regex cleaning of structured outputs and an LLM fallback. — [arXiv 2606.26879](https://arxiv.org/html/2606.26879v1)
- **Release and limitations of the NHS pipeline.** Only a "Silver" dataset is released: 70 patients (50 adult, 20 paediatric), about 20–50 notes each, not clinician-reviewed. "Gold" (clinician-reviewed) and "Bronze" tiers are planned. It ships as `patients.csv`, `admissions.csv` and `synthetic_clinical_notes.csv` on GitHub and Hugging Face; the dataset licence was not stated in the fetched text. The listed limitations are:
  - cases skew toward "average" and under-represent rare cases;
  - documentation becomes homogenised;
  - hallucinated findings, inaccurate timelines and inconsistent patient states still occur.

  "Complex" journeys with complications are planned but not built. — [arXiv 2606.26879](https://arxiv.org/html/2606.26879v1)
- **Error compounding.** When generated notes feed later days, errors accumulate and cause drift and hallucination. Conditioning on ground-truth prior notes kept clinical consistency better. — [EMNLP 2025 Findings, temporal reasoning](https://aclanthology.org/2025.findings-emnlp.1128.pdf)
- **What Synthea does not do.** Generators such as Synthea "simulate patient-level data for benchmarking" but "do not attempt to simulate the narrative, physician-authored documentation". DENSE (longitudinal progress-note generation across visits) measures temporal consistency as the mean Sentence-BERT cosine similarity between adjacent notes. It reports a generated-to-gold ratio of 1.089 against MIMIC-III. — [DENSE, arXiv 2507.14079](https://arxiv.org/pdf/2507.14079)
- **Australianised Synthea from CSIRO AEHRC (Diouf, Grimes et al., MEDINFO 2023).** It localises names and time zones, adds Australian disease modules (asthma, osteoarthritis, cystic fibrosis and others), and is driven by public aggregate statistics with no real patient data. Output can be exported as FHIR. The authors' own caveat is that the model "may deviate from Australian healthcare intricacies" because modules are literature-based. — [Griffith repository](https://research-repository.griffith.edu.au/items/72eabf86-d519-4451-bb65-08accab5cdc4); [HISA slides](https://airdrive.eventsair.com/eventsairaueprod/production-hisa-public/ab5424f7dd96434ca0215524f24a65f0); [DOI 10.3233/SHTI231079](https://doi.org/10.3233/SHTI231079)
- **CSIRO's Australian Synthea dataset.** 117,258 synthetic Queensland patients on the CSIRO Data Access Portal, reported as CC BY 4.0 (DOI 10.25919/efcw-bm49). CSIRO says its current work is ML-based generation to capture more clinical complexity. — [CSIRO DAP](https://data.csiro.au/collection/csiro:61499); [Research Data Australia](https://researchdata.edu.au/australian-synthetic-healthcare-synthea/3378771); [CSIRO ISP group](https://research.csiro.au/isp/privacy-preserving-synthetic-data-generation/)
- **Data61's earlier government work.** Data61 ran large-scale privacy-preserving synthetic data projects for government, including about 17 years of synthetic longitudinal data in a 2018 project. — [CSIRO ISP](https://research.csiro.au/isp/privacy-preserving-synthetic-data-generation/)
- **MedSyn (Kumichev et al., ECML PKDD 2024).** It samples symptoms and real examples tied to a target ICD-10 code from a medical knowledge graph (built from WikiMed) and puts them in the prompt for GPT-4 or a fine-tuned LLaMA-7B. It released 41k Russian notes covering 219 ICD-10 codes and reports up to +17.8% classification accuracy on hard codes. Later work extracts knowledge directly from ICD metadata and standard vocabularies instead of querying a knowledge graph at runtime. — [arXiv 2408.02056](https://arxiv.org/abs/2408.02056); [rare ICD codes, arXiv 2511.14112](https://arxiv.org/html/2511.14112v1)
- **Asclepius (Kweon et al., Findings of ACL 2024).** It rewrites PMC-Patients case reports (anonymised, from PubMed Central) into 158k synthetic clinical notes with instruction–answer pairs, and trains 7B and 13B models. The 13B model is comparable to GPT-3.5-turbo on real notes zero-shot. This approach transforms the style of real case reports; it does not simulate longitudinal records. — [ACL Anthology 2024.findings-acl.305](https://aclanthology.org/2024.findings-acl.305); [arXiv 2309.00237](https://arxiv.org/abs/2309.00237)
- **SPARCLING (Lehmann & Werthebach, 7 Nov 2026).** It generates German discharge letters with character-exact PHI span labels by combining structured attribute sampling, template generation and red teaming. It reports higher diversity than public datasets and better de-identifiers when used for training. Code: github.com/Matt00n/phi_discharge_letter_generator. The paper is CC BY 4.0. — [arXiv 2611.10789](https://arxiv.org/abs/2611.10789)
- **SynthMedic.** An LLM pipeline for generating, correcting and validating synthetic discharge summaries. Only the title was seen. — [PubMed 40962129](https://pubmed.ncbi.nlm.nih.gov/40962129/)
- **AgentClinic (Schmidgall et al., 2024–2025).** Patient, doctor, measurement and moderator agents run sequential consultations, with 24 injectable cognitive biases, nine specialties and seven languages. Accuracy can drop to below a tenth of static MedQA accuracy, and the LLM playing the patient strongly affects results. Code and data: agentclinic.github.io. — [arXiv 2405.07960](https://arxiv.org/abs/2405.07960)
- **ESL-Bench.** An event-driven synthetic longitudinal benchmark for health agents. Only the title was seen; details were not verified. — [arXiv 2604.02834](https://arxiv.org/pdf/2604.02834)

### Inferences
- For controllability and labels, the strongest design for this project is a hybrid. A deterministic state model (Australian Synthea modules, or a lighter custom state machine reusing ReportTriage's lab scenario generator) owns all facts: problems, medications, results, dates and clinicians. LLMs only render text. This avoids the NHS pipeline's main weakness, which is that the journey itself is LLM-generated and can hallucinate patient state.
- Generate each document from the canonical structured state, not from earlier LLM-written text, to avoid the drift the EMNLP 2025 paper found.
- Agent-based consultation simulation is useful for realistic GP note text: the dialogue is turned into a SOAP note. But it adds cost and nondeterminism. Keep it optional, used only where a "free text history" section is needed.

### Gaps
- No published Synthea + LLM pipeline covers Australian GP progress notes, pathology, radiology and specialist letters together. "SynthEHRella" and an "EHRSHOT-like" narrative generator were not found in this session. EHRSHOT is a real-data Stanford benchmark [background, unverified this session].
- The NHS pipeline's code licence and quantitative evaluation results were not reported in the fetched text.
- The full text of the CSIRO MEDINFO paper (its evaluation) was not retrieved.

## 2. Ensuring correctness: grounding, constraints, round-trip checks, clinician review, noise, triage labels

### Takeaway
Correctness has to come from construction, not from the LLM. Sample every code, drug and result from reference data in the structured layer. Have the LLM emit text plus a structured echo checked against a schema. Verify by extracting entities from the text and comparing them with the ground truth. Put clinician review on a tiered subset (the NHS Gold/Silver/Bronze tiers are a usable template). Labels-by-construction pipelines such as SPARCLING show this works, and red-teaming variants produce hard cases.

### Cited Findings
- **Validators and tiered review.**
  - NHS pipeline: an LLM faithfulness validator compares each note with its source event and prior journey, and a deterministic temporal-ordering test checks timestamps. Clinician review is iterative and qualitative.
  - Defects that clinicians found: missing note types, red-flag rule-outs not recorded, vague admission reasons, notes that were too verbose, unrealistic abbreviations, unclear clinician roles.
  - Planned tiers: Gold (clinician-reviewed), Silver (LLM-validated) and Bronze (no validation).

  — [arXiv 2606.26879](https://arxiv.org/html/2606.26879v1)
- **Noise injection in the NHS pipeline.** LLM-inserted abbreviations, character typos via the `typo` Python package at a per-author rate, staff sign-offs, and a consistent persona per clinician. — [arXiv 2606.26879](https://arxiv.org/html/2606.26879v1)
- **Labels by construction.** SPARCLING samples structured attributes first and then generates the template and text, so labels are exact at character level. Red teaming adds adversarial and hard cases. — [arXiv 2611.10789](https://arxiv.org/abs/2611.10789)
- **Grounding in standard vocabularies.** The rare-ICD synthetic-note work grounds generation in ICD metadata and standard vocabularies instead of free LLM knowledge. — [arXiv 2511.14112](https://arxiv.org/html/2511.14112v1)
- **Incidental findings in real-data studies.** In a clinician-centred study of LLM discharge summaries, LLM narratives were more concise and coherent but less comprehensive, and had more unique errors than physician text. A separate step extracting incidental findings from radiology reports was rated appropriate for 93.5% of findings (from a search snippet). This supports treating "incidental finding carried through" as a measurable check. — [medRxiv 2026.06.03](https://www.medrxiv.org/content/10.64898/2026.06.03.26354858v1.full)

### Inferences
- **Grounding.** Never let the LLM invent PBS, MBS, AMT, SNOMED CT-AU or LOINC codes; this is the current failure mode. Pick codes and terms deterministically from downloaded reference sets and pass them in the prompt as fixed strings. The prompt should say "mention X by name, do not output codes", or codes can be stripped and re-inserted afterwards. Likely reference sources [background, unverified this session]:
  - SNOMED CT-AU and AMT via the CSIRO-run National Clinical Terminology Service, which needs a free licence and is not redistributable;
  - PBS item codes from the PBS public data and API;
  - LOINC and RCPA SPIA for pathology test names, units and reference intervals;
  - ICPC-2 for GP diagnoses.

  SNOMED and AMT licences likely forbid redistributing the content inside an AGPL repository. Ship code that downloads it, or use a small permissive subset.
- **Constrained decoding.** Ollama supports JSON-schema "format" structured outputs, and llama.cpp grammars, Outlines and XGrammar also exist [background, unverified this session]. Use them for a sidecar JSON listing the entities the model claims to have mentioned. The prose itself should not be constrained.
- **Round-trip check.** Run an independent extractor over the generated text: a different local LLM, or a rules-based or medspaCy pipeline. Compare its output with the ground-truth state for problems, medications (name, dose, frequency), result values and flags, laterality, dates and the seeded urgent finding. Reject or regenerate on mismatch, and log the mismatch rate as a quality KPI.
- **Triage scenario design**, reusing ReportTriage's clinician-authored priority bands:
  - each document carries an expected priority label assigned before generation;
  - "needle" scenarios put an urgent incidental finding (pulmonary nodule, AAA, suspicious mass) in a non-conclusion paragraph of a long imaging or specialist report;
  - "decoy" scenarios use alarming words in benign context, such as "no evidence of malignancy" or a finding that is stable compared with prior imaging;
  - "context-dependent" scenarios have urgency that depends on the record, for example a mild potassium rise in a patient newly started on spironolactone, or a creatinine change against a baseline.

  This needs a shared patient state; per-note generation cannot produce it.
- **Australian formatting noise** to add as deterministic post-processing, not LLM whim:
  - HL7 v2 ORU/REF message wrappers and plain-text widths typical of pathology lab output;
  - specialist letter conventions: "Dear Dr X, Thank you for referring…", "Kind regards", cc lists, provider numbers;
  - dictation artefacts such as "full stop" and homophones;
  - copy-forward of the prior note's medication list, Australian date format (DD/MM/YYYY), and AU spelling ("haemoglobin", "oesophageal", "paediatric").

  Formats from Best Practice and MedicalDirector are not publicly documented [background, unverified this session].

### Gaps
- No published Australian clinician-review protocol for synthetic notes was found. The NHS process is qualitative only.
- No published study measured round-trip entity agreement on Synthea-derived narratives. The search found none, so this would likely be original work.
- The SPARCLING verification internals (round-trip or constraint checks) were not retrievable because the PDF text did not extract.

## 3. Open-weight models for local clinical text generation: licences and known weaknesses

### Takeaway
For an AGPL project, the cleanest options are Apache-2.0 general models: Qwen3 / Qwen2.5 (most sizes), OLMo 2 (fully open, including data), Mistral's Apache-licensed models, and reportedly Gemma 4. Llama 3.x and Gemma 1–3 / MedGemma carry custom terms, which are usable without payment but are not OSI open source. Medical fine-tunes are not clearly better at writing realistic notes than strong general instruction models, and all of them default to US spelling and US conventions.

### Cited Findings
- **Licence summary (secondary sources; verify against the official texts).**
  - Qwen3: Apache-2.0. One source claims a 100M MAU cap, which conflicts with the others.
  - OLMo 2: Apache-2.0, with open data and code.
  - Gemma 1–3: Gemma Terms of Use plus the Prohibited Use Policy.
  - Gemma 4: reportedly Apache-2.0 since 2 Apr 2026.
  - Llama 3.3: Community License with a 700M MAU threshold; derivatives stay bound by it and need the attribution notice.

  — [braindetox licence guide](https://braindetox.kr/en/posts/open_weight_model_license_guide.html); [aiwiki comparison](https://www.aiwiki.ai/wiki/open_weight_license_comparison); [Gemma 4 Apache](https://www.mindstudio.ai/blog/gemma-4-apache-2-license-commercial-use)
- **MedGemma.** Use is governed by the Health AI Developer Foundations (HAI-DEF) terms, which must be accepted on Hugging Face. The GitHub repo code is Apache-2.0 but the model is under HAI-DEF. Google describes the weights as open and runnable anywhere, and the July 2025 announcement launched the HAI-DEF collection. — [MedGemma model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1); [google-health/medgemma](https://github.com/google-health/medgemma); [Google Research blog](https://research.google/blog/medgemma-our-most-capable-open-models-for-health-ai-development/)
- **Asclepius 7B/13B.** Weights, code and 158k synthetic notes are reported as public. It is built on Llama-family bases, so base-model terms likely apply. — [arXiv 2309.00237](https://arxiv.org/abs/2309.00237)
- **Patient-agent model choice.** In AgentClinic, the choice of LLM for the patient agent materially affects outcomes. Generator and simulator model choice matters, not just the evaluated model. — [arXiv 2405.07960](https://arxiv.org/abs/2405.07960)

### Inferences
- **Recommended local stack.** Qwen3 (or Qwen2.5) 14–32B instruct for rendering, under Apache-2.0. Use a different family (OLMo 2, Mistral Small or Gemma 4) as the round-trip extractor or judge, to reduce correlated errors.
- **Retire the deepseek-r1 distills for rendering** [background, unverified this session]. Reasoning distills emit long thinking traces and are poorly suited to stylistic document rendering. Their licence is MIT, but the base models' terms (Qwen or Llama) still apply.
- **Older medical fine-tunes** such as Meditron (Llama-2-based, Llama 2 licence) and OpenBioLLM (Llama-3-based, Llama 3 licence) [background, unverified this session] are optimised for QA benchmarks, not document style. Their licences add Llama obligations.
- **Australian conventions.**
  - Expect US spelling ("hemoglobin", "anemia"), US drug names ("acetaminophen" for paracetamol, "albuterol" for salbutamol), US units (mg/dL glucose instead of mmol/L) and US system names (Medicare/Medicaid, ICD-10-CM).
  - Mitigate with few-shot AU exemplars, an AU spelling and drug-name substitution post-pass, and unit and value insertion from the structured layer.
  - This was not quantified in any source found.
- **Cloud models.** Cloud LLMs (GPT-4o was used by NHS England) can be used safely here because inputs are fully synthetic. They are best for building a "gold" exemplar set and few-shot style templates, which then drive the local models.

### Gaps
- No benchmark of open models on Australian clinical spelling or conventions was found.
- The exact HAI-DEF terms text and the Qwen per-size licence exceptions were not verified. Some older Qwen2.5 sizes (3B, 72B) had different licences [background, unverified this session].

## 4. Evaluating synthetic clinical text: fidelity, utility and privacy metrics, tools, memorisation risk

### Takeaway
Current practice reports fidelity, utility and privacy together. Fidelity uses distributional and semantic similarity (MAUVE, embedding similarity, readability, LLM-as-judge) plus clinical-correctness checks. Utility is measured on downstream tasks. Privacy uses empirical tests (canaries, membership inference, nearest-neighbour distance to training text) even when DP is used. For a generator that never sees real notes, privacy risk comes mostly from what the base LLM memorised, so the main work is fidelity, consistency and label-correctness testing. Synthcity is Apache-2.0; SDV is under the Business Source License (not open source); SDMetrics is reportedly MIT. These tabular tools only cover the structured layer.

### Cited Findings
- **NHS evaluation suite.**
  - Readability: Flesch Reading Ease and Dale-Chall.
  - LLM-as-judge: fluency, groundedness and relevance, each scored 1–5.
  - Temporal coherence: fraction of patients with all events in order.

  Values were not reported. — [arXiv 2606.26879](https://arxiv.org/html/2606.26879v1)
- **Adjacent-note consistency metric.** DENSE uses mean Sentence-BERT cosine similarity between adjacent notes, with a generated:gold ratio of 1.089. — [arXiv 2507.14079](https://arxiv.org/pdf/2507.14079)
- **Joint evaluation framework.** One framework measures semantic fidelity, distributional alignment, memorisation and membership-inference vulnerability under one protocol. It finds that fine-tuning raises both utility and empirical privacy risk. — [Unified evaluation framework](https://avesis.istanbul.edu.tr/yayin/0142e8a0-4f4f-441d-bd13-e08b900e9076/a-unified-evaluation-framework-for-utility-and-privacy-risks-of-llm-generated-synthetic-text-data)
- **Canary testing.** A study measures MAUVE and perplexity for utility and canary leakage for privacy. It reports over 15% of unprotected generated text contained personal information, and that DP reduces both leakage and MAUVE. — [OpenReview QAgGWSFT4S](https://openreview.net/pdf?id=QAgGWSFT4S)
- **Document-level leakage.** Leakage should be assessed at document level (linked sensitive attributes), not only as isolated PII. — [OpenReview, Spanish clinical text](https://openreview.net/pdf?id=0hxBH0dEKu)
- **Multi-dimensional clinical evaluation.** A framework scores semantic fidelity, lexical diversity and plagiarism/distance-to-source, and states that n-gram overlap metrics are inadequate for clinical NLP. — [arXiv 2604.27014](https://arxiv.org/html/2604.27014v1)
- **DP clinical narratives from terminologies.** Evaluation covers fidelity (KL divergence over length distributions), ICD-coding utility, physician review and an empirical leakage check. — [arXiv 2509.10882](https://arxiv.org/pdf/2509.10882)
- **Survey of synthetic-data privacy metrics.** — [arXiv 2501.03941](https://arxiv.org/pdf/2501.03941)
- **Fidelity and privacy can diverge.** For LLM-based tabular generators, the models with the best fidelity and utility (e.g., Llama-3.3-70B, TabPFN-v2) showed the worst privacy leakage. — [arXiv 2512.08875](https://arxiv.org/pdf/2512.08875)
- **Real-data narrative studies** used BLEU, ROUGE-L, METEOR and embedding cosine alongside blinded physician review. — [medRxiv 2024.09.29](https://www.medrxiv.org/content/10.1101/2024.09.29.24314562.full.pdf)
- **Tool licences.**
  - SDV: Business Source License, which states it is "not an Open Source license".
  - Synthcity: Apache-2.0.
  - SDMetrics: listed as MIT by an aggregator only; confirm the LICENSE file.

  — [SDV docs](https://docs.sdv.dev/sdv/~/changes/T3ZD1DOoRUEqkmrAGBZp/reference/explore-sdv); [BSL text](https://mariadb.com/bsl); [synthcity GitHub](https://github.com/vanderschaarlab/synthcity); [depscope SDMetrics](https://depscope.dev/pkg/pypi/sdmetrics); [comparative study, arXiv 2506.17847](https://arxiv.org/html/2506.17847v1)

### Inferences
- **Suggested evaluation stack** for a triage-test generator:
  - **Correctness:** round-trip entity agreement, code validity against reference sets (target 0 invented codes), temporal ordering, and per-patient cross-document consistency (medications, problems, laterality, results).
  - **Label validity:** ReportTriage's priority band matches the clinician-assigned band. Clinicians review a stratified sample, oversampling needle and decoy scenarios.
  - **Realism:** blinded clinician "real vs synthetic" or realism Likert ratings; MAUVE or embedding distribution against any permissible real corpus; readability; diversity (distinct-n, self-BLEU) to catch homogenisation.
  - **Utility:** does the triage system's performance on synthetic data rank variants the same way it does on a small real or retrospective sample, if ethics allows.
- **Privacy for this project.** Since no real Australian notes are used for training or prompting, the main residual risk is base-model memorisation, for example reproducing MIMIC-like or case-report text. Run a cheap check for near-duplicates against public corpora and against prompts. Do not seed names or addresses from real directories; use synthetic name lists.
- **Tool use.** Use Synthcity or SDMetrics only for the tabular layer (demographic, problem and result distributions against AIHW/ABS aggregates). Avoid SDV under the AGPL constraint unless the BSL terms are acceptable.

### Gaps
- No standard benchmark for longitudinal cross-document consistency in synthetic narratives was found. DENSE's cosine metric measures similarity, not factual consistency.
- The primary LICENSE file for SDMetrics was not verified.

## 5. Australian guidance: OAIC, CSIRO/Data61, ABS, NHMRC, TGA, ADHA; is ethics approval needed?

### Takeaway
No Australian regulator was found to have published dedicated guidance on synthetic data. The applicable frameworks are:
- OAIC de-identification guidance: data with very low re-identification risk in its release context is not personal information.
- The OAIC–Data61 De-identification Decision-Making Framework (2017, partly out of date).
- The 2025 multi-regulator APPA anonymisation guide.
- The NHMRC National Statement (2025): exemption is only for non-identifiable data; review as lower-risk when in doubt.

Data simulated purely from public aggregates and expert-authored scenarios, with no real patient records, is very unlikely to be personal information. Ethics review is unlikely to be needed to generate it, but institutions decide exemptions. Any validation against real patient reports re-enters ethics and privacy scope.

### Cited Findings
- **OAIC on de-identified information.** Information that has undergone appropriate, robust de-identification is not personal information under the Privacy Act 1988 (Cth). De-identification is risk management, not exact science. The threshold is "very low" re-identification risk in the release context, and removing direct identifiers alone may be insufficient. — [OAIC: De-identification and the Privacy Act](https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/handling-personal-information/de-identification-and-the-privacy-act)
- **De-identification Decision-Making Framework.** OAIC and CSIRO Data61 published it in 2017; OAIC notes parts may be out of date. — [OAIC DDF](https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/handling-personal-information/de-identification-decision-making-framework)
- **OAIC data analytics guide.** It recommends de-identified data where possible; successfully de-identified data is generally outside the Privacy Act. — [OAIC Guide to Data Analytics and the APPs](https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/more-guidance/guide-to-data-analytics-and-the-australian-privacy-principles)
- **APPA anonymisation guide.** On 1 Aug 2025, privacy authorities including Australia's (APPA members) jointly published "Guide to Getting Started with Anonymisation", a five-step approach. Reported via the OAIC search results; the guide itself was not opened. — [OAIC site](https://oaic.gov.au/privacy/guidance-and-advice/de-identification-and-the-privacy-act)
- **NHMRC National Statement (2025).**
  - Institutions may exempt research using existing data containing only non-identifiable data.
  - Identifiable data cannot be used in exempt research.
  - Research using personal information without consent cannot be exempted (per the 2025 update summary).
  - Where exemption is doubtful, submit as lower-risk research.
  - Research using only public or aggregate data is listed as not needing review on its own.

  — [National Statement 2025 PDF](https://www.nhmrc.gov.au/sites/default/files/documents/attachments/publications/National-Statement-on-Ethical-Conduct-Human-Research-2025.pdf); [NHMRC consultation hub](https://consultations.nhmrc.gov.au/ethics-integrity/2025-national-statement-update-public-consultation/); [Mallesons summary](https://www.mallesons.com/au/en/insights/latest-thinking/update-to-the-national-statement-on-ethical-conduct-in-human-research.html); [WSU exemption guidance](https://www.westernsydney.edu.au/research/research-ethics-and-integrity/human-ethics/.useful-resources/guidance-on-ethics-review-exemption-1193430.pdf)
- **CSIRO AEHRC on its Australian Synthea data.** It uses only public aggregate statistics and no real patient data. — [Griffith repository](https://research-repository.griffith.edu.au/items/72eabf86-d519-4451-bb65-08accab5cdc4)
- **Australian sensitive-data community.** ARDC's Australian Sensitive Data Interest Group held a meeting on synthetic data in genomics and health. It is a community forum, not guidance. — [ARDC AUSDIG #31](https://ardc.edu.au/event/australian-sensitive-data-interest-group-meeting-31-synthetic-data-in-genomics-and-health/)
- **ADHA test data.**
  - ADHA conformance services maintain "conformance artefacts: test data, technical documents".
  - My Health Record NoC and CCD test data is supplied by the Services Australia OTS Liaison, not published openly.
  - The Clinical Package Validator checks CDA clinical documents, SMD messages and HL7 v2 messages.
  - No ADHA guidance specifically on synthetic patients was found.

  — [ADHA developer: testing & conformance](https://developer.digitalhealth.gov.au/resources/resource-topics/testing-and-conformance); [Test endpoints FAQ](https://developer.digitalhealth.gov.au/resources/faqs/what-are-test-endpoints); [Conformance framework](https://digitalhealth.gov.au/sites/default/files/documents/conformance-framework.pdf)

### Inferences
- A generator that uses only public aggregates (ABS, AIHW, PBS and MBS statistics), clinician-authored scenarios and LLMs with no real patient text in prompts produces data that is not "about" any identifiable individual. On the OAIC framing it is unlikely to be personal information. The project should still document this provenance in a data statement, because OAIC stresses context-based risk.
- **Ethics.** Generating and publishing such data is unlikely to be "human research" requiring HREC review. Two activities likely are, and need ethics or institutional approval: a clinician realism study (participants are clinicians, often negligible-risk or exempt by institution), and any comparison against real patient reports. This rests on the cited National Statement exemption rules; no source addressed synthetic data explicitly.
- **SaMD context** [background, unverified this session]. If ReportTriage became regulated Software as a Medical Device, TGA would expect clinical evidence on real-world performance. Synthetic data supports verification and regression testing but would not replace clinical validation.
- **Practical ADHA alignment.** Render pathology and imaging outputs as HL7 v2 ORU and specialist letters as REF/CDA-like text, so that Australian message validators such as the Clinical Package Validator can check structure.

### Gaps
- No OAIC page specifically on synthetic data was found.
- No standalone CSIRO Data61 "synthetic data guide", ABS synthetic data guidance, or TGA position on synthetic test data was found. These may not exist; the report should not cite them unless verified.
- The National Statement 2025 Chapter 5.1 text on exemptions was not read in full, and the search results mixed 2023 and 2025 wording.
- The content of the APPA 2025 anonymisation guide (and whether it mentions synthetic data) was not verified.
