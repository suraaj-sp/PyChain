"""RSA wallet operations used to create, persist, and sign identities."""

import binascii

import Crypto.Random
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import PKCS1_v1_5


class Wallet:
    """Hold one DER-encoded RSA key pair and perform signing operations."""

    def __init__(self, node_id):
        # Keys remain None until they are generated or loaded from disk.
        self.private_key = None
        self.public_key = None
        self.node_id = node_id

    def create_keys(self):
        """Generate a new RSA key pair and store it in this wallet."""
        self.private_key, self.public_key = self.generate_keys()

    def load_keys(self):
        """Load the two persisted key lines from wallet.txt."""
        try:
            with open('wallet-{}.txt'.format(self.node_id), 'r') as file:
                keys = file.readlines()
                public_key = keys[0][:-1]
                private_key = keys[1]
                self.public_key = public_key
                self.private_key = private_key
            return True
        except(IOError, IndexError):
            print("Loading wallet failed!")
            return False

    def save_keys(self):
        """Write the current public and private keys to wallet.txt."""
        if self.public_key is not None and self.private_key is not None:
            try:
                with open('wallet-{}.txt'.format(self.node_id), 'w') as file:
                    file.write(self.public_key)
                    file.write('\n')
                    file.write(self.private_key)
                return True
            except(IOError, IndexError):
                print("Saving wallet failed!")
        return False

    def generate_keys(self):
        """Generate a 1024-bit RSA pair and return hexadecimal DER keys."""
        private_key = RSA.generate(1024, Crypto.Random.new().read)
        public_key = private_key.publickey()
        return (
            binascii.hexlify(private_key.exportKey(format="DER")).decode('ascii'),
            binascii.hexlify(public_key.exportKey(format="DER")).decode('ascii'),
        )

    def sign_transaction(self, sender, recipient, amount):
        """Sign the transaction payload with the wallet private key."""
        signer = PKCS1_v1_5.new(RSA.importKey(binascii.unhexlify(self.private_key)))
        h = SHA256.new(
            (str(sender) + str(recipient) + str(amount)).encode(
                "UTF-8",
            ),
        )
        signature = signer.sign(h)
        return binascii.hexlify(signature).decode('ascii')

    @staticmethod
    def verify_transaction(transaction):
        """Verify the signature using the transaction sender public key."""
        public_key = RSA.importKey(binascii.unhexlify(transaction.sender))
        verifier = PKCS1_v1_5.new(public_key)
        h = SHA256.new(
            (str(transaction.sender) + str(transaction.recipient) + str(
                transaction.amount,
            )).encode(
                "UTF-8",
            ),
        )
        return verifier.verify(h, binascii.unhexlify(transaction.signature))
