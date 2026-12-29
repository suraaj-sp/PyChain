"""Block data model for linked blockchain records."""

import time
from utility.printable import Printable


class Block(Printable):
    """Represent one block in the blockchain."""

    def __init__(self, index, previous_hash, transactions, proof, timestamp=None):
        # Store the block position, predecessor hash, data, and proof.
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = time.time() if timestamp is None else timestamp
        self.transactions = transactions
        self.proof = proof

    def __repr__(self) -> str:
        """Return a readable representation of the block fields."""
        return str(self.__dict__)
