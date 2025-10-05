# Token Creation Project - Local Setup Guide

This project consists of three main components:
- **Frontend UI**: Python Telegram Bot (`token-creation-ui-python-main`)
- **Backend API**: Django REST API (`token-creation-backend-django-main`)
- **Smart Contracts**: Ethereum contracts with Hardhat (`token-creation-eth-smart-contract-main`)

## Prerequisites

Before starting, ensure you have the following installed:

- **Python 3.8+** (for UI and Backend)
- **Node.js 16+** and **npm** (for Smart Contracts)
- **PostgreSQL** (for Django backend database)
- **Git**

## Quick Start

### 1. Smart Contracts Setup (First)

```bash
cd token-creation-eth-smart-contract-main
npm install
```

Create `.env` file:
```bash
# Copy and fill this template
PRIVATE_KEY=your_ethereum_private_key_here
```

Compile contracts:
```bash
npx hardhat compile
```

Deploy to testnet (optional):
```bash
npx hardhat run scripts/deploy.js --network sepolia
```

### 2. Backend API Setup (Django)

```bash
cd token-creation-backend-django-main
```

Create virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Create `.env` file in the root directory:
```bash
# Database Configuration
DB_ENGINE=django.db.backends.postgresql
DB_NAME=token_creation_db
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432

# Django Configuration
DJANGO_SECRET_KEY=your-super-secret-django-key-here

# Blockchain Configuration
WEB3_PROVIDER_ETH_URL=https://eth-sepolia.g.alchemy.com/v2/your_alchemy_key
SOLANA_PROVIDER_URL=https://api.devnet.solana.com
BSC_TESTNET_URL=https://data-seed-prebsc-1-s1.binance.org:8545/

# Contract Addresses (update after deployment)
STANDARD_ETH_CONTRACT=0x...
BASIC_ETH_CONTRACT=0x...
LIQUIDITY_ETH_CONTRACT=0x...

# Transaction URLs
BSC_TX_HASH_URL=https://testnet.bscscan.com/tx/
ETH_TX_HASH_URL=https://sepolia.etherscan.io/tx/

# Solana Configuration
SOLANA_TOKEN_ENDPOINT=https://api.devnet.solana.com
SOLSCAN_URL=https://solscan.io/tx/
SOLANAFM_URL=https://solana.fm/tx/

# Encryption
ENCRYPTION_KEY=your-32-character-encryption-key
```

Setup database:
```bash
# Create PostgreSQL database first
createdb token_creation_db

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

Start Django server:
```bash
python manage.py runserver
```

The backend will be available at `http://127.0.0.1:8000/`

### 3. Frontend UI Setup (Telegram Bot)

```bash
cd token-creation-ui-python-main
```

Create virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Create `.env` file (copy from `.env.example`):
```bash
# Telegram Bot Token (get from @BotFather)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Backend URL (should match Django server)
BASE_URL=http://127.0.0.1:8000/

# Web3 Provider URL
WEB3_PROVIDER_URL=https://mainnet.infura.io/v3/your_infura_key
```

Start the Telegram bot:
```bash
python main.py
```

## Detailed Setup Instructions

### Setting up Telegram Bot

1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Create a new bot with `/newbot`
3. Get your bot token and add it to the UI `.env` file
4. Set bot commands (optional):
   ```
   /start - Start the bot
   /help - Get help
   /create_token - Create a new token
   ```

### Database Setup (PostgreSQL)

Install PostgreSQL and create database:

```bash
# Windows (using chocolatey)
choco install postgresql

# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# macOS (using homebrew)
brew install postgresql
```

Create database:
```bash
sudo -u postgres psql
CREATE DATABASE token_creation_db;
CREATE USER your_db_user WITH PASSWORD 'your_db_password';
GRANT ALL PRIVILEGES ON DATABASE token_creation_db TO your_db_user;
\q
```

### Smart Contract Configuration

The project is configured for Sepolia testnet. To use different networks:

1. Update `hardhat.config.js` with your network settings
2. Update contract addresses in backend `.env` after deployment
3. Ensure you have testnet ETH for deployment

### Environment Variables Reference

#### Backend (.env)
- `DJANGO_SECRET_KEY`: Django secret key (generate with `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`)
- `DB_*`: Database connection settings
- `WEB3_PROVIDER_ETH_URL`: Ethereum RPC URL (Infura/Alchemy)
- `*_CONTRACT`: Deployed contract addresses
- `ENCRYPTION_KEY`: 32-character key for data encryption

#### Frontend (.env)
- `TELEGRAM_BOT_TOKEN`: Bot token from BotFather
- `BASE_URL`: Backend API URL
- `WEB3_PROVIDER_URL`: Web3 provider URL

#### Smart Contracts (.env)
- `PRIVATE_KEY`: Ethereum private key for deployment

## Running the Complete System

1. **Start Smart Contract Development** (optional for local testing):
   ```bash
   cd token-creation-eth-smart-contract-main
   npx hardhat node  # Local blockchain
   ```

2. **Start Backend API**:
   ```bash
   cd token-creation-backend-django-main
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   python manage.py runserver
   ```

3. **Start Telegram Bot**:
   ```bash
   cd token-creation-ui-python-main
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   python main.py
   ```

## Testing

- Backend API: Visit `http://127.0.0.1:8000/admin/` for Django admin
- Telegram Bot: Message your bot on Telegram
- Smart Contracts: Run `npx hardhat test` in the contracts directory

## Troubleshooting

### Common Issues

1. **Database Connection Error**: Ensure PostgreSQL is running and credentials are correct
2. **Telegram Bot Not Responding**: Check bot token and ensure bot is started
3. **Contract Deployment Fails**: Ensure you have testnet ETH and correct private key
4. **Import Errors**: Ensure all dependencies are installed in activated virtual environment

### Logs

- Django logs: Check `token-creation-backend-django-main/logs/logs.log`
- Telegram bot logs: Check console output
- Smart contract logs: Check Hardhat console output

## Production Deployment

For production deployment:

1. Set `DEBUG = False` in Django settings
2. Use production database (not SQLite)
3. Set up proper environment variables
4. Use process managers (PM2, systemd)
5. Set up reverse proxy (nginx)
6. Use mainnet for smart contracts

## Support

If you encounter issues:
1. Check the logs for error messages
2. Ensure all environment variables are set correctly
3. Verify all services are running
4. Check network connectivity for blockchain interactions
