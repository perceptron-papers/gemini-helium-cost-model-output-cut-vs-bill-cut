"""Recompute Google's Gemini Helium cost claims from its listed rates.

Facts from Google's Dec 18, 2026 launch post
(https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/):
$1.50 per 1M input tokens, $7.50 per 1M output tokens, 1M context;
over 40% fewer output tokens than Hydrogen at default thinking while
matching its top intelligence score; 20-30% lower estimated cost at
medium thinking in internal live coding tests; Arena Agent Index median
$1.25 per task vs $2.42 for larger models, 17% lower median cost and
43% less median time than Hydrogen at xhigh; a demo swarm of 25 parallel
Helium testers. No Google account was used and no model was called;
turn shapes below are stated assumptions, rates are listed, not measured.
"""
import json

INPUT_PER_M = 1.50
OUTPUT_PER_M = 7.50
OUTPUT_CUT = 0.40  # "over 40% fewer"; 40% is the floor Google states


def turn_cost(input_tokens, output_tokens):
    return (input_tokens * INPUT_PER_M + output_tokens * OUTPUT_PER_M) / 1e6


def implied_output_share(total_cost_cut, output_cut=OUTPUT_CUT):
    """If cutting output tokens by output_cut cuts total cost by
    total_cost_cut (input unchanged), output must have been this share
    of the original bill."""
    return total_cost_cut / output_cut


def main():
    out = {}
    # What Google's two claims imply about a coding turn's bill.
    out["implied_output_share_of_bill_pct"] = {
        f"total_cut_{int(c*100)}pct": round(100 * implied_output_share(c), 1)
        for c in (0.20, 0.25, 0.30)}
    # Defined subagent turns, before and after a 40% output cut.
    turns = {
        "lookup_20k_in_2k_out": (20_000, 2_000),
        "scoped_edit_100k_in_20k_out": (100_000, 20_000),
        "deep_task_500k_in_50k_out": (500_000, 50_000),
        "output_heavy_50k_in_50k_out": (50_000, 50_000),
    }
    out["defined_turns"] = {}
    for name, (inp, outp) in turns.items():
        before = turn_cost(inp, outp)
        after = turn_cost(inp, outp * (1 - OUTPUT_CUT))
        out["defined_turns"][name] = {
            "before_usd": round(before, 4), "after_40pct_output_cut_usd": round(after, 4),
            "saving_pct": round(100 * (1 - after / before), 1),
            "output_share_pct": round(100 * (outp * OUTPUT_PER_M)
                                      / (inp * INPUT_PER_M + outp * OUTPUT_PER_M), 1),
        }
    # Google's own demo shape: 25 parallel Helium testers, scoped-edit turns.
    one = turn_cost(100_000, 20_000)
    out["swarm_25_testers_scoped_edit"] = {
        "per_tester_usd": round(one, 4), "fleet_usd": round(25 * one, 2),
        "fleet_after_output_cut_usd": round(25 * turn_cost(100_000, 12_000), 2),
        "hundred_swarms_usd": round(100 * 25 * one, 2),
    }
    # Arena median arithmetic from the launch post.
    out["arena_median_check"] = {
        "helium_usd": 1.25, "larger_models_usd": 2.42,
        "helium_share_of_larger_pct": round(100 * 1.25 / 2.42, 1),
        "implied_hydrogen_median_usd": round(1.25 / (1 - 0.17), 2),
    }
    # Full-context ceiling: one 1M-token window, all input vs half output.
    out["full_window"] = {
        "1m_input_usd": turn_cost(1_000_000, 0),
        "500k_in_500k_out_usd": turn_cost(500_000, 500_000),
    }
    print(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    main()
