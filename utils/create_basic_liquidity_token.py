from web3 import Web3
from eth_utils import to_checksum_address
import json

CONTRACT_ADDRESS = to_checksum_address("0x271619FAfdC118a5A51Dc5ddA7aD5b34DafD1b58")
PRIVATE_KEY = ""
ACCOUNT_ADDRESS = to_checksum_address("0xb7574BBb94B004f7B99bb12848Ab5785fDda7594")

web3 = Web3(Web3.HTTPProvider(settings.ZG_TESTNET_URL))

if not web3.is_connected():
    raise ValueError("Failed to connect to the BSC testnet")

contract_abi = json.loads(
    """[{"inputs":[{"internalType":"address","name":"_owner","type":"address"},{"internalType":"address","name":"_feeReceiver","type":"address"},{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"stateMutability":"nonpayable","type":"constructor"},{"inputs":[{"internalType":"address","name":"owner","type":"address"}],"name":"OwnableInvalidOwner","type":"error"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"OwnableUnauthorizedAccount","type":"error"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"previousOwner","type":"address"},{"indexed":true,"internalType":"address","name":"newOwner","type":"address"}],"name":"OwnershipTransferred","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"tokenAddress","type":"address"},{"indexed":true,"internalType":"address","name":"creator","type":"address"},{"indexed":false,"internalType":"string","name":"tokenType","type":"string"}],"name":"TokenCreated","type":"event"},{"inputs":[{"internalType":"string","name":"name_","type":"string"},{"internalType":"string","name":"symbol_","type":"string"},{"internalType":"uint256","name":"totalSupply_","type":"uint256"},{"internalType":"address","name":"router_","type":"address"},{"internalType":"uint256","name":"buyFee_","type":"uint256"},{"internalType":"uint256","name":"sellFee_","type":"uint256"},{"internalType":"address","name":"marketingWallet_","type":"address"}],"name":"createBasicToken","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"payable","type":"function"},{"inputs":[{"internalType":"string","name":"name_","type":"string"},{"internalType":"string","name":"symbol_","type":"string"},{"internalType":"uint256","name":"totalSupply_","type":"uint256"},{"internalType":"address","name":"router_","type":"address"},{"internalType":"address","name":"teamAddr_","type":"address"},{"internalType":"uint16","name":"reflFee_","type":"uint16"},{"internalType":"uint16","name":"liqFee_","type":"uint16"},{"internalType":"uint16","name":"teamFee_","type":"uint16"}],"name":"createLiquidityToken","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"payable","type":"function"},{"inputs":[],"name":"feeReceiver","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"getTokens","outputs":[{"internalType":"address[]","name":"","type":"address[]"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"owner","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"renounceOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[],"name":"serviceFee","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"_feeReceiver","type":"address"}],"name":"setFeeReceiver","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"name":"setServiceFee","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"","type":"uint256"}],"name":"tokens","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"newOwner","type":"address"}],"name":"transferOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"}]"""
)

contract = web3.eth.contract(address=CONTRACT_ADDRESS, abi=contract_abi)


def create_basic_token(
    name, symbol, total_supply, router, buy_fee, sell_fee, marketing_wallet
):
    # Prepare the transaction
    transaction = contract.functions.createBasicToken(
        name, symbol, total_supply, router, buy_fee, sell_fee, marketing_wallet
    ).build_transaction(
        {
            "from": ACCOUNT_ADDRESS,
            "value": 10,
            "gas": 4373820,
            "gasPrice": web3.to_wei("5", "gwei"),
            "nonce": web3.eth.get_transaction_count(ACCOUNT_ADDRESS),
        }
    )

    # Sign the transaction
    signed_txn = web3.eth.account.sign_transaction(transaction, private_key=PRIVATE_KEY)

    # Send the transaction
    tx_hash = web3.eth.send_raw_transaction(signed_txn.rawTransaction)
    return tx_hash.hex()


def create_liquidity_token(
    name,
    symbol,
    total_supply,
    router,
    team_addr,
    refl_fee,
    liq_fee,
    team_fee,
):

    # Prepare the transaction
    transaction = contract.functions.createLiquidityToken(
        name, symbol, total_supply, router, team_addr, refl_fee, liq_fee, team_fee
    ).build_transaction(
        {
            "from": ACCOUNT_ADDRESS,
            "value": 10,
            "gas": 5037382,
            "gasPrice": web3.to_wei("3", "gwei"),
            "nonce": web3.eth.get_transaction_count(ACCOUNT_ADDRESS),
        }
    )

    # Sign the transaction
    signed_txn = web3.eth.account.sign_transaction(transaction, private_key=PRIVATE_KEY)

    # Send the transaction
    tx_hash = web3.eth.send_raw_transaction(signed_txn.rawTransaction)
    return tx_hash.hex()


# Example usage for basic token
# basic_token_receipt = create_basic_token(
#     name="BasicToken",
#     symbol="BTK",
#     total_supply=Web3.to_wei(0.00001, "ether"),  # 1 million tokens
#     router="0x1b02dA8Cb0d097eB8D57A175b88c7D8b47997506",  # Replace with actual router address
#     buy_fee=5,  # Example fee
#     sell_fee=5,  # Example fee
#     marketing_wallet="0x5969Ad5Abb6D9f1A0336579AD094828d4c3D3140",  # Replace with actual address
# )
# print("Basic Token Transaction receipt:", basic_token_receipt)

# Example usage for liquidity token
# liquidity_token_receipt = create_liquidity_token(
#     name="LiquidityToken",
#     symbol="LTK",
#     total_supply=Web3.to_wei(1000000, "ether"),  # 1 million tokens
#     router=to_checksum_address(
#         "0x1b02dA8Cb0d097eB8D57A175b88c7D8b47997506"
#     ),  # Replace with actual router address
#     team_addr=to_checksum_address(
#         "0xD268E84663888D753d55EEFF91D182E547798608"
#     ),  # Replace with actual team address
#     refl_fee=5,  # Example fee
#     liq_fee=5,  # Example fee
#     team_fee=5,  # Example fee
# )
# print("Liquidity Token Transaction receipt:", liquidity_token_receipt)
