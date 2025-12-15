from src.aa import AuthorizationAuthority

aa = AuthorizationAuthority()
token = aa.issue_token("client123", "read", epoch=1, ttl=60)

assert aa.verify(token) == True
print("AA test passed")
