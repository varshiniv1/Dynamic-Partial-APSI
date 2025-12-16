import hashlib
import os
import base64


class Client:
    def __init__(self, dataset, client_id="client"):
        self.client_id = client_id
        self.dataset = set(dataset)
        self.version = 1
        self.epoch = 1
        self.master_salt = os.urandom(32)

    def _salt(self):
        return hashlib.sha256(self.master_salt + self.epoch.to_bytes(8, "big")).digest()[:16]

    def rotate_epoch(self):
        self.epoch += 1
        self.version = 1

    def hash_item(self, x):
        return hashlib.sha256(self._salt() + str(x).encode()).hexdigest()

    def hash_set(self, s):
        return {self.hash_item(x) for x in s}

    def subset_commitment(self, subset):
        joined = "".join(sorted(self.hash_set(subset))).encode()
        return hashlib.sha256(joined).hexdigest()

    def choose_subset(self, subset=None):
        return self.dataset if subset is None else subset

    def update_dataset(self, new_dataset):
        new = set(new_dataset)
        Δ_add = new - self.dataset
        Δ_remove = self.dataset - new
        self.dataset = new
        self.version += 1
        return Δ_add, Δ_remove

    def prepare_initial_request(self, token, subset):
        return {
            "token": token,
            "client_id": self.client_id,
            "epoch": self.epoch,
            "version": self.version,
            "salt": self._salt(),
            "hashed_set": self.hash_set(subset),
        }

    def prepare_delta_request(self, token, Δa, Δr):
        return {
            "token": token,
            "client_id": self.client_id,
            "epoch": self.epoch,
            "version": self.version,
            "Δ_add": self.hash_set(Δa),
            "Δ_remove": self.hash_set(Δr),
        }

    def export_state(self):
        return {
            "client_id": self.client_id,
            "dataset": list(self.dataset),
            "epoch": self.epoch,
            "version": self.version,
            "master_salt": base64.b64encode(self.master_salt).decode(),
        }

    @staticmethod
    def from_state(state):
        c = Client([], state["client_id"])
        c.dataset = set(state["dataset"])
        c.epoch = state["epoch"]
        c.version = state["version"]
        c.master_salt = base64.b64decode(state["master_salt"])
        return c
