from datetime import date

from app.services.qualification import (
    band_for_failure_count,
    evaluate_all,
    evaluate_requirement,
    years_experience,
)


def person(**overrides):
    profile = {
        "person_id": 1,
        "full_name": "Test Applicant",
        "age": 30,
        "certification_ids": set(),
        "assets": {},
        "employment": [],
    }
    profile.update(overrides)
    return profile


def test_min_age_experience_license_ownership_and_prior_agency():
    today = date(2026, 11, 5)
    profile = person(
        age=24,
        certification_ids={3},
        assets={2: 1},
        employment=[
            {
                "organization_id": 8,
                "start_date": date(2024, 1, 1),
                "end_date": None,
            }
        ],
    )
    age = {
        "code": "min_age",
        "minimum_value": 21,
        "asset_name": None,
        "certification_name": None,
        "history_organization_name": None,
    }
    license_rule = {
        "code": "has_certification",
        "certification_id": 3,
        "certification_name": "First Aid",
        "minimum_value": None,
        "asset_name": None,
        "history_organization_name": None,
    }
    missing_license = {**license_rule, "certification_id": 9, "certification_name": "Notary"}
    ownership = {
        "code": "min_ownership",
        "asset_type_id": 2,
        "minimum_value": 2,
        "asset_name": "Filing Cabinet",
        "certification_name": None,
        "history_organization_name": None,
    }
    prior = {
        "code": "prior_agency",
        "history_organization_id": 8,
        "history_organization_name": "Office of Hallway Passes",
        "minimum_value": None,
        "asset_name": None,
        "certification_name": None,
    }
    experience = {
        "code": "min_experience",
        "minimum_value": 2,
        "asset_name": None,
        "certification_name": None,
        "history_organization_name": None,
    }

    assert evaluate_requirement(age, profile, today)[0] is True
    assert evaluate_requirement({**age, "minimum_value": 40}, profile, today)[0] is False
    assert evaluate_requirement(license_rule, profile, today)[0] is True
    assert evaluate_requirement(missing_license, profile, today)[0] is False
    assert evaluate_requirement(ownership, profile, today)[0] is False
    assert evaluate_requirement(prior, profile, today)[0] is True
    assert evaluate_requirement(
        {**prior, "history_organization_id": 1}, profile, today
    )[0] is False
    assert evaluate_requirement(experience, profile, today)[0] is True


def test_open_job_counts_through_the_given_day():
    jobs = [{"start_date": date(2020, 1, 1), "end_date": None}]
    assert years_experience(jobs, date(2022, 1, 1)) == (date(2022, 1, 1) - date(2020, 1, 1)).days / 365


def test_missing_asset_counts_as_zero():
    profile = person()
    passed, label = evaluate_requirement(
        {
            "code": "min_ownership",
            "asset_type_id": 4,
            "minimum_value": 1,
            "asset_name": "Desk Lamp",
        },
        profile,
        date(2026, 11, 5),
    )
    assert passed is False
    assert "Desk Lamp" in label


def test_every_rule_must_pass():
    profile = person(age=40, certification_ids={1})
    requirements = [
        {"code": "min_age", "minimum_value": 21},
        {
            "code": "has_certification",
            "certification_id": 2,
            "certification_name": "Forklift",
        },
    ]
    qualified, failed = evaluate_all(requirements, profile, today=date(2026, 11, 5))
    assert qualified is False
    assert failed == ["Hold a Forklift license"]


def test_an_age_rule_can_require_a_license():
    today = date(2026, 11, 5)
    rule = {
        "code": "age_requires_certification",
        "minimum_value": 40,
        "certification_id": 2,
        "certification_name": "Forklift",
    }
    young = person(age=30)
    old = person(age=52)
    licensed = person(age=52, certification_ids={2})
    assert evaluate_requirement(rule, young, today)[0] is True
    assert evaluate_requirement(rule, old, today)[0] is False
    assert evaluate_requirement(rule, licensed, today)[0] is True
    assert "Forklift" in evaluate_requirement(rule, old, today)[1]


def test_owning_an_asset_can_require_experience_or_a_license():
    today = date(2026, 11, 5)
    license_rule = {
        "code": "owns_requires_certification",
        "asset_type_id": 5,
        "asset_name": "Company Mug",
        "certification_id": 6,
        "certification_name": "Coffee Handling",
    }
    experience_rule = {
        "code": "owns_requires_experience",
        "asset_type_id": 3,
        "asset_name": "Parking Pass",
        "minimum_value": 4,
    }
    without_mug = person(age=40)
    with_mug = person(age=40, assets={5: 1})
    licensed = person(age=40, assets={5: 1}, certification_ids={6})
    assert evaluate_requirement(license_rule, without_mug, today)[0] is True
    assert evaluate_requirement(license_rule, with_mug, today)[0] is False
    assert evaluate_requirement(license_rule, licensed, today)[0] is True

    short_career = person(
        assets={3: 2},
        employment=[{"start_date": date(2025, 1, 1), "end_date": date(2026, 1, 1)}],
    )
    long_career = person(
        assets={3: 2},
        employment=[{"start_date": date(2010, 1, 1), "end_date": date(2020, 1, 1)}],
    )
    assert evaluate_requirement(experience_rule, person(), today)[0] is True
    assert evaluate_requirement(experience_rule, short_career, today)[0] is False
    assert evaluate_requirement(experience_rule, long_career, today)[0] is True


def test_obscure_rules_check_the_name_the_calendar_and_exact_counts():
    today = date(2026, 11, 5)
    profile = person(
        full_name="Priya Nandakumar",
        assets={3: 2, 5: 1},
        employment=[
            {
                "organization_id": 1,
                "start_date": date(2014, 4, 1),
                "end_date": date(2019, 8, 1),
            },
            {
                "organization_id": 2,
                "start_date": date(2019, 9, 1),
                "end_date": None,
            },
        ],
    )
    assert evaluate_requirement(
        {"code": "exact_name", "detail": "Priya Nandakumar"}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "exact_name", "detail": "Theo Lang"}, profile, today
    )[0] is False
    assert evaluate_requirement(
        {"code": "name_initial", "detail": "P"}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "employment_ended_month", "minimum_value": 8}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "employment_ended_month", "minimum_value": 3}, profile, today
    )[0] is False
    assert evaluate_requirement(
        {
            "code": "exact_ownership",
            "asset_type_id": 3,
            "asset_name": "Parking Pass",
            "minimum_value": 2,
        },
        profile,
        today,
    )[0] is True
    assert evaluate_requirement(
        {"code": "job_count", "minimum_value": 2}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "ended_job_count", "minimum_value": 1}, profile, today
    )[0] is True
    # Priya Nandakumar: letters p,r,i,y,a,n,a,n,d,a,k,u,m,a,r = 15; vowels i,a,a,a,u,a = 6
    assert evaluate_requirement(
        {"code": "name_letter_count", "minimum_value": 15}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "name_vowel_count", "minimum_value": 6}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "name_consonant_count", "minimum_value": 9}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "total_asset_quantity", "minimum_value": 3}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "asset_kind_count", "minimum_value": 2}, profile, today
    )[0] is True
    assert evaluate_requirement(
        {"code": "vowels_equal_jobs", "minimum_value": None}, profile, today
    )[0] is False
    matched = person(full_name="Ada", employment=[{}, {}])
    assert evaluate_requirement({"code": "vowels_equal_jobs"}, matched, today)[0] is True
    rich = person(full_name="Ann", assets={1: 3})
    assert evaluate_requirement({"code": "letters_equal_assets"}, rich, today)[0] is True


def test_either_side_of_an_or_rule_is_enough():
    today = date(2026, 11, 5)
    group = [
        {"requirement_id": 1, "code": "min_age", "minimum_value": 40},
        {
            "requirement_id": 2,
            "parent_requirement_id": 1,
            "code": "has_certification",
            "certification_id": 3,
            "certification_name": "First Aid",
        },
    ]
    blocked, failed = evaluate_all(group, person(age=22), today)
    assert blocked is False
    assert "or" in failed[0]
    assert evaluate_all(group, person(age=22, certification_ids={3}), today)[0] is True
    assert evaluate_all(group, person(age=55), today)[0] is True


def test_bands_follow_the_failure_count():
    assert band_for_failure_count(0) == "qualified"
    assert band_for_failure_count(1) == "nearly"
    assert band_for_failure_count(2) == "not_close"
    assert band_for_failure_count(6) == "not_close"
