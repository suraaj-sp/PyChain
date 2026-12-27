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


def get_transaction_value():
    # Convert the user's input from text to a floating-point number.
    tx_recipient = input("Enter the recipient of the transaction: ")
    tx_amount = float(input("Your transaction amount please: "))
    return tx_recipient, tx_amount


def get_user_choice():
    user_input = input("Your choice: ")
    return user_input


def print_blockchain_elements():
    # Output the blockchain list to console.
    for block in blockchain:
        print("Outputting block...")
        print(block)
    else:
        print("*" * 50 * len(blockchain))


waiting_for_input = True

if __name__ == '__main__':
    # Create the first transaction using the default previous transaction.
    while waiting_for_input:
        print("Please choose:")
        print("1. Add a new transaction value.")
        print("2. Mine a new Block")
        print("3. Output the blockchain blocks.")
        print("4. Check transaction validity.")
        print("q. Quit")
        user_choice = get_user_choice()
        if user_choice == '1':
            tx_data = get_transaction_value()
            recipient, amount = tx_data
            if add_transaction(recipient, amount=amount):
                print("Transaction Successful.")
            else:
                print("Transaction failed..!")
            print(open_transactions)
        elif user_choice == '2':
            if mine_block():
                open_transactions = []
                save_data()
        elif user_choice == '3':
            print_blockchain_elements()
        elif user_choice == '4':
            verifier = Verification()
            if verifier.verify_transactions():
                print("All transactions are valid.")
            else:
                print("There are invalid transactions.")
        elif user_choice == 'q':
            waiting_for_input = False
        else:
            print("Invalid")
        verifier = Verification()
        if not verifier.verify_chain(blockchain):
            print_blockchain_elements()
            print("Invalid blockchain!")
            break
        print("Balance of {}: {:6.2f}".format("Max", get_balance("Max")))
    else:
        print("User left!")
