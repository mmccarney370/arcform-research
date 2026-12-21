# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""A toy ledger with two fixed defects, used to demonstrate breakage-matrix.

TOY-1 (fixed): a transfer larger than the sender's balance was accepted and
left a negative balance, which created money.
TOY-2 (fixed): a transfer to oneself credited the amount without debiting it
first, which doubled the amount.
"""


def transfer(balances, sender, recipient, amount):
    """Return a new balance map with `amount` moved from sender to recipient."""
    if amount <= 0:
        raise ValueError("amount must be positive")
    # TOY-1 fix: refuse an overspend.
    if balances.get(sender, 0) < amount:
        raise ValueError("insufficient funds")
    out = dict(balances)
    # TOY-2 fix: a transfer to oneself changes nothing.
    if sender == recipient:
        return out
    out[sender] = out[sender] - amount
    out[recipient] = out.get(recipient, 0) + amount
    return out


def total(balances):
    return sum(balances.values())
