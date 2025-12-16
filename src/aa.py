import json
import time
from nacl import signing, exceptions


class AuthorizationAuthority:
    def __init__(self):
        self.signing_key = signing.SigningKey.generate()
        self.verify_key = self.signing_key.verify_key

    def issue_token(self, client_id, scope, epoch, subset_commitment, ttl=300):
        payload = {
            "iss": "AA",
            "sub": client_id,
            "scope": scope,
            "epoch": epoch,
            "subset_commitment": subset_commitment,
            "valid_to": int(time.time() + ttl),
        }
        encoded = json.dumps(payload, sort_keys=True).encode()
        sig = self.signing_key.sign(encoded).signature.hex()
        payload["signature"] = sig
        return payload

    def verify(self, token):
        try:
            signature = bytes.fromhex(token["signature"])
            signed = json.dumps(
                {k: token[k] for k in token if k != "signature"},
                sort_keys=True
            ).encode()
            self.verify_key.verify(signed, signature)
        except exceptions.BadSignatureError:
            return False

        return token["valid_to"] >= time.time()
