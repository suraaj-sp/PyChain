"""Interactive command-line node for operating the blockchain."""

from blockchain import Blockchain
from utility.verification import Verification
from wallet import Wallet


class Node:
    """Run the interactive console and coordinate the wallet and blockchain."""

    def __init__(self):
        self.wallet = Wallet("cli")
        self.wallet.create_keys()
        self.blockchain = Blockchain(self.wallet.public_key, "cli")

    def get_transaction_value(self):
        """Prompt for a recipient and parse the transfer amount."""
        tx_recipient = input("Enter the recipient of the transaction: ")
        tx_amount = float(input("Your transaction amount please: "))
        return tx_recipient, tx_amount

    def get_user_choice(self):
        """Read and return the selected menu option."""
        return input("Your choice: ")

    def print_blockchain_elements(self, blockchain):
        """Print every block, followed by a separator."""
        for block in blockchain:
            print("Outputting block...")
            print(block)
        print("$" * 50 * len(blockchain))

    def listen_for_input(self):
        """Display the menu and process commands until the node is closed."""
        waiting_for_input = True
        while waiting_for_input:
            print("Please choose:")
            print("1. Add a new transaction value.")
            print("2. Mine a new Block")
            print("3. Output the blockchain blocks.")
            print("4. Check transaction validity.")
            print("5. Create WALLET.")
            print("6. Load WALLET.")
            print("7. Save keys.")
            print("q. Quit")
            user_choice = self.get_user_choice()
            if user_choice == '1':
                tx_data = self.get_transaction_value()
                recipient, amount = tx_data
                signature = self.wallet.sign_transaction(
                    self.wallet.public_key,
                    recipient,
                    amount=amount,
                )
                if self.blockchain.add_transaction(
                        self.wallet.public_key,
                        recipient,
                        signature,
                        amount=amount,
                ):
                    print("Transaction Successful.")
                else:
                    print("Transaction failed..!")
                print(self.blockchain.get_open_transactions())
            elif user_choice == '2':
                if not self.blockchain.mine_block():
                    print("Mining failed. Got no wallet?")
            elif user_choice == '3':
                self.print_blockchain_elements(self.blockchain.chain)
            elif user_choice == '4':
                if Verification.verify_transactions(
                        self.blockchain.get_open_transactions(),
                        self.blockchain.get_balance,
                ):
                    print("All transactions are valid.")
                else:
                    print("There are invalid transactions.")
            elif user_choice == '5':
                self.wallet.create_keys()
                self.blockchain = Blockchain(self.wallet.public_key, "cli")
            elif user_choice == '6':
                self.wallet.load_keys()
                self.blockchain = Blockchain(self.wallet.public_key, "cli")
            elif user_choice == '7':
                self.wallet.save_keys()
            elif user_choice == 'q':
                waiting_for_input = False
            else:
                print("Invalid")

            if not Verification.verify_chain(self.blockchain.chain):
                self.print_blockchain_elements(self.blockchain.chain)
                print("Invalid blockchain!")
                break
            print(
                "Balance of {}: {:6.2f}".format(
                    self.wallet.public_key,
                    self.blockchain.get_balance(),
                ),
            )
        else:
            print("User left!")


if __name__ == "__main__":
    node = Node()
    node.listen_for_input()
