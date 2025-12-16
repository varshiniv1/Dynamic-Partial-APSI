import time
from src.aa import AuthorizationAuthority


def test_token_expiry():
    aa = AuthorizationAuthority()
    token = aa.issue_token("c1", "read", 1, "abc", ttl=1)

    assert aa.verify(token) is True
    time.sleep(2)
    assert aa.verify(token) is False
