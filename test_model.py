from helium_cost_model import implied_output_share, turn_cost

# A 40% output cut worth 20-30% total implies output was 50-75% of the bill.
assert implied_output_share(0.20) == 0.50
assert abs(implied_output_share(0.30) - 0.75) < 1e-9
# 100k in / 10k out at $1.50/$7.50 per million.
assert abs(turn_cost(100_000, 20_000) - 0.30) < 1e-9
# Output-heavy turns save more from the cut than lookup turns.
def saving(i, o):
    return 1 - turn_cost(i, o * 0.6) / turn_cost(i, o)
assert saving(50_000, 50_000) > saving(20_000, 2_000)
# Arena: $1.25 is about 52% of $2.42, and 17% under Hydrogen implies ~$1.51.
assert abs(1.25 / 2.42 - 0.517) < 0.001
assert abs(1.25 / 0.83 - 1.51) < 0.01
print("all checks passed")
