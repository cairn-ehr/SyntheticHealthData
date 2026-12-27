"""python -m synthetichealthdata.cohort OUT [--patients N] [--seed S] [--as-of YYYY-MM-DD]"""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from synthetichealthdata.cohort import remote
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.hl7_codes import PROFILES
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="python -m synthetichealthdata.cohort",
        description="Draw a synthetic Australian general-practice cohort and write its "
        "pathology feed (HL7 v2.4), record context (JSON Lines), manifest, and the "
        "same cohort as one SQLite file.",
    )
    p.add_argument("out", type=Path)
    p.add_argument("--patients", type=int, default=100)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 11, 1))
    p.add_argument("--years", type=float, default=3.0, help="length of each patient's history")
    p.add_argument(
        "--chronic-share",
        type=float,
        default=0.8,
        help="share of adult patients with at least one chronic condition",
    )
    p.add_argument(
        "--practices",
        type=int,
        help="how many practices the patients come from (default: what a cohort of this size "
        "would come from, one practice for up to about 4,000 adults)",
    )
    p.add_argument(
        "--child-share",
        type=float,
        help="share of patients under 18 (default: the share of GP attenders, [population] in "
        "children.toml; with --remote, of remote residents; 0 for an adult cohort)",
    )
    p.add_argument(
        "--remote",
        nargs="?",
        const=True,
        metavar="COMMUNITY",
        help="make the cohort the one clinic of a remote Aboriginal and Torres Strait Islander "
        "community: its patients live there and have its residents' status, origin and ages, a "
        "third of them children (docs/cohort.md). Name a community of data/remote.toml, such as "
        "'Halls Creek' or Aurukun, or give the option alone, after OUT, and the seed draws one. "
        "Not with a --practices above 1",
    )
    p.add_argument(
        "--identity-noise",
        type=float,
        default=0.0,
        help="0 (default): every message carries the practice's clean record of the patient. "
        "1: each laboratory, imaging practice, clinic and hospital holds its own registration "
        "of a patient and sends under it, some people are registered twice, some facts are "
        "missing, a few people have only one name, at the rates of [identity] in cohort.toml; "
        "the record says what differs. Other values scale the rates.",
    )
    p.add_argument(
        "--glomerular-disease",
        type=float,
        default=1.0,
        metavar="N",
        help="new glomerular disease in adults, at N times the published rates (default 1: one "
        "cohort of 3,000 patients in fourteen has such a patient; 50 gives three or four in each; "
        "0 gives none; at most 1000). A cohort at more than 1 is for testing and does not show how "
        "common the disease is. None with --remote",
    )
    p.add_argument(
        "--narrate",
        metavar="MODEL",
        help="rewrite documents with this local model; a rewrite that changes a fact "
        "is rejected and the template kept",
    )
    p.add_argument(
        "--narrate-url",
        metavar="URL",
        default="http://127.0.0.1:8000/v1",
        help="OpenAI-compatible server for --narrate (default %(default)s, oMLX; ollama is "
        "http://127.0.0.1:11434/v1)",
    )
    p.add_argument(
        "--letters-hl7",
        action="store_true",
        help="also write the specialist letters and discharge summaries as REF^I12 to "
        "letters.hl7 (they are always in cohort.sqlite); keep that file away from a laboratory "
        "reader, which rejects them",
    )
    p.add_argument(
        "--hl7-profile",
        choices=PROFILES,
        default="strict",
        help="'strict' (default) follows the ADRM: no NTE, a display segment in every result "
        "group, SNOMED CT-AU document types in letters. 'compatible' keeps the older shape "
        "where it differs: the synthetic marker in an NTE, an imaging report as FT segments, "
        "LOINC document types (docs/cohort.md)",
    )
    args = p.parse_args(argv)
    if args.child_share is not None and not 0 <= args.child_share <= 1:
        p.error(f"--child-share must be from 0 to 1, not {args.child_share}")
    if not 0 <= args.glomerular_disease <= 1000:
        p.error(f"--glomerular-disease must be from 0 to 1000, not {args.glomerular_disease}")
    place = args.remote
    if place is not None:
        if args.practices not in (None, 1):
            p.error("--remote is one practice: it cannot be used with --practices")
        if place is True:
            place = remote.drawn(args.seed)
        elif place not in remote.places():
            p.error(f"--remote: no community {place!r}; one of: {', '.join(remote.places())}")
    spec = CohortSpec(
        seed=args.seed,
        patients=args.patients,
        as_of=args.as_of,
        history_years=args.years,
        chronic_share=args.chronic_share,
        practices=args.practices,
        child_share=args.child_share,
        identity_noise=args.identity_noise,
        remote=place,
        glomerular_disease=args.glomerular_disease,
    )
    records = draw_cohort(spec)
    if args.narrate:
        from dataclasses import replace

        from synthetichealthdata.cohort.narrate import local_rewriter, narrate

        rewrite = local_rewriter(args.narrate, args.narrate_url)
        records = [
            replace(
                r,
                documents=tuple(narrate(d, rewrite, r.person) for d in r.documents),
            )
            for r in records
        ]
    manifest = write_cohort(
        records, spec, args.out, letters_hl7=args.letters_hl7, hl7_profile=args.hl7_profile
    )
    print(
        f"{manifest['patients']} patients, {manifest['collections']} collections, "
        f"{manifest['reports']} reports, {sum(manifest['documents'].values())} documents "
        f"-> {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
