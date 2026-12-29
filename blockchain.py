"""Core blockchain state and operations."""

import json
from functools import reduce

import requests

from block import Block
from transactions import Transaction
from utility.hash_util import hash_block
from utility.verification import Verification
from wallet import Wallet

# The reward paid to the participant that mines a new block.
MINING_REWARD = 10


class Blockchain:
    """Manage blocks, pending transactions, balances, mining, and persistence."""

    def __init__(self, public_key, node_id):
        # Genesis is the first block; it has no predecessor or prior transactions.
        genesis_block = Block(0, "", [], 100, 0)
        self.chain = [genesis_block]
        self.__open_transactions = []
        self.__peer_nodes = set()
        self.public_key = public_key
        self.node_id = node_id
        self.resolve_conflicts = False
        # Restore saved data before assigning the node that owns this blockchain.
        self.load_data()

    # Return a copy so callers cannot change the real chain.
    @property
    def chain(self):
        return self.__chain[:]

    @chain.setter
    def chain(self, val):
        self.__chain = val

    # Transactions waiting to be mined.
    def get_open_transactions(self):
        return self.__open_transactions[:]

    def load_data(self):
        """Load the chain and pending transactions from blockchain.txt."""
        try:
            with open("blockchain-{}.txt".format(self.node_id), mode="r") as file:
                file_content = file.readlines()

                # The first line is a JSON list containing every saved block.
                blockchain = json.loads(file_content[0][:-1])
                updated_blockchain = []
                for block in blockchain:
                    # Recreate Transaction objects so they keep their class behavior.
                    converted_tx = [
                        Transaction(
                            tx["sender"],
                            tx["recipient"],
                            tx["signature"],
                            tx["amount"],
                        )
                        for tx in block["transactions"]
                    ]
                    updated_blockchain.append(
                        Block(
                            block["index"],
                            block["previous_hash"],
                            converted_tx,
                            block["proof"],
                            block["timestamp"],
                        ),
                    )
                self.chain = updated_blockchain

                # The second line is a JSON list of transactions awaiting mining.
                open_transactions = json.loads(file_content[1][:-1])
                updated_transactions = []
                for tx in open_transactions:
                    updated_transactions.append(
                        Transaction(
                            tx["sender"],
                            tx["recipient"],
                            tx["signature"],
                            tx["amount"],
                        ),
                    )
                self.__open_transactions = updated_transactions
                peer_nodes = json.loads(file_content[2])
                self.__peer_nodes = set(peer_nodes)
        except (IOError, IndexError, ValueError):
            # A missing or incomplete file leaves the initialized chain in place.
            print("Handled Exception!")

    def save_data(self):
        """Serialize the chain and pending transactions to blockchain.txt."""
        try:
            with open("blockchain-{}.txt".format(self.node_id), mode="w") as file:
                # Convert blocks and their nested transactions to dictionaries.
                savable_chain = [
                    block.__dict__
                    for block in [
                        Block(
                            block_el.index,
                            block_el.previous_hash,
                            [tx.__dict__ for tx in block_el.transactions],
                            block_el.proof,
                            block_el.timestamp,
                        )
                        for block_el in self.__chain
                    ]
                ]
                file.write(json.dumps(savable_chain))
                file.write("\n")
                savable_tx = [tx.__dict__ for tx in self.__open_transactions]
                file.write(json.dumps(savable_tx))
                file.write('\n')
                file.write(json.dumps(list(self.__peer_nodes)))
        except IOError:
            print("Saving failed!")

    def proof_of_work(self):
        """Find a proof whose hash with the previous hash meets the difficulty."""
        last_block = self.__chain[-1]
        last_hash = hash_block(last_block)
        proof = 0

        # Increment until the candidate hash starts with the required zeros.
        while not Verification.valid_proof(self.__open_transactions, last_hash, proof):
            proof += 1
        return proof

    def get_balance(self, sender=None):
        """Calculate the hosting node's confirmed and pending balance."""
        if sender is None:
            if self.public_key is None:
                return None
            participant = self.public_key
        else:
            participant = sender
        # Collect amounts sent by this participant in confirmed blocks.
        tx_sender = [
            [
                tx.amount
                for tx in block.transactions
                if tx.sender == participant
            ]
            for block in self.__chain
        ]

        # Pending outgoing transactions reduce the available balance immediately.
        open_tx_sender = [
            tx.amount
            for tx in self.__open_transactions
            if tx.sender == participant
        ]
        tx_sender.append(open_tx_sender)
        amount_sent = reduce(
            lambda tx_sum, tx_amt: tx_sum + sum(tx_amt),
            tx_sender,
            0,
        )

        # Collect all amounts received by this participant in confirmed blocks.
        tx_recipient = [
            [
                tx.amount
                for tx in block.transactions
                if tx.recipient == participant
            ]
            for block in self.__chain
        ]
        amount_received = reduce(
            lambda tx_sum, tx_amt: tx_sum + sum(tx_amt),
            tx_recipient,
            0,
        )

        return amount_received - amount_sent

    def get_last_blockchain_value(self):
        """Return the newest block, or None when no chain exists."""
        if len(self.__chain) < 1:
            return None
        return self.__chain[-1]

    def add_transaction(
        self,
        sender,
        recipient,
        signature,
        amount=1.0,
        is_receiving=False,
    ):
        """Validate and append a transaction to the pending transaction pool."""
        if self.public_key is None:
            return False
        transaction = Transaction(sender, recipient, signature, amount)
        if not Wallet.verify_transaction(transaction):
            return False
        if Verification.verify_transaction(transaction, self.get_balance):
            self.__open_transactions.append(transaction)
            self.save_data()
            # Share only locally created transactions, to avoid loops.
            if not is_receiving:
                for node in self.__peer_nodes:
                    url = 'http://{}/broadcast-transaction'.format(node)
                    try:
                        response = requests.post(
                            url,
                            json={
                                "sender": sender,
                                "recipient": recipient,
                                "amount": amount,
                                "signature": signature,
                            },
                            timeout=3,
                        )
                        if not response.ok:
                            print("Peer {} declined the transaction".format(node))
                    except requests.exceptions.RequestException:
                        continue
            return True
        return False

    def mine_block(self):
        """Mine pending transactions into a new block and award the miner."""
        if self.public_key is None:
            return None
        last_block = self.__chain[-1]
        hashed_block = hash_block(last_block)
        proof = self.proof_of_work()

        # Mining acts as a special sender, creating the node's reward.
        reward_transaction = Transaction(
            "MINING",
            self.public_key,
            "",
            MINING_REWARD,
        )

        # Copy pending transactions so mining cannot mutate the pool directly.
        copied_transactions = self.__open_transactions[:]
        for tx in copied_transactions:
            if not Wallet.verify_transaction(tx):
                return None
        copied_transactions.append(reward_transaction)

        block = Block(
            len(self.__chain),
            hashed_block,
            copied_transactions,
            proof,
        )

        self.__chain.append(block)
        self.__open_transactions = []
        self.save_data()
        for node in self.__peer_nodes:
            # Send the new block to every peer.
            url = 'http://{}/broadcast-block'.format(node)
            converted_block = block.__dict__.copy()
            converted_block["transactions"] = [tx.__dict__ for tx in
                block.transactions]
            try:
                response = requests.post(
                    url,
                    json={
                        "block": converted_block,
                    },
                    timeout=3,
                )
                if not response.ok:
                    print("Peer {} declined the transaction".format(node))
                if response.status_code == 409:
                    self.resolve_conflicts = True
            except requests.exceptions.ConnectionError:
                continue
        return block

    # Validate a block received from a peer and append it.
    def add_block(self, block):
        transactions = [Transaction(
            tx["sender"],
            tx["recipient"],
            tx["signature"],
            tx["amount"],
        ) for tx in block["transactions"]]
        proof_is_valid = Verification.valid_proof(
            transactions[:-1],
            block["previous_hash"],
            block["proof"],
        )
        hashes_match = hash_block(self.chain[-1]) == block["previous_hash"]
        if not proof_is_valid or not hashes_match:
            return False
        converted_block = Block(
            block["index"],
            block["previous_hash"],
            transactions,
            block["proof"],
            block["timestamp"],
        )
        self.__chain.append(converted_block)
        # Remove pending transactions that this block already contains.
        stored_transactions = self.__open_transactions[:]
        for itx in block["transactions"]:
            for opentx in stored_transactions:
                if opentx.sender == itx["sender"] and opentx.recipient == itx[
                    "recipient"
                ] and opentx.amount == itx["amount"] and opentx.signature == itx[
                    "signature"
                ]:
                    try:
                        self.__open_transactions.remove(opentx)
                    except ValueError:
                        print("Item was already removed.")

        self.save_data()
        return True

    # Consensus rule: the longest valid chain wins.
    def resolve(self):
        winner_chain = self.chain
        replace = False
        for node in self.__peer_nodes:
            url = 'http://{}/chain'.format(node)
            try:
                response = requests.get(url)
                node_chain = response.json()
                node_chain = [Block(
                    block["index"],
                    block["previous_hash"],
                    [Transaction(
                        tx["sender"],
                        tx["recipient"],
                        tx["signature"],
                        tx["amount"], ) for tx in block["transactions"]],
                    block["proof"],
                    block["timestamp"], ) for block in node_chain]
                node_chain_length = len(node_chain)
                local_chain_length = len(self.chain)
                if node_chain_length > local_chain_length and Verification.verify_chain(
                        node_chain,
                ):
                    winner_chain = node_chain
                    replace = True
            except requests.exceptions.ConnectionError:
                continue
        self.resolve_conflicts = False
        self.chain = winner_chain
        # Old pending transactions may not fit the new chain.
        if replace:
            self.__open_transactions = []
        self.save_data()
        return replace

    # Peer list management; every change is saved to disk.
    def add_peer_nodes(self, node):
        self.__peer_nodes.add(node)
        self.save_data()

    def remove_peer_node(self, node):
        self.__peer_nodes.discard(node)
        self.save_data()

    def get_peer_nodes(self):
        return list(self.__peer_nodes)
