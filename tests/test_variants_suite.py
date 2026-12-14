from backend.app_services import get_variant_service
from backend.variants import (
    VariantConsequence,
    VariantMappingStatus,
    blosum62_score,
    grantham_distance,
)


def test_grantham_and_blosum62_properties():
    assert grantham_distance("R", "R") == 0
    assert grantham_distance("R", "H") == grantham_distance("H", "R")
    assert grantham_distance("R", "H") == 29
    assert grantham_distance("X", "A") is None

    assert blosum62_score("R", "H") == 0
    assert blosum62_score("W", "W") == 11
    assert blosum62_score("X", "A") is None


def test_variant_service_validation_and_3letter():
    svc = get_variant_service()
    res = svc.analyze_substitution("TP53", 175, "Arg", "His", reference_sequence="A" * 174 + "R" + "A" * 10)
    assert res.valid is True
    assert res.mutation_notation == "R175H"
    assert res.consequence == VariantConsequence.MISSENSE
    assert res.mapping_status == VariantMappingStatus.VERIFIED
    assert res.grantham_distance == 29
    assert res.blosum62_score == 0

    mismatch = svc.analyze_substitution("TP53", 1, "R", "H", reference_sequence="MAA")
    assert mismatch.valid is False
    assert mismatch.mapping_status == VariantMappingStatus.REFERENCE_MISMATCH

