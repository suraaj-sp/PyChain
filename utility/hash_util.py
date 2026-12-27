"""Hashing helpers for blocks and proof-of-work candidates."""

import hashlib as hl
import json


def hash_string_256(string):
    """Hash an encoded string with SHA-256 and return hexadecimal text."""
    return hl.sha256(string).hexdigest()


def hash_block(block):
    """Create a deterministic SHA-256 hash for a block."""
    hashable_block = block.__dict__.copy()
    # Ordered transaction dictionaries ensure stable JSON key ordering.
    hashable_block['transactions'] = [tx.to_ordered_dict() for tx in
        hashable_block['transactions']]
    return hl.sha256(json.dumps(hashable_block, sort_keys=True).encode()).hexdigest()
