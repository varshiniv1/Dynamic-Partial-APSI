import hashlib


class Server:
    def __init__(self, verify_key, server_dataset):
        self.verify_key = verify_key
        self.B_plain = set(server_dataset)
        self.B_hashed = set()
        self.cached_hashed_A = set()
        self.cached_intersection = set()
        self.cached_version = 0
        self.epoch = None

    def _hash(self, salt, x):
        return hashlib.sha256(salt + str(x).encode()).hexdigest()

    def initial_intersection(self, aa, req):
        token = req["token"]
        if not aa.verify(token):
            raise PermissionError("Invalid token")

        if token["epoch"] != req["epoch"]:
            raise PermissionError("Epoch mismatch")

        salt = req["salt"]
        self.B_hashed = {self._hash(salt, x) for x in self.B_plain}
        self.cached_hashed_A = req["hashed_set"]

        commit = hashlib.sha256("".join(sorted(req["hashed_set"])).encode()).hexdigest()
        if commit != token["subset_commitment"]:
            raise PermissionError("Unauthorized subset")

        self.cached_intersection = self.cached_hashed_A & self.B_hashed
        self.cached_version = 1
        self.epoch = req["epoch"]
        return self.cached_intersection

    def delta_update(self, aa, req):
        token = req["token"]
        if not aa.verify(token):
            raise PermissionError("Invalid token")

        if req["epoch"] != self.epoch:
            raise ValueError("Epoch changed – re-init required")

        if req["version"] != self.cached_version + 1:
            raise ValueError("Version mismatch")

        self.cached_hashed_A |= req["Δ_add"]
        self.cached_hashed_A -= req["Δ_remove"]

        commit = hashlib.sha256("".join(sorted(self.cached_hashed_A)).encode()).hexdigest()
        if commit != token["subset_commitment"]:
            raise PermissionError("Unauthorized subset")

        self.cached_intersection |= req["Δ_add"] & self.B_hashed
        self.cached_intersection -= req["Δ_remove"]

        self.cached_version = req["version"]
        return self.cached_intersection
