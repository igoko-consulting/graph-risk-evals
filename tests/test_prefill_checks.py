import pytest

from evidence_chains import sentence
from prefill_checks import check_sufficient, check_true

EXAMPLE = ("Transaction 111, step 36, ranked 5 of 90 by Arm B. It has 2 incoming and 0 outgoing same-step links, "
           "and 6 transactions within two hops. Strongest link: it receives from 222, ranked 400 in its step by "
           "Arm A's model (score 0.40). Next: 222 receives from 333, in the top 90 of its step by Arm A's model "
           "(score 0.97).")


def test_made_up_example_is_true_and_sufficient():
    chain = {"node_id": 111, "step": 36, "rank_b": 5, "in_degree": 2, "out_degree": 0, "two_hop_size": 6,
             "hop1": {"direction": "in", "neighbour": 222, "in_stage_one_top_k": False, "stage_one_rank": 400,
                      "stage_one_score": 0.40},
             "hop2": {"direction": "in", "neighbour": 333, "in_stage_one_top_k": True, "stage_one_rank": 12,
                      "stage_one_score": 0.97}}
    assert sentence(chain, 90) == EXAMPLE
    assert check_true(EXAMPLE) == "y"
    assert check_sufficient(EXAMPLE) == "y"


@pytest.mark.parametrize("chain", [
    EXAMPLE.replace("receives from 222", "pays 222"),
    EXAMPLE.replace("and 6 transactions", "and 1 transactions"),
    EXAMPLE.replace("(score 0.97)", "(score 0.30)"),
    EXAMPLE.replace("in the top 90 of its step", "ranked 50 in its step").replace("(score 0.97)", "(score 0.10)"),
    EXAMPLE + " 333 is a known bad actor.",
], ids=["direction without a link", "two-hop below links", "top k scores below ranked", "ranks out of order",
        "claims known bad"])
def test_each_contradiction_scores_true_n(chain):
    assert check_true(chain) == "n"


def test_no_hop_in_the_top_k_scores_sufficient_n():
    assert check_sufficient(EXAMPLE.replace("in the top 90 of its step", "ranked 95 in its step")) == "n"
