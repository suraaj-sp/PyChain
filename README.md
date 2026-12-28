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
- Creates RSA wallet keys and signs transactions
- Saves and restores chain data in `blockchain.txt`
- Verifies block hashes and proofs before continuing

## Requirements

- Python 3
- The `pycryptodome` package, used for RSA wallet keys and signatures

Install the dependency with:

```bash
pip install pycryptodome
```

## Run the application

From the project directory:

```bash
python OLD_node.py
```

The node creates a wallet key pair when it starts. Its menu supports:

```text
1. Add a new transaction
2. Mine a new block
3. Output all blockchain blocks
4. Check transaction validity
5. Create wallet
6. Load wallet
7. Save wallet keys
q. Quit
```

## How it works

1. `Node` creates a `Wallet`, generates RSA keys, and starts the interactive menu.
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
| `OLD_node.py` | Interactive command-line interface |
| `blockchain.py` | Chain state, mining, balances, and persistence |
| `block.py` | Block data model |
| `transactions.py` | Transaction data model |
| `utility/hash_util.py` | SHA-256 hashing helpers |
| `utility/verification.py` | Proof-of-work and chain validation |
| `utility/printable.py` | Shared console representation |
| `wallet.py` | RSA key generation, wallet persistence, and transaction signing |
| `blockchain.txt` | Serialized chain and pending transactions |
| `wallet.txt` | Saved public and private wallet keys |

## Storage format

`blockchain.txt` contains two lines:

1. A JSON array of serialized blocks
2. A JSON array of pending transactions

Deleting this file resets the application to a new chain with its genesis block.

Use menu options 5-7 to create, load, or save wallet keys. Keep `wallet.txt`
private because it contains the wallet's private key.
