import { ethers } from "hardhat";
import * as fs from "fs";
import * as path from "path";

async function main() {
  const ForensicAnchor = await ethers.getContractFactory("ForensicAnchor");
  const contract = await ForensicAnchor.deploy();
  await contract.waitForDeployment();
  const address = await contract.getAddress();
  console.log("\n✅ ForensicAnchor deployed to:", address);
  console.log("   Network: Polygon Amoy (chainId 80002)\n");

  const envLine = `NEXT_PUBLIC_ANCHOR_CONTRACT_ADDRESS=${address}`;
  const frontendEnv = path.join(__dirname, "../../frontend/.env.local");
  const rootEnv = path.join(__dirname, "../../.env");

  for (const envPath of [frontendEnv, rootEnv]) {
    if (!fs.existsSync(envPath)) continue;
    let content = fs.readFileSync(envPath, "utf8");
    if (/NEXT_PUBLIC_ANCHOR_CONTRACT_ADDRESS=/.test(content)) {
      content = content.replace(
        /NEXT_PUBLIC_ANCHOR_CONTRACT_ADDRESS=.*/,
        envLine
      );
    } else {
      content += `\n${envLine}\n`;
    }
    fs.writeFileSync(envPath, content);
    console.log("   Updated:", envPath);
  }

  console.log("\nIf .env.local was not updated automatically, add:\n");
  console.log(`   ${envLine}\n`);
  console.log("Then restart the Next.js dev server.\n");
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
