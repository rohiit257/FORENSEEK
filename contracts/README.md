# Deploy ForensicAnchor to Polygon Amoy

## Why `npx hardhat` failed (HHE22)

Hardhat must be installed **inside this folder** (`contracts/node_modules`). Running `npx hardhat` without a local install uses a global/cached binary, which Hardhat 2+ rejects.

Always use:

```powershell
cd C:\Users\User\Desktop\FORENSEEK\contracts
npm install
npm run compile
npm run deploy:amoy
```

Or: `npx hardhat ...` **after** `npm install` (so it resolves the local binary).

---

## Prerequisites

| Item | Details |
|------|---------|
| Node.js | v18+ |
| Wallet | MetaMask (or any EVM wallet) |
| Test MATIC | [Polygon Amoy Faucet](https://faucet.polygon.technology/) — select **Amoy** |
| Private key | Deployer account that holds Amoy MATIC |

---

## 1. Configure environment

Edit the repo root `.env` (copy from `.env.example` if needed):

```env
# 64-char hex private key — NEVER commit or share this
DEPLOYER_PRIVATE_KEY=0xYOUR_PRIVATE_KEY_WITHOUT_SPACES

POLYGON_AMOY_RPC_URL=https://rpc-amoy.polygon.technology

# Optional — for contract verification on Polygonscan
POLYGONSCAN_API_KEY=
```

**Get a private key (testnet only):**

1. MetaMask → account → ⋮ → **Account details** → **Show private key**
2. Prefix with `0x` in `.env`

**Fund the deployer address** with Amoy MATIC from the faucet (same address as that private key).

---

## 2. Install dependencies (required once)

```powershell
cd C:\Users\User\Desktop\FORENSEEK\contracts
npm install
```

You should see `node_modules/hardhat` after this.

---

## 3. Compile

```powershell
npm run compile
```

Expected: `Compiled 1 Solidity file successfully`.

---

## 4. Deploy

```powershell
npm run deploy:amoy
```

Expected output:

```
✅ ForensicAnchor deployed to: 0x...
   Network: Polygon Amoy (chainId 80002)
```

The script updates `frontend/.env.local` and root `.env` if they exist.

---

## 5. Wire up the frontend

In `frontend/.env.local`:

```env
NEXT_PUBLIC_ANCHOR_CONTRACT_ADDRESS=0xYOUR_DEPLOYED_ADDRESS
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=your_id_from_cloud.walletconnect.com
```

Restart Next.js:

```powershell
cd C:\Users\User\Desktop\FORENSEEK\frontend
npm run dev
```

In the app: connect wallet → switch network to **Polygon Amoy** → open a completed report → **Anchor to Blockchain**.

---

## 6. Verify on explorer (optional)

Open [Amoy Polygonscan](https://amoy.polygonscan.com/) and search your contract address.

To verify source (needs `POLYGONSCAN_API_KEY`):

```powershell
npx hardhat verify --network polygonAmoy DEPLOYED_ADDRESS
```

---

## Troubleshooting

| Error | Fix |
|-------|-----|
| **HHE22** non-local Hardhat | Run `npm install` in `contracts/` first |
| **insufficient funds** | Faucet more Amoy MATIC to deployer address |
| **invalid private key** | Key must be `0x` + 64 hex chars |
| **nonce too low** | Reset account in MetaMask or wait for pending txs |
| Anchor button fails | Wallet on Amoy (80002); contract address in `.env.local` |

---

## Network reference

- **Chain:** Polygon Amoy Testnet  
- **Chain ID:** `80002`  
- **RPC:** `https://rpc-amoy.polygon.technology`  
- **Contract:** `ForensicAnchor.sol` — `anchorReport(bytes32 reportHash, string jobId)`
