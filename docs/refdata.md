# Licence-gated reference data (`shd-refdata`)

Most Australian reference data that synthetic records need cannot be bundled with this AGPL
project: the PBS Schedule, SNOMED CT-AU and AMT, RCPA SPIA and the full LOINC release. Their
licences forbid redistribution, but they do not forbid use. `shd-refdata` gets them onto your
machine without the repository ever redistributing them. It works in four steps:

1. It shows you the **licensor's own terms**: the PBS copyright page, or the rights statement
   the NCTS feed publishes for each release. It then shows our summary and what the terms mean
   for anything generated from the data.
2. It records your acceptance against a SHA-256 of that exact wording. If the licensor changes
   the wording, you are asked again. There is no blanket `--yes`. A non-interactive acceptance
   must name the source: `--accept-licence pbs-schedule-csv`.
3. It downloads into a per-user directory outside any repository and verifies the licensor's
   published SHA-256 where there is one. It refuses to keep its cache inside a git work tree.
4. It writes a manifest for each release recording the source's restrictions. Before writing
   a corpus, a generator calls `synthetichealthdata.refdata.require(sources_used,
   Profile.PUBLIC, ...)`, and that fails closed on anything that may not be published.

Accepting terms in this tool does not grant you a licence. For sources whose licensor runs an
account system (NCTS, loinc.org), you register and accept there. The tool then uses your own
credentials, and the project never ships or shares any.

## Install and use

```bash
uv sync
```

```bash
uv run shd-refdata list
```

```bash
uv run shd-refdata show pbs-schedule-csv
```

```bash
uv run shd-refdata fetch pbs-schedule-csv
```

```bash
uv run shd-refdata status
```

On a terminal, `fetch` and `accept` show the terms and ask you to type the source id. In
scripts, pass `--accept-licence SOURCE` once you have read the terms with `show`.

| Source id | What | How | Needs |
|---|---|---|---|
| `pbs-schedule-csv` | PBS Schedule, monthly "PBS API CSV files" bundle (about 5 MB) | Download from pbs.gov.au | Nothing beyond acceptance |
| `pbs-date-of-supply` | PBS and RPBS prescriptions supplied by item, latest full financial year (about 36 MB), with the item-to-drug map (ATC5) | Download from pbs.gov.au | Nothing beyond acceptance |
| `snomed-ct-au-rf2-snapshot` | SNOMED CT-AU RF2 snapshot, including AMT (about 400 MB) | NCTS syndication | `NCTS_CLIENT_ID`, `NCTS_CLIENT_SECRET` |
| `amt-tsv` | AMT release as TSV (about 24 MB) | NCTS syndication | as above |
| `sctau-refset-bundle` | SNOMED CT-AU reference sets, FHIR bundle | NCTS syndication | as above |
| `ncts-fhir-bundle-r4` | NCTS value sets, code systems and concept maps, FHIR R4 | NCTS syndication | as above |
| `spia-fhir-bundle-stu3` | RCPA SPIA, FHIR STU3 bundle (the feed's only SPIA release, from 2019) | NCTS syndication | as above |
| `loinc` | Full LOINC release | `shd-refdata import loinc Loinc_2.81.zip` after downloading from loinc.org | A loinc.org account |
| `hl7au-fhir-test-data` | HL7 AU FHIR conformance fixtures (CC0) | GitHub archive of the current commit | Nothing |
| `abs-nhs-2022` | ABS National Health Survey 2022, Table 3 (CC BY 4.0) | Download from abs.gov.au | Nothing |
| `abs-nhms-2022-24` | ABS National Health Measures Survey 2022–24, Table 3 (CC BY 4.0) | Download from abs.gov.au | Nothing |
| `abs-census-2021-poa` | ABS Census 2021, people by postal area (CC BY 4.0) | ABS Data API | Nothing |

Create NCTS client credentials in your NCTS account (Clients section). `NCTS_TOKEN_URL`
overrides the token endpoint if the Agency moves it.

The cache lives in the platform's user data directory: `~/.local/share/synthetichealthdata/refdata` on Linux, `~/Library/Application Support/...` on macOS, `%LOCALAPPDATA%\...` on Windows. Set `SHD_REFDATA_HOME` to put it elsewhere. `shd-refdata where` prints it.

## Output profiles

| Profile | Allows |
|---|---|
| `local` | Any source you have accepted, for use on your own machine |
| `public` | Only sources whose terms, together with any permission the project holds, allow onward redistribution and commercial use, with no share-alike. Today: `hl7au-fhir-test-data`, `abs-nhs-2022`, `abs-nhms-2022-24`, `abs-census-2021-poa`, `pbs-schedule-csv` and `pbs-date-of-supply` |

`cloud_llm_refusals()` lists sources whose content must not be put into a prompt for a cloud
model.

## LOINC

By the maintainer's decision (27 November 2026), this project does not distribute LOINC content
(names, descriptions, tables) until LOINC's licence is clarified. LOINC **codes** may be used in
synthetic records: a code without LOINC's text is fair use. The cohort generator does exactly
that, with its own test names. An imported LOINC release (`shd-refdata import loinc`) stays on
your machine, and a corpus that reproduces its content is `local` only.

With a release zip from loinc.org anywhere under `seed_data/LOINC/` (git ignores the folder),
`tests/test_loinc_release.py` checks every code the cohort sends: that it is in the release,
active, quantitative for a result, of the property its unit measures (substance or mass
concentration, count, ratio), on the right specimen, and for the right analyte: its component
must name the analyte, in plain words of the test's own, more specifically than it names any
other. It is skipped where no release is present, as in CI. Release 2.83 passed on
2026-11-30.

## Permissions beyond the licence

[`synthetichealthdata/refdata/permissions.toml`](../synthetichealthdata/refdata/permissions.toml)
records permissions the project holds beyond a source's published licence. Each grant turns on
named restriction flags for one source. It has one of two statuses:

- `assumed`: requested in writing and not yet received;
- `written`: received, with a reference.

The PBS grants (for the schedule and for the Date of Supply data) are **assumed** for now, on the maintainer's instruction. The maintainer
held written permission to reuse PBS data for EasyGP, and written confirmation for this
project has been requested.

While a grant is assumed, every corpus that relies on it lists the fact under `cautions` in
its manifest (`profiles.cautions()`), and `shd-refdata show` and `status` display it. When
the letter arrives, set `status = "written"` and add its reference. If permission is refused,
delete the grant: the source's own restrictions then apply again.

## PBS codes in generated notes

`synthetichealthdata.pbs` reads the cached schedule. `SyntheticHealthData.py` loads it when
it is present and then does three things:

- **It asks the model not to write codes.** The prompt says to name medicines and never write
  PBS codes.
- **It corrects code claims the model writes anyway.** `fix_pbs_codes()` finds "(PBS code:
  73219)", "[PBS Code: X8AD]", "authority code 12345" and similar claims:
  - an item code becomes the real code of the medicine named just before it, at the strength
    given if there is one;
  - an authority code becomes that medicine's streamlined authority code, matched to the
    patient's condition;
  - a claim with no listed medicine before it is removed. For example, losartan is not on the
    PBS.
- **It fills the `{pbs_authority}` placeholder** with a real streamlined code for a medicine
  the note names (`authority_code_for()`).

Each output directory gets a `corpus_manifest.json`. It lists the schedule used and any
cautions.

## Adding a source

Subclass `synthetichealthdata.refdata.spec.Source` and add it to `all_sources()`. A source
needs four things:

- the licence, with the licensor's URL;
- `licence_text()`, which returns the licensor's own words, or raises
  `LicenceTextUnavailable` rather than guessing;
- the restriction flags, set to `False` wherever there is doubt;
- `discover()`, `fetch()` and `check()`, or `import_version()` for an import-only source.

Tests use a fake transport and never touch the network. The live checks are marked `network`:

```bash
uv run pytest -m network
```
