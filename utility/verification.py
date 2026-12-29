"""Chain, proof-of-work, and transaction verification helpers."""

from utility.hash_util import hash_block, hash_string_256
from wallet import Wallet


class Verification:
    """Provide the project-wide validation checks."""

    @staticmethod
    def valid_proof(transactions, last_hash, proof):
        # Build the proof-of-work candidate from pending transactions,
        # the previous block hash, and the candidate proof number.
        guess = (str([tx.to_ordered_dict() for tx in transactions]) + str(
            last_hash,
        ) + str(proof)).encode()
        # A valid proof is accepted only when the SHA-256 hash starts with 00.
        guess_hash = hash_string_256(guess)
        print(guess_hash)
        return guess_hash[:2] == '00'

    @classmethod
    def verify_chain(cls, blockchain):
        # Check every block after genesis, including its link and proof.
        for index, block in enumerate(blockchain):
            # The genesis block has no previous block and needs no link check.
            if index == 0:
                continue

            # Confirm that this block points to the actual hash of the previous block.
            if block.previous_hash != hash_block(blockchain[index - 1]):
                return False
            # Exclude the final mining reward, then verify the stored proof.
            if not cls.valid_proof(
                    block.transactions[:-1],
                    block.previous_hash,
                    block.proof,
            ):
                print("Proof of work is invalid")
                return False
        return True

    @staticmethod
    def verify_transaction(transaction, get_balance, check_funds=True):
        # A transaction is valid when the sender's balance covers its amount.
        if check_funds:
            sender_balance = get_balance(transaction.sender)
            return sender_balance >= transaction.amount and Wallet.verify_transaction(
                transaction,
            )
        else:
            return Wallet.verify_transaction(transaction)

    @classmethod
    def verify_transactions(cls, open_transactions, get_balance):
        # Every pending transaction must pass validation for the whole set to pass.
        return all(
            [cls.verify_transaction(tx, get_balance, False) for tx in open_transactions],
        )
