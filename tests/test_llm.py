from backend.llm import UnifiedLLMClient


def test_llm_unavailable_and_deterministic_summary():
    client = UnifiedLLMClient(api_key="")
    res_unavail = client.generate_explanation_with_status("TP53", "")
    assert res_unavail["status"] == "UNAVAILABLE"
    assert res_unavail["is_llm"] is False

    res_det = client.generate_explanation_with_status("TP53", "Tumor suppressor p53.")
    assert res_det["status"] == "DETERMINISTIC_SUMMARY"
    assert res_det["is_llm"] is False
    assert "Tumor suppressor p53." in res_det["content"]

