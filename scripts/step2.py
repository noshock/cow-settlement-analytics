from web3 import Web3

events = {
    "Trade": "Trade(address,address,address,uint256,uint256,uint256,bytes)",
    "Settlement": "Settlement(address)",
    "Interaction": "Interaction(address,uint256,bytes4)",
}

for name, sig in events.items():
    print(name, Web3.keccak(text=sig).hex())