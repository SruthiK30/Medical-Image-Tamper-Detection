from web3 import Web3
import json
import os

# -----------------------------
# CONNECT TO GANACHE
# -----------------------------
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

print("Connected:", w3.is_connected())

if not w3.is_connected():
    raise Exception("❌ Failed to connect to Ganache")

accounts = w3.eth.accounts
print("Available Accounts:", accounts)

if len(accounts) == 0:
    raise Exception("❌ No Ganache accounts found")

account = accounts[0]
print("Using account:", account)


# -----------------------------
# LOAD ABI
# -----------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
abi_path = os.path.join(BASE_DIR, "abi.json")

if not os.path.exists(abi_path):
    raise Exception("❌ abi.json not found")

with open(abi_path) as f:
    abi = json.load(f)


# -----------------------------
# CONTRACT DETAILS
# -----------------------------
contract_address = "0x33746E9B2684641ADe3631aAc5522372087c5F2f"

contract = w3.eth.contract(address=contract_address, abi=abi)


# =============================
# ✅ STORE IMAGE (FINAL)
# =============================
import hashlib

import os
from web3 import Web3

def store_image(image_path):
    try:
        print("📦 Storing image path:", image_path)

        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        full_path = os.path.join(BASE_DIR, "media", os.path.basename(image_path))

        # 🔥 READ IMAGE
        with open(full_path, "rb") as f:
            image_bytes = f.read()

        # 🔥 HASH
        image_hash = Web3.keccak(image_bytes)

        # 🔥 CHECK BEFORE STORING
        existing_id = contract.functions.imageHashToId(image_hash).call()

        nonce = w3.eth.get_transaction_count(account, 'pending')

        tx = contract.functions.storeImage(
            image_path,
            image_hash
        ).build_transaction({
            'from': account,
            'nonce': nonce,
            'gas': 300000,
            'gasPrice': w3.to_wei('20', 'gwei'),
            'chainId': 1337
        })

        tx_hash = w3.eth.send_transaction(tx)

        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

        if receipt.status != 1:
            return None, None, "failed"

        # 🔥 GET FINAL ID
        image_id = contract.functions.imageHashToId(image_hash).call()

        # 🔥 DECIDE STATUS
        if existing_id != 0:
            print("⚠️ Duplicate image")
            return tx_hash.hex(), existing_id, "exists"
        else:
            print("✅ New image stored")
            return tx_hash.hex(), image_id, "stored"

    except Exception as e:
        print("❌ Store Error:", e)
        return None, None, "failed"
# =============================
# ✅ RETRIEVE IMAGE PATH (FIXED)
# =============================
def retrieve_image(image_id):
    try:
        print("🔍 Retrieving image ID:", image_id)

        # ✅ DIRECT STRING RETURN
        image_path = contract.functions.getImage(image_id).call()

        if not image_path:
            print("❌ No image found")
            return None

        print("✅ Retrieved path:", image_path)

        return image_path

    except Exception as e:
        print("❌ Retrieve Error:", e)
        return None