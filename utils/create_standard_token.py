from web3 import Web3
from eth_utils import to_checksum_address
import json

CONTRACT_ADDRESS = to_checksum_address("0x1aF1E40bDd99649d4bab8B331372c81cfb3aD63a")
PRIVATE_KEY = ""
ACCOUNT_ADDRESS = to_checksum_address("0x317987A491E3042Da60F06F7eCC7551e820C9F28")

web3 = Web3(Web3.HTTPProvider(settings.ZG_TESTNET_URL))

if not web3.is_connected():
    raise ValueError("Failed to connect to the 0G testnet")

contract_abi = json.loads(
    """[{"inputs":[{"internalType":"address","name":"owner","type":"address"},{"internalType":"address","name":"_feeReceiver","type":"address"},{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"stateMutability":"nonpayable","type":"constructor"},{"inputs":[{"internalType":"address","name":"owner","type":"address"}],"name":"OwnableInvalidOwner","type":"error"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"OwnableUnauthorizedAccount","type":"error"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"previousOwner","type":"address"},{"indexed":true,"internalType":"address","name":"newOwner","type":"address"}],"name":"OwnershipTransferred","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"tokenAddress","type":"address"},{"indexed":true,"internalType":"address","name":"creator","type":"address"},{"indexed":false,"internalType":"string","name":"tokenType","type":"string"}],"name":"TokenCreated","type":"event"},{"inputs":[{"internalType":"string","name":"name_","type":"string"},{"internalType":"string","name":"symbol_","type":"string"},{"internalType":"uint8","name":"decimals_","type":"uint8"},{"internalType":"uint256","name":"totalSupply_","type":"uint256"}],"name":"createStandardToken","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"payable","type":"function"},{"inputs":[],"name":"feeReceiver","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"getManagedTokens","outputs":[{"internalType":"address[]","name":"","type":"address[]"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"uint256","name":"","type":"uint256"}],"name":"managedTokens","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"owner","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"renounceOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[],"name":"serviceFee","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"_feereceiver","type":"address"}],"name":"setFeeReceiver","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"name":"setServiceFee","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"newOwner","type":"address"}],"name":"transferOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"}]"""
)

contract = web3.eth.contract(address=CONTRACT_ADDRESS, abi=contract_abi)


def create_standard_token(name, symbol, decimals, total_supply):
    transaction = contract.functions.createStandardToken(
        name, symbol, decimals, total_supply
    ).build_transaction(
        {
            "from": ACCOUNT_ADDRESS,
            "value": 10,
            "gas": 900000,
            "gasPrice": web3.to_wei("10", "gwei"),
            "nonce": web3.eth.get_transaction_count(ACCOUNT_ADDRESS),
        }
    )

    signed_txn = web3.eth.account.sign_transaction(transaction, private_key=PRIVATE_KEY)
    tx_hash = web3.eth.send_raw_transaction(signed_txn.rawTransaction)
    return tx_hash.hex()


# Example usage
name = "yashStandard"
symbol = "sh"
decimals = 18
total_supply = Web3.to_wei(0.00000001, "ether")

# Run the code
# tx_hash = create_standard_token(name, symbol, decimals, total_supply)
# print("Transaction receipt:", tx_hash)
