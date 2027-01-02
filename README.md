# PyChain: Practical Python Blockchain

> **Not another to-do app.** PyChain is a working blockchain you can run, mine and connect across nodes.

PyChain is a small, applied Python blockchain project built to make core
blockchain ideas concrete through working code. It is a hands-on learning
application, not an AI-powered system: no artificial intelligence or model API
is used. The project uses ordinary Python, HTTP APIs, RSA signatures, hashing,
and a browser interface to demonstrate how a blockchain can operate.

## What the project demonstrates

- A timestamped chain of linked blocks
- A genesis block created on first startup
- Pending transactions and confirmed block transactions
- A simple proof-of-work mining algorithm
- SHA-256 hashes for blocks and proof candidates
- SHA-256 plus RSA signatures for transaction authorization
- Wallet creation, loading, and saving
- Account balances calculated from confirmed and pending transfers
- Mining rewards for the wallet that mines a block
- JSON persistence for chain and open transaction state
- Chain integrity checks for previous-block hashes and proofs
- A Flask JSON API and a responsive browser dashboard
- A legacy interactive command-line node
- Multiple nodes that share transactions and blocks over HTTP
- Conflict resolution: the longest valid chain wins

## Core ideas

### Blocks

Each `Block` contains an index, previous block hash, timestamp, proof, and a
list of transactions. The first block is the genesis block. A real block is
linked to the previous block because its `previous_hash` field stores that
block's deterministic SHA-256 hash.

### Transactions

A `Transaction` records a sender, recipient, amount, and RSA signature.
Pending transactions wait in the open-transaction pool until mining places
them into a block. A mining reward is represented as a special transaction
with sender `MINING`.

### Wallet and signatures

The wallet uses a 1024-bit RSA key pair. The public key identifies the wallet;
the private key signs transfers. `PyCryptodome` creates the keys and verifies
signatures with PKCS#1 v1.5 over a SHA-256 digest of the sender, recipient,
and amount.

Keys are encoded as hexadecimal DER text. The public key and private key are
stored in `wallet-<port>.txt`. The private key should remain private; these
files are listed in `.gitignore`.

### Proof of work

Mining combines the open transactions, previous block hash, and an increasing
integer proof. When the SHA-256 proof candidate begins with `00`, the proof
is considered valid. Mining is intentionally small and educational; the two-
hex-character difficulty is not suitable for a production network.

### Balance calculation

Balances are reconstructed from the transaction history:

- Confirmed incoming amounts increase the balance.
- Confirmed outgoing amounts decrease it.
- Pending outgoing amounts are also subtracted.
- `MINING` reward transactions increase the miner's balance.

### Persistence

`blockchain-<port>.txt` stores three JSON lines:

1. A serialized array of blocks and confirmed transactions.
2. A serialized array of open transactions waiting to be mined.
3. The list of peer nodes.

If the file is missing or invalid, the application starts with a genesis block
and an empty open-transaction pool.

## Python and third-party libraries

The project uses both standard-library modules and third-party packages:

| Library or module | Purpose |
| --- | --- |
| `hashlib` | Computes SHA-256 hashes |
| `json` | Serializes and restores blockchain data |
| `time` | Creates block timestamps |
| `functools.reduce` | Sums incoming and outgoing transaction amounts |
| `binascii` | Encodes and decodes DER keys and signatures in hexadecimal |
| `requests` | Sends transactions, blocks, and chains between nodes |
| `Flask` | Provides the HTTP API and serves the browser interface |
| `PyCryptodome` | Generates RSA keys and performs SHA-256 digital signatures |

The browser dashboard uses plain HTML, CSS, and JavaScript plus the
`fetch` API. It does not require a frontend framework.

## Project structure

| File | Role |
| --- | --- |
| `node.py` | Current Flask web server and JSON REST API |
| `OLD_node.py` | Legacy interactive command-line node |
| `blockchain.py` | Chain state, mining, balances, loading, and saving |
| `block.py` | Block data model |
| `transactions.py` | Transaction data model |
| `wallet.py` | RSA key generation, persistence, signing, and verification |
| `utility/hash_util.py` | SHA-256 helpers and block serialization for hashing |
| `utility/verification.py` | Proof-of-work and chain/transaction validation |
| `utility/printable.py` | Shared readable representation base class |
| `utility/__init__.py` | Utility package export |
| `ui/node.html` | Browser wallet, transaction, mining, and block explorer UI |
| `ui/network.html` | Peer management and conflict resolution UI |
| `blockchain-<port>.txt` | Serialized chain, pending transactions, and peers |
| `wallet-<port>.txt` | Persisted public and private wallet keys |

## Requirements

- Python 3
- Flask
- requests
- PyCryptodome

## Run the web application

Choose either setup below. Both install the dependencies needed by the Flask
web application.

### With Conda

```bash
conda create -n pychain python=3.11 pip
conda activate pychain
python -m pip install Flask requests pycryptodome
```

### Without Conda

```bash
python -m venv .venv
```

Activate the virtual environment, then install the dependencies:

```bash
source .venv/bin/activate
```

On Windows, use `.venv\Scripts\activate` instead.

```bash
python -m pip install Flask requests pycryptodome
```

### Start the server

Run this from the project root so the app can find its data files:

```bash
python node.py
```

Open `http://127.0.0.1:5000/` and click **Create wallet** to get started.

The dashboard provides these operations:

1. Create or load a wallet.
2. Send a signed transaction to a recipient.
3. Review pending transactions.
4. Mine the pending pool into a block.
5. Inspect chain blocks and transaction flow.

## Run multiple nodes

Start each node in its own terminal:

```bash
python node.py -p 5000
python node.py -p 5001
```

1. Open each node in the browser and create or load a wallet.
2. On each node's **Network** page, add the other node (for example
   `127.0.0.1:5001`). A connection only works one way, so add both sides.
3. Send coins and mine. New transactions and blocks are sent to peers.
4. Reload the page to see updates from another node.
5. If a node has fallen behind, click **Resolve conflicts**. This also clears
   its open transactions when the chain is replaced.

The server listens on `127.0.0.1` only. It has no authentication and returns
the private key from `/wallet`, so do not expose it to the public internet.

## Screenshots

### Wallet dashboard

![Wallet dashboard](images/wallet-dashboard.png)

### Mining and transactions

![Mining and transactions](images/mining-and-transactions.png)

### Network operations

![Network operations](images/network-operations.png)

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/wallet` | Generate and save a new RSA wallet |
| `GET` | `/wallet` | Load the saved wallet |
| `GET` | `/balance` | Get the current wallet balance |
| `POST` | `/transaction` | Create and validate a signed transaction |
| `GET` or `POST` | `/mine` | Mine pending transactions into a block |
| `GET` | `/transactions` | List open transactions |
| `GET` | `/chain` | List all serialized chain blocks |
| `GET` | `/` | Serve the browser UI |
| `GET` | `/network` | Serve the network management UI |
| `POST` | `/node` | Add a peer node |
| `DELETE` | `/node/<node_url>` | Remove a peer node |
| `GET` | `/nodes` | List all peer nodes |
| `POST` | `/broadcast-transaction` | Receive a transaction from a peer |
| `POST` | `/broadcast-block` | Receive a block from a peer |
| `POST` | `/resolve-conflicts` | Adopt the longest valid peer chain |

## Run the legacy console node

The original command-line interface is still available:

```bash
python OLD_node.py
```

Its menu creates, loads, and saves wallets, submits transactions, mines blocks,
prints chain data, and verifies pending and confirmed state.

## Educational scope

This is a practical Python learning project. It demonstrates applied concepts
including object-oriented modeling, RSA cryptography, hashing, proof-of-work,
JSON persistence, HTTP routes, and browser-to-server communication. It does not
implement a production distributed consensus network or a secure peer-to-peer
protocol.
