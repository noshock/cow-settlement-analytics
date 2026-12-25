# Findings

## 1. Multiple settlements per block
On average there are ~1.85 settlements per block that contains one.
Several winning solvers settle in the same block, which fits
CoW Protocol's combinatorial auctions (one auction, multiple winners).

## 2. Settlements with zero trades are maintenance batches
**What the data-quality check showed:** 4 settlements had no Trade events.
On the full ~43-hour data set there are 7, consistent with one every ~6 hours.

**First guess (wrong):** a partial load from an interrupted run.
The block numbers did not match that run, so I ruled it out.

**What the data showed instead:**
- All 4 came from the same address: 0x423cec87f19f0778f549846e0801ee267a917935
- They happen every ~1,787 blocks (about every 6 hours)
- On Etherscan, that address is a Safe that executes through a module
  (`ExecutionFromModuleSuccess`), not a normal solver

**What these transactions do:**
- Call `setPreSignature` (selector 0xec6cb13f) on the settlement contract
  many times, pre-signing sell orders owned by the settlement contract itself
- Transfer WETH out of the settlement contract (selector 0xa9059cbb)

**How I handle them:** I label settlements with zero trades as
`maintenance` and exclude them from solver statistics, so this address
does not appear as a solver. Dune's CoW Protocol model excludes them
the same way (`num_trades > 0`).

## 3. `fee_amount` is always 0
CoW no longer charges fees through this field, so the Trade
event's `fee_amount` is 0. Fees are reflected in the execution price.

## 4. Almost every batch settles a single trade
Top solvers average 1.00–1.17 trades per batch. One solver
(0x4940…1862) won 24.5% of batches; the top two won ~38.0%.

## 5. 99.7% of batches call outside contracts
Only 44 of 17,445 user batches (0.3%) had no external calls; the average
is 3.09 external calls per batch. Caveat: external calls include
non-swap calls (e.g. WETH unwraps), so this is an upper bound on AMM usage.