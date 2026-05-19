"""Tests for property scorer."""
from fangtan.scoring.scorer import PropertyScorer


def test_perfect_score():
    scorer = PropertyScorer()
    result = scorer.score(
        location_score=100, school_score=100, transport_score=100,
        amenity_score=100, condition_score=100, value_score=100,
    )
    assert result["score"] == 100.0
    assert result["grade"] == "A+"


def test_minimum_score():
    scorer = PropertyScorer()
    result = scorer.score(
        location_score=0, school_score=0, transport_score=0,
        amenity_score=0, condition_score=0, value_score=0,
    )
    assert result["score"] == 0.0
    assert result["grade"] == "D"


def test_clamping():
    scorer = PropertyScorer()
    result = scorer.score(location_score=150, school_score=50, transport_score=50,
                          amenity_score=50, condition_score=50, value_score=50)
    assert result["score"] <= 100.0
