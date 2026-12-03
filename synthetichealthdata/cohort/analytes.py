"""What the synthetic laboratory measures: each analyte, its reference intervals and
critical limits, and the panels a request names.

The synthetic laboratory reports as an Australian one does. Reference intervals are the
Australasian harmonised ones where there are any (AACB; Koerbin et al., Clin Chem Lab Med
2019), and elsewhere typical of Australian laboratories, which differ from each other.
Critical limits for sodium and potassium are the RCPA-AACB alert thresholds. ReportTriage
decides on a result's value with limits of its own, so the two need not agree, and a
laboratory whose critical flag differs from its limits is the case it has to handle.
"""

from __future__ import annotations

from dataclasses import dataclass

Interval = tuple[float | None, float | None]
"""A reference interval as (low, high); None where the laboratory prints no limit."""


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
    by_age: tuple[tuple[int, Interval, Interval], ...] = ()
    """Where the interval changes with age: (from this age, female, male), youngest first.
    `female` and `male` are then the interval below the first age given."""

    def interval(self, sex: str, age: int | None = None) -> Interval:
        """The reference interval for a patient; without an age, that of the youngest."""
        female, male = self.female, self.male
        for from_age, f, m in self.by_age:
            if age is not None and age >= from_age:
                female, male = f, m
        return female if sex == "female" else male

    def flag(self, value: float, sex: str, age: int | None = None) -> str:
        low, high = self.interval(sex, age)
        if self.critical_high is not None and value >= self.critical_high:
            return "HH"
        if self.critical_low is not None and value <= self.critical_low:
            return "LL"
        if high is not None and value > high:
            return "H"
        if low is not None and value < low:
            return "L"
        return "N"


ANALYTES: dict[str, Analyte] = {
    a.key: a
    for a in (
        # Critical below 120 and above 155 (sodium), below 2.8 and above 6.2 (potassium):
        # the alert thresholds of the RCPA-AACB High-Risk Results Working Party (draft
        # position statement, 28 August 2025), written here as the nearest reported value.
        Analyte("sodium", "Sodium", "mmol/L", (135, 145), (135, 145), 119, 156),
        Analyte("potassium", "Potassium", "mmol/L", (3.5, 5.2), (3.5, 5.2), 2.7, 6.3, 1),
        Analyte("creatinine", "Creatinine", "umol/L", (45, 90), (60, 110)),
        Analyte("egfr", "eGFR", "mL/min/{1.73_m2}", (60, None), (60, None)),
        Analyte("haemoglobin", "Haemoglobin", "g/L", (115, 165), (130, 180), critical_low=70),
        Analyte(
            "white_cell_count", "White cell count", "10*9/L", (4.0, 11.0), (4.0, 11.0), 1.0, 50, 1
        ),
        Analyte("neutrophils", "Neutrophils", "10*9/L", (2.0, 7.5), (2.0, 7.5), 0.5, None, 1),
        Analyte("lymphocytes", "Lymphocytes", "10*9/L", (1.0, 4.0), (1.0, 4.0), 0.5, 10, 1),
        Analyte("platelets", "Platelets", "10*9/L", (150, 400), (150, 400), 20),
        Analyte("inr", "INR", "{INR}", (0.9, 1.3), (0.9, 1.3), critical_high=8.0, decimals=1),
        # Added for chronic disease monitoring. ALP, ALT, AST and GGT follow the Australasian
        # harmonised reference intervals for adults (AACB; Koerbin et al., Clin Chem Lab Med
        # 2019), ALT and AST as measured without pyridoxal phosphate. Urea follows the AACB's
        # recommended intervals by age and sex (same paper), which NSW Health Pathology
        # among others has adopted. Bilirubin and albumin are typical Australian adult
        # values: the AACB has proposed no interval for albumin.
        Analyte(
            "urea",
            "Urea",
            "mmol/L",
            (3.0, 7.0),
            (3.5, 8.0),
            decimals=1,
            by_age=((50, (3.5, 8.0), (4.0, 9.0)), (70, (4.0, 9.0), (4.5, 10.0))),
        ),
        Analyte("bilirubin", "Bilirubin", "umol/L", (None, 20), (None, 20)),
        Analyte("alp", "Alkaline phosphatase", "U/L", (30, 110), (30, 110)),
        Analyte("ggt", "Gamma GT", "U/L", (5, 35), (5, 50)),
        Analyte("alt", "ALT", "U/L", (5, 35), (5, 40)),
        Analyte("ast", "AST", "U/L", (5, 30), (5, 35)),
        Analyte("albumin", "Albumin", "g/L", (35, 50), (35, 50)),
        # Lipids are flagged at the decision limits of the AACB guideline for harmonised
        # lipid reporting (2018), which are neither reference intervals nor treatment targets.
        Analyte("cholesterol", "Cholesterol", "mmol/L", (None, 5.5), (None, 5.5), decimals=1),
        Analyte("triglycerides", "Triglycerides", "mmol/L", (None, 2.0), (None, 2.0), decimals=1),
        Analyte("hdl", "HDL cholesterol", "mmol/L", (1.2, None), (1.0, None), decimals=1),
        Analyte("ldl", "LDL cholesterol (calc)", "mmol/L", (None, 3.0), (None, 3.0), decimals=1),
        Analyte("hba1c_ifcc", "HbA1c (IFCC)", "mmol/mol", (20, 41), (20, 41)),
        Analyte("hba1c_ngsp", "HbA1c (NGSP)", "%", (4.0, 5.9), (4.0, 5.9), decimals=1),
        # Kidney Health Australia: albuminuria from 2.5 mg/mmol in men, 3.5 in women.
        Analyte(
            "uacr",
            "Urine albumin/creatinine ratio",
            "mg/mmol",
            (None, 3.5),
            (None, 2.5),
            decimals=1,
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
        Analyte("tsh", "TSH", "m[IU]/L", (0.4, 4.0), (0.4, 4.0), decimals=2),
        Analyte("ft4", "Free T4", "pmol/L", (10, 20), (10, 20), decimals=1),
        Analyte("ferritin", "Ferritin", "ug/L", (30, 200), (30, 300)),
        Analyte("iron", "Iron", "umol/L", (10, 30), (10, 30)),
        Analyte("transferrin", "Transferrin", "g/L", (2.0, 3.6), (2.0, 3.6), decimals=1),
        Analyte("transferrin_saturation", "Transferrin saturation", "%", (15, 45), (15, 45)),
        Analyte("vitamin_d", "25-hydroxyvitamin D3", "nmol/L", (50, None), (50, None)),
        Analyte("b12", "Vitamin B12", "pmol/L", (150, 700), (150, 700)),
        Analyte("crp", "C-reactive protein", "mg/L", (None, 5), (None, 5), decimals=1),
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

PANELS = {
    "EUC": (
        "Electrolytes, urea and creatinine",
        "CH",
        ("sodium", "potassium", "urea", "creatinine", "egfr"),
    ),
    "LFT": (
        "Liver function tests",
        "CH",
        ("bilirubin", "alp", "ggt", "alt", "ast", "albumin"),
    ),
    "LIPIDS": ("Lipid studies", "CH", ("cholesterol", "triglycerides", "hdl", "ldl")),
    # Both units, % first: Australian reports still mostly lead with it.
    "HBA1C": ("Haemoglobin A1c", "CH", ("hba1c_ngsp", "hba1c_ifcc")),
    "ACR": ("Urine albumin/creatinine ratio", "CH", ("uacr",)),
    "FBC": (
        "Full blood count",
        "HM",
        ("haemoglobin", "white_cell_count", "neutrophils", "lymphocytes", "platelets"),
    ),
    "INR": ("INR", "HM", ("inr",)),
    # Added to a routine collection ([requests] in cohort.toml). Free T4 is reported with
    # known thyroid disease or a TSH outside its interval, as Medicare funds it.
    "TFT": ("Thyroid function tests", "CH", ("tsh", "ft4")),
    "IRON": (
        "Iron studies",
        "CH",
        ("ferritin", "iron", "transferrin", "transferrin_saturation"),
    ),
    "VITD": ("Vitamin D", "CH", ("vitamin_d",)),
    "B12": ("Vitamin B12", "CH", ("b12",)),
    "CRP": ("C-reactive protein", "CH", ("crp",)),
    "PSA": ("Prostate specific antigen", "CH", ("psa",)),
}
REQUESTED = ("TFT", "IRON", "VITD", "B12", "CRP", "PSA")
"""The panels a GP adds to a routine collection. Their results come from a patient's
`physiology.Extras` and a stream of their own (`extras.measure_extras`), so adding one to a
collection changes none of its other results."""
EGFR_REPORT_CAP = 90
"""Australian laboratories report an eGFR above 90 as ">90"."""
EGFR_FROM_AGE = 18
"""Australian laboratories report an eGFR for adults only: in children the creatinine is sent
alone (Australasian Creatinine Consensus Working Group, Johnson et al., Med J Aust
2012;197:224-5; issue 57, the age confirmed by the maintainer on 2026-12-03)."""
