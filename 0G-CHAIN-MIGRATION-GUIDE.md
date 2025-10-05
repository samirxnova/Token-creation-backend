# Migration Guide: From Ethereum/BSC to 0G Chain

This guide helps you migrate your existing token creation bot from Ethereum/BSC networks to 0G Chain.

## 🔄 Migration Overview

### What Changes
- **RPC Endpoints**: Switch from Ethereum/BSC to 0G Chain RPCs
- **Chain ID**: Update to 16600 (Newton) or 16601 (Galileo)
- **Native Token**: Change from ETH/BNB to A0GI
- **Explorer URLs**: Update to 0G Chain explorers
- **Faucet Integration**: Use 0G faucet for testnet tokens

### What Stays the Same
- **Smart Contract Code**: EVM-compatible, no changes needed
- **Web3 Integration**: Same Web3.py/ethers.js libraries
- **Django Backend**: Core logic remains unchanged
- **Telegram Bot**: User interface stays the same

## 📋 Step-by-Step Migration

### 1. Update Smart Contract Configuration

#### Before (Ethereum/BSC):
```javascript
// hardhat.config.js
networks: {
  sepolia: {
    url: "https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY",
    chainId: 11155111,
    accounts: [PRIVATE_KEY]
  },
  bscTestnet: {
    url: "https://data-seed-prebsc-1-s1.binance.org:8545/",
    chainId: 97,
    accounts: [PRIVATE_KEY]
  }
}
```

#### After (0G Chain):
```javascript
// hardhat.config.js
networks: {
  "0g-newton-testnet": {
    url: "https://evmrpc-testnet.0g.ai",
    chainId: 16602,
    accounts: [PRIVATE_KEY],
    gas: 8000000,
    gasPrice: 20000000000
  }
}
```

### 2. Update Backend Environment Variables

#### Before:
```bash
WEB3_PROVIDER_ETH_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY
BSC_TESTNET_URL=https://data-seed-prebsc-1-s1.binance.org:8545/
ETH_TX_HASH_URL=https://sepolia.etherscan.io/tx/
BSC_TX_HASH_URL=https://testnet.bscscan.com/tx/
```

#### After:
```bash
WEB3_PROVIDER_0G_NEWTON=https://evmrpc-testnet.0g.ai
NEWTON_TX_HASH_URL=https://chainscan-newton.0g.ai/tx/
OG_CHAIN_ID=16602
OG_NATIVE_TOKEN=A0GI
```

### 3. Update Contract Addresses

After deploying to 0G Chain, update your contract addresses:

```bash
# Old contracts (Ethereum/BSC)
STANDARD_ETH_CONTRACT=0x...
BASIC_ETH_CONTRACT=0x...

# New contracts (0G Chain)
STANDARD_0G_CONTRACT=0x...
BASIC_0G_CONTRACT=0x...
```

### 4. Update Frontend Configuration

#### Before:
```bash
WEB3_PROVIDER_URL=https://mainnet.infura.io/v3/your_infura_key
```

#### After:
```bash
WEB3_PROVIDER_URL=https://evmrpc-testnet.0g.ai
OG_CHAIN_ID=16602
OG_EXPLORER_URL=https://chainscan-newton.0g.ai
```

## 🔧 Code Changes Required

### 1. Update Web3 Provider Initialization

#### Before:
```python
# utils/web3_provider.py
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY"))
```

#### After:
```python
# utils/0g_chain_provider.py
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("https://evmrpc-testnet.0g.ai"))
```

### 2. Update Chain-Specific Logic

#### Before:
```python
def get_explorer_url(tx_hash, chain="ethereum"):
    if chain == "ethereum":
        return f"https://sepolia.etherscan.io/tx/{tx_hash}"
    elif chain == "bsc":
        return f"https://testnet.bscscan.com/tx/{tx_hash}"
```

#### After:
```python
def get_explorer_url(tx_hash, chain="0g"):
    if chain == "0g":
        return f"https://chainscan-galileo.0g.ai/tx/{tx_hash}"
    # Keep old chains for backward compatibility
    elif chain == "ethereum":
        return f"https://sepolia.etherscan.io/tx/{tx_hash}"
```

### 3. Update Gas Estimation

#### Before:
```python
# Ethereum gas estimation
gas_price = w3.eth.gas_price
gas_limit = w3.eth.estimate_gas(transaction)
```

#### After:
```python
# 0G Chain optimized gas estimation
gas_price = w3.eth.gas_price  # 0G Chain handles this efficiently
gas_limit = min(w3.eth.estimate_gas(transaction), 8000000)  # 0G Chain limit
```

### 4. Update Token Balance Checks

#### Before:
```python
def check_eth_balance(address):
    balance = w3.eth.get_balance(address)
    return w3.from_wei(balance, 'ether')  # Returns ETH
```

#### After:
```python
def check_0g_balance(address):
    balance = w3.eth.get_balance(address)
    return w3.from_wei(balance, 'ether')  # Returns A0GI
```

## 🚀 Deployment Migration

### 1. Deploy Contracts to 0G Chain

```bash
# Compile contracts (same as before)
npx hardhat compile

# Deploy to 0G Chain instead of Ethereum/BSC
npx hardhat run scripts/deploy-0g.js --network 0g-newton-testnet
```

### 2. Update Database Configuration

```sql
-- Update existing records to point to 0G Chain
UPDATE token_contracts 
SET chain_id = 16602, 
    network_name = '0g-galileo-testnet',
    explorer_url = 'https://chainscan-galileo.0g.ai'
WHERE chain_id IN (1, 56, 11155111, 97);  -- Ethereum/BSC chain IDs
```

### 3. Migrate User Wallets

Users will need to:
1. Add 0G Chain network to their wallets
2. Get A0GI tokens from the faucet
3. Import their existing private keys (same keys work on 0G Chain)

## 🧪 Testing Migration

### 1. Test Contract Deployment

```bash
# Test deployment on 0G Chain
npx hardhat run scripts/deploy-0g.js --network 0g-galileo-testnet

# Verify contracts work
npx hardhat test --network 0g-galileo-testnet
```

### 2. Test Backend Integration

```python
# Test 0G Chain connectivity
from utils.0g_chain_provider import get_0g_web3

w3 = get_0g_web3()
print(f"Connected to 0G Chain: {w3.is_connected()}")
print(f"Chain ID: {w3.eth.chain_id}")
print(f"Latest block: {w3.eth.block_number}")
```

### 3. Test Token Creation Flow

1. Start the migrated services
2. Create a test token through Telegram bot
3. Verify transaction on 0G Chain explorer
4. Check token appears correctly

## 🔄 Rollback Plan

If migration issues occur:

### 1. Quick Rollback
```bash
# Switch back to original configuration
cp hardhat.config.js.backup hardhat.config.js
cp .env.backup .env

# Restart services with old configuration
```

### 2. Database Rollback
```sql
-- Restore original chain configurations
UPDATE token_contracts 
SET chain_id = 16602,  -- Sepolia
    network_name = 'sepolia',
    explorer_url = 'https://sepolia.etherscan.io'
WHERE chain_id = 16600;
```

## 📊 Migration Checklist

### Pre-Migration
- [ ] Backup all configuration files
- [ ] Export database schema and data
- [ ] Document current contract addresses
- [ ] Test 0G Chain connectivity
- [ ] Get A0GI tokens from faucet

### During Migration
- [ ] Update hardhat configuration
- [ ] Deploy contracts to 0G Chain
- [ ] Update environment variables
- [ ] Update database configurations
- [ ] Test all endpoints

### Post-Migration
- [ ] Verify contract deployments
- [ ] Test token creation flow
- [ ] Update documentation
- [ ] Monitor for issues
- [ ] Notify users of new network

## 🆘 Common Migration Issues

### Issue 1: RPC Connection Failures
**Problem**: Cannot connect to 0G Chain RPC
**Solution**: 
```bash
# Test RPC connectivity
curl -X POST https://evmrpc-testnet.0g.ai \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'
```

### Issue 2: Insufficient A0GI for Gas
**Problem**: Transactions fail due to insufficient gas tokens
**Solution**:
```python
# Integrate faucet requests
from utils.0g_faucet_integration import request_0g_faucet_tokens

result = request_0g_faucet_tokens(wallet_address)
if result["success"]:
    print("Faucet tokens requested successfully")
```

### Issue 3: Contract Verification Fails
**Problem**: Cannot verify contracts on 0G Chain explorer
**Solution**:
```bash
# Use 0G Chain specific verification
npx hardhat verify --network 0g-newton-testnet CONTRACT_ADDRESS "Constructor" "Args"
```

### Issue 4: Gas Estimation Too High
**Problem**: Gas estimates exceed 0G Chain limits
**Solution**:
```javascript
// Optimize gas usage
const gasLimit = Math.min(
  await contract.estimateGas.deploy(),
  8000000  // 0G Chain limit
);
```

## 🎯 Performance Improvements on 0G Chain

After migration, you'll benefit from:

1. **Higher TPS**: 11,000+ transactions per second
2. **Lower Gas Costs**: Optimized for AI workloads
3. **AI Integration**: Built-in AI services
4. **Better Scalability**: Parallel consensus networks
5. **Enhanced Storage**: Decentralized AI storage

## 📚 Additional Resources

- **0G Chain Documentation**: https://docs.0g.ai/
- **Migration Support**: https://discord.com/invite/0G
- **Contract Examples**: https://github.com/0gfoundation/0g-deployment-scripts
- **RPC Endpoints**: https://chainlist.org/chain/16600

---

**Migration complete! Your token creation bot is now running on 0G Chain! 🚀**
