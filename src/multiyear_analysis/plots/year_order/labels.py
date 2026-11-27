"""Axis text for a shedding column of validation_results."""

KIND_TEXT = {"shed_twh_electricity": "electricity ", "shed_twh_heat": "heat ", "shed_twh_total": ""}


def kind_text(column):
    return KIND_TEXT.get(column, "")
