#!/usr/bin/env python3
"""Book.publication_info.place_id（B-P01/B-P02）、Work.subject_place_ids（W-P01）正反例。直接跑：python3 test_place_refs.py"""
from __future__ import annotations
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import check_v2 as cv  # noqa: E402


class Reg:
    def __init__(self, recs):
        self.rec = recs
        self.sub = {k: v.get("subtype") for k, v in recs.items()}


REG = Reg({"P_OK": {"subtype": "place"}, "P_TOMB": {"subtype": "place", "merged_into": "P_OK"},
           "H1": {"subtype": "people"}})


def run() -> None:
    E, W = cv.es.ERROR, cv.es.WARN
    b = lambda pid: sorted((c, lv) for c, lv, _f, _d in cv.check_place_refs("Book", {"publication_info": {"place_id": pid}}, REG))
    w = lambda ids: sorted((c, lv) for c, lv, _f, _d in cv.check_place_refs("Work", {"subject_place_ids": ids}, REG))
    assert b("P_OK") == []
    assert b("NOPE") == [("B-P01", E)]
    assert b("H1") == [("B-P01", E)]
    assert b("P_TOMB") == [("B-P02", W)]
    assert cv.check_place_refs("Book", {"publication_info": {"place": "杭州"}}, REG) == []
    assert w(["P_OK"]) == []
    assert w(["P_OK", "P_OK"]) == [("W-P01", E)]
    assert w(["NOPE"]) == [("W-P01", E)]
    assert w(["P_TOMB"]) == [("W-P01", W)]
    assert cv.check_place_refs("Collection", {"subject_place_ids": ["NOPE"]}, REG) == []
    print("OK：B-P01/B-P02/W-P01 正反例")


def test_place_refs():
    run()


if __name__ == "__main__":
    run()
