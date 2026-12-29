"""Flask HTTP server and browser entry point for the blockchain."""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from blockchain import Blockchain
from wallet import Wallet

app = Flask(__name__)
# Shared in-memory wallet and chain instances serve all API routes.

CORS(app)


@app.route("/wallet", methods=["POST"])
def create_keys():
    """Create a wallet and reconnect the blockchain to its public key."""
    global blockchain
    wallet.create_keys()
    if wallet.save_keys():
        blockchain = Blockchain(wallet.public_key)
        response = {
            "public_key": wallet.public_key,
            "private_key": wallet.private_key,
            "funds": blockchain.get_balance(),
        }
        return jsonify(response), 201
    else:
        response = {
            "message": "Saving keys failed.",
        }
        return jsonify(response), 500


@app.route('/wallet', methods=["GET"])
def load_keys():
    """Load wallet.txt and reconnect the blockchain state."""
    global blockchain
    if wallet.load_keys():
        blockchain = Blockchain(wallet.public_key, port)
        response = {
            "public_key": wallet.public_key,
            "private_key": wallet.private_key,
            "funds": blockchain.get_balance(),
        }
        return jsonify(response), 201
    else:
        response = {
            "message": "Loading keys failed.",
        }
        return jsonify(response), 500


@app.route("/balance", methods=["GET"])
def get_balance():
    """Return the node wallet's calculated balance."""
    balance = blockchain.get_balance()
    if balance is not None:
        response = {
            "message": "fetched balance successfully",
            "funds": balance,
        }
        return jsonify(response), 201
    else:
        response = {
            "message": "Loading balance failed.",
            "wallet_set_up": wallet.public_key is not None,
        }
        return jsonify(response), 500


@app.route("/", methods=["GET"])
def get_node_ui():
    """Serve the browser dashboard file."""
    return send_from_directory("ui", "node.html")


@app.route("/network", methods=["GET"])
def get_network_ui():
    """Serve the browser dashboard file."""
    return send_from_directory("ui", "network.html")


@app.route("/broadcast-transaction")
def broadcast_transaction():
    values = request.get_json()
    if not values:
        response = {"message": "No data found."}
        return jsonify(response), 400
    required = ["sender", "recipient", "amount", "signature"]
    if not all(key in values for key in required):
        response = {"message": "some data is missing."}
        return jsonify(response), 400
    sucess = blockchain.add_transaction(
        values["recipient"],
        values["sender"],
        values["amount"],
        values["signature"],
    )
    if sucess:
        response = {

        }
    else:
        response = {

        }


@app.route("/transaction", methods=["POST"])
def add_transaction():
    """Validate request fields, sign, and queue a new transaction."""
    if wallet.public_key is None:
        response = {
            "message": "no wallet set up.",
        }
        return jsonify(response), 400
    values = request.get_json()
    if not values:
        response = {
            "message": "No data found.",
        }
        return jsonify(response), 400
    required_field = ["recipient", "amount"]
    if not all(field in values for field in required_field):
        response = {
            "message": "required data is missing.",
        }
        return jsonify(response), 400
    recipient = values["recipient"]
    amount = values["amount"]
    signature = wallet.sign_transaction(wallet.public_key, recipient, amount)
    success = blockchain.add_transaction(
        wallet.public_key,
        recipient,
        signature,
        amount,
        is_receiving=True,
    )
    if success:
        response = {
            "message": "Successfully added transaction.",
            "transaction": {
                "sender": values["sender"],
                "recipient": values["recipient"],
                "amount": values["amount"],
                "signature": values["signature"],

            },
        }
        return jsonify(response), 201
    else:
        response = {
            "message": "creating a transaction failed.",
        }
        return jsonify(response), 500


@app.route("/mine", methods=["GET", "POST"])
def mine():
    """Mine the open transaction pool into the next block."""
    global blockchain
    block = blockchain.mine_block()
    if block is not None:
        dict_block = block.__dict__.copy()
        dict_block['transactions'] = [tx.__dict__ for tx in
            dict_block['transactions']]
        response = {
            "message": "Block added successfully.",
            "block": dict_block,
            "funds": blockchain.get_balance(),
        }
        return jsonify(response), 201
    else:
        response = {
            "message": "adding a block failed.",
            "wallet_set_up": wallet.public_key is not None,
        }
        return jsonify(response), 500


@app.route("/transactions", methods=["GET"])
def get_open_transactions():
    """Return all transactions waiting for a mined block."""
    transactions = blockchain.get_open_transactions()
    dict_transactions = [tx.__dict__ for tx in transactions]
    return jsonify(dict_transactions), 200


@app.route("/chain", methods=["GET"])
def get_chain():
    """Return a JSON snapshot of the complete chain."""
    chain_snapshot = blockchain.chain
    dict_chain = [block.__dict__.copy() for block in chain_snapshot]
    for dict_block in dict_chain:
        dict_block['transactions'] = [tx.__dict__ for tx in
            dict_block['transactions']]
    return jsonify(dict_chain), 200


@app.route("/node", methods=["POST"])
def add_node():
    global blockchain
    values = request.get_json()
    if not values:
        response = {
            "message": "no data attached.",
        }
        return jsonify(response), 400
    if 'node' not in values:
        response = {
            "message": "no node data found.",
        }
        return jsonify(response), 400
    node = values.get('node')
    blockchain.add_peer_nodes(node)
    response = {
        "message": "Node added successfully",
        "all_nodes": blockchain.get_peer_nodes(),
    }
    return jsonify(response), 201


@app.route("/node/<path:node_url>", methods=["DELETE"])
def remove_node(node_url):
    if node_url == "" or node_url is None:
        response = {
            "message": "No node found.",
        }
        return jsonify(response), 400
    blockchain.remove_peer_node(node_url)
    response = {
        "message": "Node removed",
        "all_nodes": blockchain.get_peer_nodes(),
    }
    return jsonify(response), 200


@app.route("/nodes", methods=["GET"])
def get_nodes():
    nodes = blockchain.get_peer_nodes()
    response = {
        "all_nodes": nodes,
    }
    return jsonify(response), 200


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser()
    parser.add_argument('-p', '--port', type=int, default=5000)
    args = parser.parse_args()
    port = args.port
    wallet = Wallet(port)
    blockchain = Blockchain(wallet.public_key, port)
    app.run(host='127.0.0.1', port=port)
