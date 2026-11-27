"""shd-refdata: licence-gated downloads of reference data, cached outside the repository."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from synthetichealthdata.refdata.gate import describe, restriction_lines
from synthetichealthdata.refdata.profiles import Profile, violations
from synthetichealthdata.refdata.service import Refdata
from synthetichealthdata.refdata.sources import known_restrictions
from synthetichealthdata.refdata.spec import RefdataError


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="shd-refdata",
        description=(
            "Download licensed reference data for synthetic health record generation. Nothing "
            "is fetched until you have read and accepted the licensor's terms, and everything "
            "is kept in a per-user directory outside the repository."
        ),
    )
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="the sources this tool knows")
    sub.add_parser("where", help="the reference-data directory")
    sub.add_parser("status", help="accepted licences and cached releases")

    show = sub.add_parser("show", help="show a source's licence terms and restrictions")
    show.add_argument("source")

    accept = sub.add_parser("accept", help="read and accept a source's licence terms")
    accept.add_argument("source")
    accept.add_argument("--accept-licence", metavar="SOURCE", help="accept without a prompt")

    withdraw = sub.add_parser("withdraw", help="withdraw an acceptance (cached files stay)")
    withdraw.add_argument("source")

    fetch = sub.add_parser("fetch", help="download the newest release of a source")
    fetch.add_argument("source")
    fetch.add_argument(
        "--accept-licence",
        metavar="SOURCE",
        help="accept the current terms without a prompt; must name the source being fetched",
    )
    fetch.add_argument("--force", action="store_true", help="download again even if cached")

    imp = sub.add_parser("import", help="import a release you downloaded from the licensor")
    imp.add_argument("source")
    imp.add_argument("file", type=Path)
    imp.add_argument("--version", help="the release version, if the file name does not say")
    imp.add_argument("--accept-licence", metavar="SOURCE")
    return p


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run(args)
    except RefdataError as exc:
        print(f"shd-refdata: {exc}", file=sys.stderr)
        return exc.exit_code
    except KeyboardInterrupt:
        print("shd-refdata: interrupted", file=sys.stderr)
        return 130


def run(args: argparse.Namespace) -> int:
    rd = Refdata()
    interactive = sys.stdin.isatty()
    if args.command == "list":
        for s in rd.sources.values():
            print(f"{s.id:28} {s.auth.value:16} {s.title}")
    elif args.command == "where":
        print(rd.store.home)
    elif args.command == "show":
        source, text = rd.licence_text(args.source)
        print(describe(source, text, rd.grants.get(source.id)))
        current = rd.ledger.is_current(source, text)
        print(f"\nAccepted: {'yes, these exact terms' if current else 'no'}")
    elif args.command == "accept":
        acc = rd.accept(args.source, accept_licence=args.accept_licence, interactive=interactive)
        print(f"accepted {acc.licence_id} for {acc.source_id} ({acc.accepted_at}, {acc.via})")
    elif args.command == "withdraw":
        print("withdrawn" if rd.withdraw(args.source) else "there was no acceptance to withdraw")
    elif args.command == "fetch":
        out = rd.fetch(
            args.source,
            accept_licence=args.accept_licence,
            interactive=interactive,
            force=args.force,
        )
        verb = "downloaded" if out.downloaded else "already cached:"
        print(f"{verb} {out.release.source_id} {out.release.version} -> {out.release.path}")
    elif args.command == "import":
        out = rd.import_file(
            args.source,
            args.file,
            version=args.version,
            accept_licence=args.accept_licence,
            interactive=interactive,
        )
        print(f"imported {out.release.source_id} {out.release.version} -> {out.release.path}")
    elif args.command == "status":
        status(rd)
    return 0


def status(rd: Refdata) -> None:
    accepted = {a.source_id: a for a in rd.ledger.all()}
    known = known_restrictions()
    print(f"reference data: {rd.store.home}\n")
    for s in rd.sources.values():
        acc = accepted.get(s.id)
        latest = rd.store.latest(s.id)
        print(s.id)
        print(f"  accepted: {acc.accepted_at + ' (' + acc.via + ')' if acc else 'no'}")
        print(f"  cached:   {latest.version + ' at ' + str(latest.path) if latest else 'nothing'}")
        public = "yes" if not violations([s.id], Profile.PUBLIC, known) else "no"
        print(f"  usable in a public corpus: {public}")
        if grant := rd.grants.get(s.id):
            print(f"  project permission: {grant.status.value}, from {grant.grantor}")
        for line in restriction_lines(known[s.id]):
            print(f"    {line}")


if __name__ == "__main__":
    raise SystemExit(main())
