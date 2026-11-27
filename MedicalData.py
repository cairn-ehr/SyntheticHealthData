"""Compatibility shim: the old SQLite-backed MedicalData now lives in synthetichealthdata.medical."""

from synthetichealthdata.medical import random_diagnosis, random_facility, random_speciality

__all__ = ["random_diagnosis", "random_facility", "random_speciality"]
