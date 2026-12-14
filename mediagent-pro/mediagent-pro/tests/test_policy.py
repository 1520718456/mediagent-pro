from app.policy_agent import official

def test_nhsa_allowed():
    assert official("https://www.nhsa.gov.cn/policy")

def test_non_official_rejected():
    assert not official("https://example.com/policy")
