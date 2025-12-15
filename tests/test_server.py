from src.aa import AuthorizationAuthority
from src.client import Client
from src.server import Server

aa = AuthorizationAuthority()
token = aa.issue_token("c1", "read", epoch=1, ttl=60)

client = Client([1,2,3,4])
#hash server-side dataset using same salt
server_dataset = client.hash_set({2,3,4,5})
server = Server(aa.verify_key, server_dataset)

req = client.prepare_initial_request(token)
initial_intersection = server.initial_intersection(req["hashed_set"], req["salt"])

assert len(initial_intersection) == 3   # 2,3,4

Δ_add, Δ_remove = client.update_dataset([2,3,4,5])
delta_req = client.prepare_delta_request(token, Δ_add, Δ_remove)
intersection = server.delta_update(delta_req["Δ_add"], delta_req["Δ_remove"], delta_req["version"])

assert len(intersection) == 4
print("Server test passed")
