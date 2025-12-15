import hashlib
import os

class Client:
    def __init__(self, dataset):
        self.salt = os.urandom(16)
        self.dataset = set(dataset)
        self.previous_dataset = set(dataset)
        self.version = 1

    def hash_item(self, x):
        return hashlib.sha256(self.salt + str(x).encode()).hexdigest()

    def hash_set(self, dataset):
        return {self.hash_item(x) for x in dataset}

    def prepare_initial_request(self, token):
        hashed = self.hash_set(self.dataset)
        return {
            "token": token,
            "type": "initial",
            "version": self.version,
            "hashed_set": hashed,
            "salt": self.salt
        }

    def update_dataset(self, new_dataset):
        new_set = set(new_dataset)
        Δ_add = new_set - self.dataset
        Δ_remove = self.dataset - new_set

        self.previous_dataset = self.dataset
        self.dataset = new_set
        self.version += 1

        return Δ_add, Δ_remove

    def prepare_delta_request(self, token, Δ_add, Δ_remove):
        return {
            "token": token,
            "type": "delta",
            "version": self.version,
            "Δ_add": {self.hash_item(x) for x in Δ_add},
            "Δ_remove": {self.hash_item(x) for x in Δ_remove},
            "salt": self.salt
        }
