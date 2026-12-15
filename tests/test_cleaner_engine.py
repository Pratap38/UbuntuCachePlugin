import cleaner.CleanerEngine as CleanerEngine

from cleaner.TempCleaner import cleanTempFiles
from core.CleaningResult import CleaningResult, CleaningStatus


def test_temp_files_is_wired_into_cleaners_dict():
    assert "Temp Files" in CleanerEngine.cleaners
    assert CleanerEngine.cleaners["Temp Files"] is cleanTempFiles


def test_legacy_true_result_becomes_success(monkeypatch):
    monkeypatch.setitem(
        CleanerEngine.cleaners, "Temp Files", lambda: True
    )

    results = CleanerEngine.cleanSelectedCache(["Temp Files"])

    assert results["Temp Files"].status == CleaningStatus.SUCCESS


def test_legacy_false_result_becomes_failed(monkeypatch):
    monkeypatch.setitem(
        CleanerEngine.cleaners, "Temp Files", lambda: False
    )

    results = CleanerEngine.cleanSelectedCache(["Temp Files"])

    assert results["Temp Files"].status == CleaningStatus.FAILED


def test_none_result_becomes_failed(monkeypatch):
    monkeypatch.setitem(
        CleanerEngine.cleaners, "Temp Files", lambda: None
    )

    results = CleanerEngine.cleanSelectedCache(["Temp Files"])

    assert results["Temp Files"].status == CleaningStatus.FAILED


def test_structured_result_is_preserved(monkeypatch):
    expected = CleaningResult(
        status=CleaningStatus.PARTIAL,
        deleted=7,
        failed=2,
        skipped=1,
        message="Some files could not be deleted."
    )

    monkeypatch.setitem(
        CleanerEngine.cleaners, "Temp Files", lambda: expected
    )

    results = CleanerEngine.cleanSelectedCache(["Temp Files"])

    assert results["Temp Files"] is expected
    assert results["Temp Files"].status == CleaningStatus.PARTIAL
    assert results["Temp Files"].deleted == 7


def test_unknown_cleaner_becomes_unsupported():
    results = CleanerEngine.cleanSelectedCache(["Not A Real Cache"])

    assert results["Not A Real Cache"].status == CleaningStatus.UNSUPPORTED


def test_cleaner_exception_becomes_failed(monkeypatch):
    def exploding_cleaner():
        raise RuntimeError("boom")

    monkeypatch.setitem(
        CleanerEngine.cleaners, "Temp Files", exploding_cleaner
    )

    results = CleanerEngine.cleanSelectedCache(["Temp Files"])

    assert results["Temp Files"].status == CleaningStatus.FAILED
    assert results["Temp Files"].message == "boom"


def test_multiple_cleaners_return_independent_results(monkeypatch):
    monkeypatch.setitem(
        CleanerEngine.cleaners, "Temp Files", lambda: True
    )
    monkeypatch.setitem(
        CleanerEngine.cleaners, "Trash", lambda: False
    )

    results = CleanerEngine.cleanSelectedCache(
        ["Temp Files", "Trash"]
    )

    assert results["Temp Files"].status == CleaningStatus.SUCCESS
    assert results["Trash"].status == CleaningStatus.FAILED