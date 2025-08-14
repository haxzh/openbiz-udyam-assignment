import pytest
from app.main import validate_step

def test_pan_regex_valid():
    ok = validate_step(2, {"pan": "ABCDE1234F"})
    assert "pan" not in ok

@pytest.mark.parametrize("pan", ["ABCDE123", "AAAAA0000", "12345AAAAA", "abcde12345"])
def test_pan_regex_invalid(pan):
    errs = validate_step(2, {"pan": pan})
    assert "pan" in errs

def test_aadhaar_valid():
    errs = validate_step(1, {"aadhaar": "123456789012", "name": "Test User", "otp": "123456", "consent": True})
    assert errs == {}

@pytest.mark.parametrize("aadhaar", ["123", "0000000000000", "abcdefabcdef"])
def test_aadhaar_invalid(aadhaar):
    errs = validate_step(1, {"aadhaar": aadhaar, "name": "Test User", "otp": "123456", "consent": True})
    assert "aadhaar" in errs

def test_mobile_valid():
    errs = validate_step(2, {"mobile": "9876543210"})
    assert "mobile" not in errs

@pytest.mark.parametrize("mobile", ["0123456789", "12345", "99999999999"])
def test_mobile_invalid(mobile):
    errs = validate_step(2, {"mobile": mobile})
    assert "mobile" in errs
