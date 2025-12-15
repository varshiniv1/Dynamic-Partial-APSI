from src.aa import AuthorizationAuthority
from src.client import Client
from src.server import Server

aa = AuthorizationAuthority()
token = aa.issue_token("client", "read", epoch=1, ttl=300)

client = Client([1,2,3,4])

# Hash server dataset using same salt
server_dataset = client.hash_set({3,4,5,6})
server = Server(aa.verify_key, server_dataset)

# Initial intersection
init = client.prepare_initial_request(token)
res1 = server.initial_intersection(init["hashed_set"], init["salt"])
print("Initial:", len(res1))

# Delta update
Δa, Δr = client.update_dataset([3,4,6])
delta = client.prepare_delta_request(token, Δa, Δr)
res2 = server.delta_update(delta["Δ_add"], delta["Δ_remove"], delta["version"])
print("After Δ:", len(res2))
