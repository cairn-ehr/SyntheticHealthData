"""What the synthetic laboratory measures: each analyte, its reference intervals and
critical limits. The panels a request names are in panels.py.

The synthetic laboratory reports as an Australian one does. Reference intervals are the
Australasian harmonised ones where there are any (AACB; Koerbin et al., Clin Chem Lab Med
2019), and elsewhere typical of Australian laboratories, which differ from each other.
Critical limits for sodium and potassium are the RCPA-AACB alert thresholds. ReportTriage
decides on a result's value with limits of its own, so the two need not agree, and a
laboratory whose critical flag differs from its limits is the case it has to handle.

Under 18 the intervals and alert limits are those of the child's age (the maintainer's choice
of 2026-12-06; "research_notes/Children, November 2026/paediatric_reports.md", sections 1
and 2, each value read again from its document on 2026-12-06):

- Sodium, potassium and creatinine: the Australasian Harmonised Reference Intervals for
  Paediatrics (Tate et al., Clin Biochem Rev 2014;35:213-35, Table 2). Potassium is the serum
  set, which the paper recommends where the tube is serum, as a GP's is. Creatinine's bands
  run to under 19 years, as the paper and the laboratories print them.
- The full blood count and urea: SA Pathology, "Reference Intervals, Core Labs", PUB-0816 v5,
  30 July 2026. There is no harmonised haematology interval, and none for a child's urea.
- Alert limits: for the full blood count SA Pathology's, from the same document (no national
  list has haematology); for potassium under 6 months the RCPA-AACB draft's "below 3.0, or
  above the upper reference limit", 6 months taken as the 26 weeks at which the interval
  changes; sodium's are the same at every age.
- From 18 years (19 for creatinine) the interval and limits are the adult's, as before.
"""

from __future__ import annotations

from dataclasses import dataclass

Interval = tuple[float | None, float | None]
"""A reference interval as (low, high); None where the laboratory prints no limit."""
DAY = 1 / 365.25
WEEK = 7 * DAY
MONTH = 1 / 12
"""A day, a week and a month in years: an age band may begin at 5 days or at 8 months."""
ADULT = 19.0
"""The age taken where none is given: old enough for every adult interval."""


@dataclass(frozen=True)
class Analyte:
    key: str
    """ReportTriage's concept key, or ours where it has none (egfr)."""
    display: str
    unit: str
    female: Interval
    male: Interval
    critical_low: float | None = None
    """At or below this the laboratory flags the result LL."""
    critical_high: float | None = None
    """At or above this the laboratory flags the result HH."""
    decimals: int = 0
    by_age: tuple[tuple[float, Interval, Interval], ...] = ()
    """Where the interval changes with age: (from this age in years, female, male), youngest
    first. `female` and `male` are then the interval below the first age given."""
    critical_by_age: tuple[tuple[float, float | None, float | None], ...] = ()
    """Where the alert limits change with age: (from this age in years, critical low, critical
    high), youngest first. `critical_low` and `critical_high` are then those below the first
    age given."""

    def interval(self, sex: str, age: float | None = None) -> Interval:
        """The reference interval for a patient of `age` years (a fraction for an infant);
        without an age, an adult's."""
        age = ADULT if age is None else age
        female, male = self.female, self.male
        for from_age, f, m in self.by_age:
            if age >= from_age:
                female, male = f, m
        return female if sex == "female" else male

    def critical(self, age: float | None = None) -> tuple[float | None, float | None]:
        """The alert limits (low, high) at `age` years; without an age, an adult's."""
        age = ADULT if age is None else age
        limits = (self.critical_low, self.critical_high)
        for from_age, low, high in self.critical_by_age:
            if age >= from_age:
                limits = (low, high)
        return limits

    def flag(self, value: float, sex: str, age: float | None = None) -> str:
        low, high = self.interval(sex, age)
        critical_low, critical_high = self.critical(age)
        if critical_high is not None and value >= critical_high:
            return "HH"
        if critical_low is not None and value <= critical_low:
            return "LL"
        if high is not None and value > high:
            return "H"
        if low is not None and value < low:
            return "L"
        return "N"


def _bands(
    *bands: tuple[float, float | None, float | None],
) -> tuple[tuple[float, Interval, Interval], ...]:
    """`by_age` for bands that are the same for both sexes: (from this age, low, high) each."""
    return tuple((age, (low, high), (low, high)) for age, low, high in bands)


ANALYTES: dict[str, Analyte] = {
    a.key: a
    for a in (
        # Each analyte with bands for children is written youngest first: the interval and
        # alert limits given outright are the newborn's, and the last band is the adult's.
        #
        # Critical below 120 and above 155 (sodium, at every age), below 2.8 and above 6.2
        # (potassium, from 6 months): the alert thresholds of the RCPA-AACB High-Risk Results
        # Working Party (draft position statement, 28 August 2025), written here as the
        # nearest reported value. Potassium under 6 months: below 3.0, or above the upper
        # reference limit of the age.
        Analyte(
            "sodium",
            "Sodium",
            "mmol/L",
            (132, 147),
            (132, 147),
            119,
            156,
            by_age=_bands((WEEK, 133, 144), (18, 135, 145)),
        ),
        Analyte(
            "potassium",
            "Potassium",
            "mmol/L",
            (3.8, 6.5),
            (3.8, 6.5),
            2.9,
            6.6,
            1,
            by_age=_bands((WEEK, 4.2, 6.7), (26 * WEEK, 3.9, 5.6), (2, 3.6, 5.3), (18, 3.5, 5.2)),
            critical_by_age=((WEEK, 2.9, 6.8), (26 * WEEK, 2.7, 6.3)),
        ),
        Analyte(
            "creatinine",
            "Creatinine",
            "umol/L",
            (22, 93),
            (22, 93),
            by_age=(
                *_bands((WEEK, 17, 50), (4 * WEEK, 11, 36), (2, 20, 44), (6, 27, 58)),
                (12, (35, 74), (35, 83)),
                (15, (38, 82), (50, 100)),
                (19, (45, 90), (60, 110)),
            ),
        ),
        Analyte("egfr", "eGFR", "mL/min/{1.73_m2}", (60, None), (60, None)),
        # The full blood count under 18 is SA Pathology's, with its alert limits: haemoglobin
        # at or below 140 (under 9 days), 120 (to 16 days), 90 (to 8 months) and 80, and at or
        # above 190 (from 9 weeks) and 200 (from 8 months); white cells at or above 25 (under
        # 13 months) and 50; neutrophils at or below 1.0 (under 8 months) and 0.5; platelets
        # at or below 50, and at or above 800 (under 4 years) and 1000. It gives none for a
        # low white cell count nor for lymphocytes, so a child has none.
        Analyte(
            "haemoglobin",
            "Haemoglobin",
            "g/L",
            (145, 225),
            (145, 225),
            critical_low=140,
            by_age=(
                *_bands(
                    (5 * DAY, 135, 215),
                    (9 * DAY, 125, 205),
                    (16 * DAY, 100, 180),
                    (9 * WEEK, 90, 140),
                    (15 * WEEK, 95, 135),
                    (8 * MONTH, 105, 135),
                    (4, 115, 135),
                    (8, 115, 155),
                ),
                (15, (115, 155), (135, 175)),
                (18, (115, 165), (130, 180)),
            ),
            critical_by_age=(
                (9 * DAY, 120, None),
                (16 * DAY, 90, None),
                (9 * WEEK, 90, 190),
                (8 * MONTH, 80, 200),
                (18, 70, None),
            ),
        ),
        Analyte(
            "white_cell_count",
            "White cell count",
            "10*9/L",
            (9.0, 34.0),
            (9.0, 34.0),
            None,
            25,
            1,
            by_age=_bands(
                (3 * DAY, 5.0, 21.0),
                (9 * DAY, 5.0, 20.0),
                (16 * DAY, 5.0, 19.5),
                (28 * DAY, 6.0, 17.5),
                (13 * MONTH, 6.0, 17.0),
                (4, 5.5, 15.5),
                (6, 4.5, 13.0),
                (13, 4.0, 11.0),
            ),
            critical_by_age=((13 * MONTH, None, 50), (18, 1.0, 50)),
        ),
        Analyte(
            "neutrophils",
            "Neutrophils",
            "10*9/L",
            (5.0, 21.0),
            (5.0, 21.0),
            1.0,
            None,
            1,
            by_age=_bands(
                (3 * DAY, 1.5, 10.0),
                (9 * DAY, 1.0, 9.5),
                (16 * DAY, 1.0, 9.0),
                (28 * DAY, 1.8, 8.5),
                (8 * MONTH, 1.5, 8.5),
                (6, 2.0, 8.0),
                (13, 1.8, 7.5),
                (18, 2.0, 7.5),
            ),
            critical_by_age=((8 * MONTH, 0.5, None),),
        ),
        Analyte(
            "lymphocytes",
            "Lymphocytes",
            "10*9/L",
            (2.0, 11.0),
            (2.0, 11.0),
            decimals=1,
            by_age=_bands(
                (3 * DAY, 2.0, 17.0),
                (16 * DAY, 2.5, 16.5),
                (28 * DAY, 4.0, 13.5),
                (8 * MONTH, 4.0, 10.5),
                (13 * MONTH, 3.0, 9.5),
                (4, 2.0, 8.0),
                (6, 1.5, 5.0),
                (13, 1.1, 3.5),
                (18, 1.0, 4.0),
            ),
            critical_by_age=((18, 0.5, 10),),
        ),
        Analyte(
            "platelets",
            "Platelets",
            "10*9/L",
            (150, 550),
            (150, 550),
            50,
            800,
            by_age=_bands((4, 150, 500), (15, 150, 450), (18, 150, 400)),
            critical_by_age=((4, 50, 1000), (18, 20, None)),
        ),
        Analyte("inr", "INR", "{INR}", (0.9, 1.3), (0.9, 1.3), critical_high=8.0, decimals=1),
        # The rest of a coagulation profile, adult intervals of Queensland Clinical Guidelines:
        # PT and APTT are Pathology Queensland's ("Primary postpartum haemorrhage",
        # MN24.1-V13-R29, Table 31), fibrinogen "Hypertension and pregnancy" (MN26.13-V10-R31).
        Analyte("pt", "Prothrombin time", "s", (9, 13), (9, 13)),
        Analyte("aptt", "APTT", "s", (25, 38), (25, 38)),
        Analyte("fibrinogen", "Fibrinogen", "g/L", (1.7, 4.5), (1.7, 4.5), decimals=1),
        # Added for chronic disease monitoring. ALP, ALT, AST and GGT follow the Australasian
        # harmonised reference intervals for adults (AACB; Koerbin et al., Clin Chem Lab Med
        # 2019), ALT and AST as measured without pyridoxal phosphate. Urea follows the AACB's
        # recommended intervals by age and sex (same paper), which NSW Health Pathology
        # among others has adopted; under 18, SA Pathology's bands (its "1 month" taken as 30
        # days, where its first band ends). Bilirubin and albumin are typical Australian
        # adult values: the AACB has proposed no interval for albumin.
        Analyte(
            "urea",
            "Urea",
            "mmol/L",
            (1.0, 6.0),
            (1.0, 6.0),
            decimals=1,
            by_age=(
                *_bands((30 * DAY, 0.7, 5.0), (1, 1.1, 5.7), (10, 1.8, 7.1)),
                (18, (3.0, 7.0), (3.5, 8.0)),
                (50, (3.5, 8.0), (4.0, 9.0)),
                (70, (4.0, 9.0), (4.5, 10.0)),
            ),
        ),
        Analyte("bilirubin", "Bilirubin", "umol/L", (None, 20), (None, 20)),
        Analyte("alp", "Alkaline phosphatase", "U/L", (30, 110), (30, 110)),
        Analyte("ggt", "Gamma GT", "U/L", (5, 35), (5, 50)),
        Analyte("alt", "ALT", "U/L", (5, 35), (5, 40)),
        Analyte("ast", "AST", "U/L", (5, 30), (5, 35)),
        Analyte("albumin", "Albumin", "g/L", (35, 50), (35, 50)),
        # Lipids are flagged at the decision limits of the AACB guideline for harmonised
        # lipid reporting (2018), which are neither reference intervals nor treatment targets.
        # Under 18, the intervals printed by SA Pathology (PUB-0816 v5, approved 30 July 2026;
        # "research_notes/Children, November 2026/diabetes_screening.md", 4.1), whose printed
        # lower limit of 0 is None here.
        Analyte(
            "cholesterol",
            "Cholesterol",
            "mmol/L",
            (None, 4.5),
            (None, 4.5),
            decimals=1,
            by_age=_bands((18, None, 5.5)),
        ),
        Analyte(
            "triglycerides",
            "Triglycerides",
            "mmol/L",
            (None, 1.7),
            (None, 1.7),
            decimals=1,
            by_age=_bands((18, None, 2.0)),
        ),
        Analyte(
            "hdl",
            "HDL cholesterol",
            "mmol/L",
            (0.1, 1.3),
            (0.1, 1.3),
            decimals=1,
            by_age=(
                *_bands((1, 0.5, 2.0), (2, 1.0, 1.9)),
                (18, (1.2, None), (1.0, None)),
            ),
        ),
        Analyte(
            "ldl",
            "LDL cholesterol (calc)",
            "mmol/L",
            (0.3, 0.9),
            (0.3, 0.9),
            decimals=1,
            by_age=_bands((1, 0.7, 3.7), (2, None, 2.9), (18, None, 3.0)),
        ),
        # No interval under 18: SA Pathology prints "no result limits" for a child's HbA1c.
        Analyte(
            "hba1c_ifcc",
            "HbA1c (IFCC)",
            "mmol/mol",
            (None, None),
            (None, None),
            by_age=_bands((18, 20, 41)),
        ),
        Analyte(
            "hba1c_ngsp",
            "HbA1c (NGSP)",
            "%",
            (None, None),
            (None, None),
            decimals=1,
            by_age=_bands((18, 4.0, 5.9)),
        ),
        # The laboratory's interval: albuminuria from 2.5 mg/mmol in men, 3.5 in women, the
        # ranges by sex that laboratories were asked to report (Johnson et al., Med J Aust
        # 2012;197:224, Box 3). The GP stages by the handbook's 3.0 for both ([monitoring]
        # albuminuria_a2). Under 18, SA Pathology's (as the lipids): under 12 boys 2.9 and
        # girls 3.3, then 2.4 and 3.4.
        Analyte(
            "uacr",
            "Urine albumin/creatinine ratio",
            "mg/mmol",
            (None, 3.3),
            (None, 2.9),
            decimals=1,
            by_age=(
                (12, (None, 3.4), (None, 2.4)),
                (18, (None, 3.5), (None, 2.5)),
            ),
        ),
        # The tests a GP adds to a routine collection (issue 27). None of these has a
        # harmonised Australasian interval: the ones here are common among Australian
        # laboratories, which differ from each other. TSH 0.40-4.00 and free T4 10-20 are
        # typical of the immunoassays in use. Ferritin below 30 ug/L is the threshold for
        # iron deficiency in an adult (Garcia-Casal et al., Cochrane Database Syst Rev 2021,
        # doi:10.1002/14651858.CD011817.pub2); the upper limits are one laboratory's.
        # Vitamin D of 50 nmol/L or more is adequate (Nowson et al., Med J Aust
        # 2012;196:686-7, doi:10.5694/mja11.10301). PSA limits are the age-related 95th
        # percentiles laboratories print beside a result: 2.5, 3.5, 4.5 and 6.5 ug/L from
        # 40, 50, 60 and 70 (Oesterling et al., JAMA 1993;270:860-4, a United States
        # community). For clinical review.
        # Under 18, TSH and free T4 are SA Pathology's by age (as the lipids): TSH under 2
        # months, then to 1, 5, 10, 14 and 18 years; free T4 under 2 months, to 1 and 18 years.
        Analyte(
            "tsh",
            "TSH",
            "m[IU]/L",
            (1.0, 12.5),
            (1.0, 12.5),
            decimals=2,
            by_age=_bands(
                (2 * MONTH, 0.8, 7.3),
                (1, 0.8, 6.6),
                (5, 0.8, 6.0),
                (10, 0.7, 5.8),
                (14, 0.6, 5.4),
                (18, 0.4, 4.0),
            ),
        ),
        Analyte(
            "ft4",
            "Free T4",
            "pmol/L",
            (12, 27),
            (12, 27),
            decimals=1,
            by_age=_bands((2 * MONTH, 12, 22), (1, 11, 20), (18, 10, 20)),
        ),
        Analyte("ferritin", "Ferritin", "ug/L", (30, 200), (30, 300)),
        Analyte("iron", "Iron", "umol/L", (10, 30), (10, 30)),
        Analyte("transferrin", "Transferrin", "g/L", (2.0, 3.6), (2.0, 3.6), decimals=1),
        Analyte("transferrin_saturation", "Transferrin saturation", "%", (15, 45), (15, 45)),
        Analyte("vitamin_d", "25-hydroxyvitamin D3", "nmol/L", (50, None), (50, None)),
        Analyte("b12", "Vitamin B12", "pmol/L", (150, 700), (150, 700)),
        Analyte("crp", "C-reactive protein", "mg/L", (None, 5), (None, 5), decimals=1),
        # The coeliac screen of a child with type 1 diabetes. No children's interval was found,
        # so both have the adult's, at every age (the maintainer, 2026-12-09; diabetes_screening.md,
        # 4.2). No Australian laboratory printed a tTG-IgA cut-off: 4 U/mL, "under 4: negative",
        # is a judgement. Total IgA 0.8-4.0 g/L is the adult range of the Auckland (LabPLUS)
        # guide, read in a search summary only.
        Analyte("ttg_iga", "Tissue transglutaminase IgA", "U/mL", (None, 4), (None, 4), decimals=1),
        Analyte("iga", "Total IgA", "g/L", (0.8, 4.0), (0.8, 4.0), decimals=2),
        # Complement: Monash Pathology WIN-QS-19 v13 (2024). Streptococcal antibodies: the upper
        # limits by age of RHDAustralia's guideline, ed. 3.3 (2025), Table 6.4, under 1 as at 1.
        Analyte(
            "c3",
            "Complement C3",
            "g/L",
            (0.82, 1.73),
            (0.80, 1.70),
            decimals=2,
            by_age=((14, (0.82, 1.73), (0.82, 1.85)), (19, (0.83, 1.93), (0.82, 1.85))),
        ),
        Analyte(
            "c4",
            "Complement C4",
            "g/L",
            (0.07, 0.30),
            (0.07, 0.30),
            decimals=2,
            by_age=_bands((1, 0.13, 0.46), (14, 0.15, 0.57)),
        ),
        Analyte(
            "asot",
            "Antistreptolysin O titre",
            "U/mL",
            (None, 170),
            (None, 170),
            by_age=_bands((5, None, 276), (15, None, 238), (25, None, 177), (35, None, 127)),
        ),
        Analyte(
            "anti_dnase_b",
            "Anti-DNase B",
            "U/mL",
            (None, 366),
            (None, 366),
            by_age=_bands((5, None, 499), (15, None, 473), (25, None, 390), (35, None, 265)),
        ),
        # The antibodies of vasculitis (ANCA) and of anti-GBM disease, "under" each limit: Monash
        # Pathology WIN-QS-19 v13 (2024), the same for both sexes; no child's interval in it.
        Analyte("anti_mpo", "Anti-MPO", "[IU]/mL", (None, 3.5), (None, 3.5), decimals=1),
        Analyte("anti_pr3", "Anti-PR3", "[IU]/mL", (None, 2.0), (None, 2.0), decimals=1),
        Analyte("anti_gbm", "Anti-GBM", "U/mL", (None, 7), (None, 7), decimals=1),
        Analyte(
            "psa",
            "PSA",
            "ug/L",
            (None, None),
            (None, 2.5),
            decimals=2,
            by_age=(
                (50, (None, None), (None, 3.5)),
                (60, (None, None), (None, 4.5)),
                (70, (None, None), (None, 6.5)),
            ),
        ),
    )
}

EGFR_REPORT_CAP = 90
"""Australian laboratories report an eGFR above 90 as ">90"."""
EGFR_FROM_AGE = 18
"""Australian laboratories report an eGFR for adults only: in children the creatinine is sent
alone (Australasian Creatinine Consensus Working Group, Johnson et al., Med J Aust
2012;197:224-5; issue 57, the age confirmed by the maintainer on 2026-12-03)."""
