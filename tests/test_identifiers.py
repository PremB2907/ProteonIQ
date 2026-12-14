from backend.identifiers import (
    normalize_uniprot_accession,
    normalize_pdb_id,
    normalize_pmid,
    normalize_doi,
    normalize_gene_symbol,
)


def test_identifier_normalization():
    assert normalize_uniprot_accession(" p04637 ") == "P04637"
    assert normalize_uniprot_accession("P04637-2") == "P04637-2"
    assert normalize_uniprot_accession("INVALID!") is None

    assert normalize_pdb_id(" 1tup ") == "1TUP"
    assert normalize_pdb_id("XYZ") is None

    assert normalize_pmid("PMID: 34433607 ") == "34433607"
    assert normalize_pmid("abc") is None

    assert normalize_doi("https://doi.org/10.1038/s41586-021-03819-2") == "10.1038/s41586-021-03819-2"
    assert normalize_gene_symbol(" tp53 ") == "TP53"

