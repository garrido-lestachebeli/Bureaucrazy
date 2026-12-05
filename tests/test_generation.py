import random

from app.services.applicants import choose_band, draw_case
from app.services.generation import (
    AGE_OPTIONS,
    MATH_CODES,
    ODD_CODES,
    SIMPLE_CODES,
    build_starting_requirements,
    codes_for_day,
    plan_daily_additions,
)


def catalog():
    return {
        "organizations": [
            {"organization_id": index, "name": f"Office {index}"} for index in range(1, 5)
        ],
        "roles": [{"role_id": index, "title": f"Role {index}"} for index in range(1, 5)],
        "certifications": [
            {"certification_id": 1, "name": "Notary"},
            {"certification_id": 2, "name": "Forklift"},
        ],
        "assets": [
            {"asset_type_id": 1, "name": "Rubber Stamp"},
            {"asset_type_id": 2, "name": "Desk Lamp"},
        ],
    }


def person(person_id, age):
    return {
        "person_id": person_id,
        "full_name": f"Person {person_id}",
        "age": age,
        "certification_ids": set(),
        "assets": {},
        "employment": [],
    }


def test_each_agency_and_position_starts_with_one_rule():
    specs = build_starting_requirements(catalog(), random.Random(2))
    assert len(specs) == 8
    org_ids = sorted(spec["organization_id"] for spec in specs if spec["organization_id"])
    role_ids = sorted(spec["role_id"] for spec in specs if spec["role_id"])
    assert org_ids == [1, 2, 3, 4]
    assert role_ids == [1, 2, 3, 4]
    for spec in specs:
        assert (spec["organization_id"] is None) ^ (spec["role_id"] is None)
        if spec["code"] == "min_age":
            assert spec["minimum_value"] in AGE_OPTIONS
            assert spec["asset_type_id"] is None
            assert spec["certification_id"] is None
            assert spec["history_organization_id"] is None
        elif spec["code"] == "min_ownership":
            assert spec["minimum_value"] in (1, 2, 3)
            assert spec["asset_type_id"] in (1, 2)
            assert spec["certification_id"] is None
        elif spec["code"] == "has_certification":
            assert spec["certification_id"] in (1, 2)
            assert spec["minimum_value"] is None
            assert spec["asset_type_id"] is None
        elif spec["code"] == "prior_agency":
            assert spec["history_organization_id"] in (1, 2, 3, 4)
            assert spec["minimum_value"] is None
        elif spec["code"] == "min_experience":
            assert spec["minimum_value"] in (1, 2, 3, 4, 5)
            assert spec["certification_id"] is None
        elif spec["code"] == "age_requires_certification":
            assert spec["minimum_value"] in AGE_OPTIONS
            assert spec["certification_id"] in (1, 2)
            assert spec["asset_type_id"] is None
        elif spec["code"] == "age_requires_asset":
            assert spec["minimum_value"] in AGE_OPTIONS
            assert spec["asset_type_id"] in (1, 2)
            assert spec["certification_id"] is None
        elif spec["code"] == "age_requires_prior_agency":
            assert spec["minimum_value"] in AGE_OPTIONS
            assert spec["history_organization_id"] in (1, 2, 3, 4)
        elif spec["code"] == "owns_requires_certification":
            assert spec["asset_type_id"] in (1, 2)
            assert spec["certification_id"] in (1, 2)
            assert spec["minimum_value"] is None
        elif spec["code"] == "owns_requires_experience":
            assert spec["asset_type_id"] in (1, 2)
            assert spec["minimum_value"] in (1, 2, 3, 4, 5)
        elif spec["code"] == "owns_requires_prior_agency":
            assert spec["asset_type_id"] in (1, 2)
            assert spec["history_organization_id"] in (1, 2, 3, 4)
        elif spec["code"] == "experience_requires_certification":
            assert spec["minimum_value"] in (1, 2, 3, 4, 5)
            assert spec["certification_id"] in (1, 2)
        else:
            raise AssertionError(spec["code"])


def test_a_new_day_adds_one_agency_rule_and_one_position_rule():
    existing = build_starting_requirements(catalog(), random.Random(4))
    added = plan_daily_additions(existing, catalog(), random.Random(5))
    assert len(added) == 2
    assert sum(spec["organization_id"] is not None for spec in added) == 1
    assert sum(spec["role_id"] is not None for spec in added) == 1
    existing_keys = {
        (
            spec["code"],
            spec["organization_id"],
            spec["role_id"],
            spec["asset_type_id"],
            spec["certification_id"],
            spec["history_organization_id"],
        )
        for spec in existing
    }
    for spec in added:
        key = (
            spec["code"],
            spec["organization_id"],
            spec["role_id"],
            spec["asset_type_id"],
            spec["certification_id"],
            spec["history_organization_id"],
        )
        assert key not in existing_keys


def test_later_days_post_stranger_rules():
    assert "exact_name" not in codes_for_day(1)
    assert "name_vowel_count" not in codes_for_day(2)
    assert "exact_name" in codes_for_day(2)
    assert "name_vowel_count" in codes_for_day(4)
    world = catalog()
    world["people"] = [{"full_name": "Marisol Vega"}]
    existing = build_starting_requirements(world, random.Random(1))
    added = plan_daily_additions(existing, world, random.Random(2), day=6)
    assert all(spec["code"] not in SIMPLE_CODES for spec in added)
    assert all(spec["code"] in ODD_CODES + MATH_CODES for spec in added)
    assert all(spec["alternate"]["code"] != spec["code"] for spec in added)


def test_draw_weights_prefer_qualified_applicants():
    counts = {"qualified": 0, "nearly": 0, "not_close": 0}
    rng = random.Random(0)
    for _ in range(2000):
        counts[choose_band(60, 30, 10, rng)] += 1
    assert counts["qualified"] > counts["nearly"] > counts["not_close"]


def test_a_zero_weight_band_is_not_drawn():
    rng = random.Random(1)
    assert {choose_band(1, 0, 0, rng) for _ in range(20)} == {"qualified"}


def test_empty_band_keeps_the_applicants_real_band():
    people = [person(1, 19), person(2, 45)]
    requirements = [{"code": "min_age", "minimum_value": 30}]
    pairs = [(1, 1, requirements)]
    drawn = draw_case(
        people,
        pairs,
        {"qualified": 0, "nearly": 0, "not_close": 100},
        random.Random(3),
    )
    assert drawn["person"]["person_id"] == 1
    assert drawn["selection_band"] == "nearly"

    qualified_draw = draw_case(
        people,
        pairs,
        {"qualified": 100, "nearly": 0, "not_close": 0},
        random.Random(3),
    )
    assert qualified_draw["person"]["person_id"] == 2
    assert qualified_draw["selection_band"] == "qualified"


def test_request_sentence_uses_the_and_an_article():
    from app.services.gameplay import request_sentence

    assert (
        request_sentence("Bureau of Parking", "Archivist")
        == "I want to work for The Bureau of Parking as an Archivist."
    )
    assert (
        request_sentence("Office of Lost Staplers", "Clerk")
        == "I want to work for The Office of Lost Staplers as a Clerk."
    )
