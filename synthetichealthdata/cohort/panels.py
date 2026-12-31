"""The panels a request names: the title, the section of the laboratory and the analytes
(analytes.py) of each."""

from __future__ import annotations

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
    "COAG": ("Coagulation profile", "HM", ("pt", "inr", "aptt", "fibrinogen")),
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
    "COELIAC": ("Coeliac serology", "CH", ("ttg_iga", "iga")),
    "COMPLEMENT": ("Complement C3 and C4", "CH", ("c3", "c4")),
    "STREP": ("Streptococcal serology", "CH", ("asot", "anti_dnase_b")),
    # What a GP asks for, with the complement, when an adult's urine shows glomerular bleeding.
    "ANCA": ("ANCA: antibodies to MPO and PR3", "CH", ("anti_mpo", "anti_pr3")),
    "GBM": ("Glomerular basement membrane antibody", "CH", ("anti_gbm",)),
}
REQUESTED = ("TFT", "IRON", "VITD", "B12", "CRP", "PSA")
"""The panels a GP adds to a routine collection. Their results come from a patient's
`physiology.Extras` and a stream of their own (`extras.measure_extras`), so adding one to a
collection changes none of its other results."""
