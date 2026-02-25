# Heiwa Node Contracts

This directory contains the portable-node contract declarations used by Devon's workstation and Heiwa Cloud HQ.

## Files

- `heiwa_node_repo_contract_v1.json`: portable node role, boundaries, and Cloud HQ integration expectations

## Boundary Rules

- Local secrets stay local
- Cloud HQ must not assume Devon-workstation-specific paths
- `heiwa-node` is optional on Devon's MacBook (native ops/development remain first-class)
