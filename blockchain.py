import json
from functools import reduce

from block import Block
from hash_util import hash_block
from transactions import Transaction
from verification import Verification
# The blockchain stores each transaction with a reference to the previous one.

MINING_REWARD = 10

blockchain = []
open_transactions = []
owner = "Max"


def load_data():
    global blockchain
    global open_transactions
    try:
        with open("blockchain.txt", mode="r") as file:
            # file_content = pickle.loads(file.read())
            file_content = file.readlines()

            # blockchain = file_content["Chain"]
            # open_transactions = file_content["OT"]
            blockchain = json.loads(file_content[0][:-1])
            updated_blockchain = []
            for block in blockchain:
                converted_tx = [
                    Transaction(tx["sender"], tx["recipient"], tx["amount"]) for tx in
                    block["transactions"]]
                updated_block = Block(
                    block["index"],
                    block["previous_hash"],
                    converted_tx,
                    block["proof"],
                    block["timestamp"],
                )
                updated_blockchain.append(updated_block)
            blockchain = updated_blockchain
            open_transactions = json.loads(file_content[1])
            updated_transactions = []
            for tx in open_transactions:
                updated_transaction = Transaction(
                    tx["sender"],
                    tx["recipient"],
                    tx["amount"],
                )
                updated_transactions.append(updated_transaction)
            open_transactions = updated_transactions
    except (IOError, IndexError):
        genesis_block = Block(0, "", [], 100, 0)
        blockchain = [genesis_block]
        open_transactions = []


load_data()


def save_data():
    try:
        with open("blockchain.txt", mode="w") as file:
            savable_chain = [block.__dict__ for block in [Block(
                block_el.index,
                block_el.previous_hash,
                [tx.__dict__ for tx in block_el.transactions],
                block_el.proof,
                block_el.timestamp,
            ) for block_el in blockchain]]
            file.write(json.dumps(savable_chain))
            file.write("\n")
            savable_tx = [tx.__dict__ for tx in open_transactions]
            file.write(json.dumps(savable_tx))
            # save_data = {
            #     "Chain": blockchain,
            #     "OT": open_transactions,
            # }
            # file.write(pickle.dumps(save_data))
    except IOError:
        print("Saving failed!")


def proof_of_work():
    last_block = blockchain[-1]
    last_hash = hash_block(last_block)
    proof = 0
    verifier = Verification()
    while not verifier.valid_proof(open_transactions, last_hash, proof):
        proof += 1
    return proof


def get_balance(participant):
    tx_sender = [
        [tx.amount for tx in block.transactions if tx.sender == participant]
        for block in blockchain]
    open_tx_sender = [tx.amount for tx in open_transactions if
        tx.sender == participant]
    tx_sender.append(open_tx_sender)
    amount_sent = reduce(
        lambda tx_sum, tx_amt: tx_sum + sum(tx_amt),
        tx_sender,
        0,
    )

    tx_recipient = [
        [tx.amount for tx in block.transactions if tx.recipient == participant]
        for block in blockchain]
    amount_received = reduce(
        lambda tx_sum, tx_amt: tx_sum + sum(tx_amt),
        tx_recipient,
        0,
    )

    return amount_received - amount_sent


def get_last_blockchain_value():
    # Return the latest transaction in the chain.
    if len(blockchain) < 1:
        return None
    return blockchain[-1]


def add_transaction(recipient, sender=owner, amount=1.0):
    # Append a transaction containing the previous transaction and amount.
    # transaction = {"Sender": sender, "Recipient": recipient, "Amount": amount}
    transaction = Transaction(sender, recipient, amount)
    verifier = Verification()
    if verifier.verify_transaction(transaction, get_balance):
        open_transactions.append(transaction)
        save_data()
        return True
    return False


def mine_block():
    last_block = blockchain[-1]
    hashed_block = hash_block(last_block)
    proof = proof_of_work()
    # reward_transaction = {
    #     "Sender": "Mining", "Recipient": owner, "Amount": MINING_REWARD,
    # }
    reward_transaction = Transaction("MINING", owner, MINING_REWARD)
    copied_transactions = open_transactions[:]
    copied_transactions.append(reward_transaction)
    block = Block(len(blockchain), hashed_block, copied_transactions, proof)
    blockchain.append(block)
    return True



