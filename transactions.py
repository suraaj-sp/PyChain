"""Transaction data model and stable ordered-hash representation."""

from typing import OrderedDict

from utility.printable import Printable


class Transaction(Printable):
    """Represent a transfer of currency between two participants."""

    def __init__(self, sender, recipient, signature, amount):
        # Keep the participant names and transfer amount as transaction fields.
        self.sender = sender
        self.recipient = recipient
        self.amount = amount
        self.signature = signature

    def to_ordered_dict(self):
        """Convert the transaction to a stable dictionary for hashing."""
        return OrderedDict([
            ('sender', self.sender),
            ('recipient', self.recipient),
            ('amount', self.amount),
        ])
