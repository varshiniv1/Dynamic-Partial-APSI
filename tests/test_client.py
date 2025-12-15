from src.client import Client

c = Client([1,2,3,4])
Δa, Δr = c.update_dataset([2,3,4,5])

assert Δa == {5}
assert Δr == {1}

print("Client test passed")
