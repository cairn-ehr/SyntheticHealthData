"""Nothing is downloaded until the user has accepted the licensor's current terms."""

from __future__ import annotations

from collections.abc import Callable

from synthetichealthdata.refdata.grants import Grant
from synthetichealthdata.refdata.ledger import Acceptance, Ledger
from synthetichealthdata.refdata.spec import (
    AuthKind,
    LicenceNotAccepted,
    LicenceText,
    Restrictions,
    Source,
)

Prompt = Callable[[str], str]
Say = Callable[[str], None]


def describe(source: Source, text: LicenceText, grant: Grant | None = None) -> str:
    """Everything a user should see before accepting: the licensor's words, then ours."""
    lic = source.licence
    lines = [
        f"{source.title} ({source.id})",
        f"Licensor: {lic.licensor}",
        f"Licence:  {lic.name}",
        f"          {lic.url}",
        "",
        f"The licensor's terms (from {text.origin}):",
        "-" * 72,
        text.text.strip(),
        "-" * 72,
        "",
        f"Our summary, which does not replace the terms above: {lic.summary}",
        "",
        "What this means for anything generated from it:",
        *(f"  {line}" for line in restriction_lines(source.restrictions)),
    ]
    if grant is not None:
        lines += [
            "",
            f"This project also holds a permission from {grant.grantor} ({grant.status.value}"
            + (f", {grant.reference}" if grant.reference else "")
            + f"): {grant.basis}",
            "With it, anything generated from this source:",
            *(f"  {line}" for line in restriction_lines(grant.apply(source.restrictions))),
        ]
    if source.auth is AuthKind.ENV_CREDENTIALS:
        lines += [
            "",
            "Accepting here does not grant the licence. Register with the licensor and accept "
            "their terms there; this tool then downloads with your own credentials from "
            + ", ".join(source.credential_env)
            + ".",
        ]
    elif source.auth is AuthKind.MANUAL_FILE:
        lines += ["", "Download the release from the licensor yourself, then import the file."]
    if source.notes:
        lines += ["", source.notes]
    return "\n".join(lines)


def restriction_lines(r: Restrictions) -> list[str]:
    def yn(flag: bool) -> str:
        return "yes" if flag else "NO"

    lines = [
        f"may be published to others:            {yn(r.redistributable)}",
        f"may be used commercially by others:    {yn(r.commercial_use)}",
        f"its wording may be reproduced in bulk: {yn(r.verbatim_text_allowed)}",
        f"may be sent to a cloud language model: {yn(r.cloud_llm_allowed)}",
    ]
    if r.share_alike:
        lines.append("share-alike: anything derived must carry the same licence")
    if r.attribution:
        lines.append(f"attribution: {r.attribution}")
    return lines


def ensure_accepted(
    source: Source,
    text: LicenceText,
    ledger: Ledger,
    *,
    accept_licence: str | None = None,
    interactive: bool = False,
    prompt: Prompt = input,
    say: Say = print,
    grant: Grant | None = None,
) -> Acceptance:
    """Return the user's acceptance of the current terms, asking for it if need be.

    A non-interactive acceptance must name the source exactly: there is no blanket "yes".
    """
    found = ledger.find(source.id)
    if ledger.is_current(source, text):
        assert found is not None
        return found
    changed = found is not None
    if accept_licence is not None:
        if accept_licence != source.id:
            raise LicenceNotAccepted(
                f"--accept-licence {accept_licence!r} does not name this source ({source.id!r})"
            )
        if changed:
            say(f"The terms of {source.id} have changed since they were last accepted.")
        return ledger.record(source, text, via="flag")
    if not interactive:
        reason = "have changed since you accepted them" if changed else "have not been accepted"
        raise LicenceNotAccepted(
            f"the terms of {source.id} {reason}. Read them with "
            f"`shd-refdata show {source.id}`, then run `shd-refdata accept {source.id}` "
            f"or pass --accept-licence {source.id}."
        )
    say(describe(source, text, grant))
    if changed:
        say("\nThese terms have changed since you last accepted them.")
    answer = prompt(f"\nType {source.id} to accept these terms, anything else to decline: ")
    if answer.strip() != source.id:
        raise LicenceNotAccepted(f"the terms of {source.id} were not accepted")
    return ledger.record(source, text, via="interactive")
