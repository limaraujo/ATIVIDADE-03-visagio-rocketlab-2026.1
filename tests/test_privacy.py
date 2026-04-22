from app.privacy import anonymize_rows


def test_anonymize_rows_masks_sensitive_fields() -> None:
    rows = [{"id_consumidor": "abc", "estado": "SP"}]
    masked = anonymize_rows(rows, enabled=True)
    assert masked[0]["id_consumidor"].startswith("anon_")
    assert masked[0]["estado"] == "SP"
