# src/server.py
class Server:
    def __init__(self, verify_key, server_dataset):
        self.verify_key = verify_key
        self.B = set(server_dataset)
        self.cached_hashed_A = set()
        self.cached_intersection = set()
        self.cached_version = 0
        self.salt = None

    def verify_token(self, aa, token):
        return aa.verify(token)

    def initial_intersection(self, hashed_A, salt):
        self.cached_hashed_A = hashed_A
        self.salt = salt
        self.cached_intersection = hashed_A.intersection(self.B)
        self.cached_version = 1
        return self.cached_intersection

    def delta_update(self, Δ_add, Δ_remove, version):
        if version != self.cached_version + 1:
            raise ValueError("Version mismatch")

        self.cached_hashed_A |= Δ_add
        self.cached_hashed_A -= Δ_remove

        self.cached_intersection |= (Δ_add & self.B)
        self.cached_intersection -= (Δ_remove & self.cached_intersection)

        self.cached_version = version
        return self.cached_intersection
