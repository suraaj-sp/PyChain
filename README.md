# Python Blockchain

A small, educational blockchain implementation written in Python. It runs as an
interactive command-line application and demonstrates blocks, transactions,
balances, persistence, and proof-of-work.

## Features

- Creates a genesis block when no saved chain exists
- Adds and validates pending transactions
- Mines blocks with a simple proof-of-work algorithm
- Awards a configurable mining reward
- Calculates participant balances
- Saves and restores chain data in `blockchain.txt`
- Verifies block hashes and proofs before continuing

## Requirements

- Python 3
- No third-party Python packages

## Run the application

From the project directory:

```bash
python node.py
```

The node uses `MAX` as its participant ID. Its menu supports:

```text
1. Add a new transaction
2. Mine a new block
3. Output all blockchain blocks
4. Check transaction validity
q. Quit
```

## How it works

1. `Node` starts the interactive menu and creates a `Blockchain`.
2. `Blockchain.add_transaction()` creates a `Transaction` and checks whether the
   sender has enough funds.
3. `Blockchain.mine_block()` performs proof-of-work, creates a block, and adds
   the mining reward.
4. `Blockchain.save_data()` writes the chain and open transactions to
   `blockchain.txt`.
5. `Verification.verify_chain()` confirms that each block points to the
   previous block's hash and contains a valid proof.

## Project files

| File | Purpose |
| --- | --- |
| `node.py` | Interactive command-line interface |
| `blockchain.py` | Chain state, mining, balances, and persistence |
| `block.py` | Block data model |
| `transactions.py` | Transaction data model |
| `utility/hash_util.py` | SHA-256 hashing helpers |
| `utility/verification.py` | Proof-of-work and chain validation |
| `utility/printable.py` | Shared console representation |
| `blockchain.txt` | Serialized chain and pending transactions |

## Storage format

`blockchain.txt` contains two lines:

1. A JSON array of serialized blocks
2. A JSON array of pending transactions

Deleting this file resets the application to a new chain with its genesis block.
