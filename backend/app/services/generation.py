AGE_OPTIONS = (18, 21, 25, 30, 35, 40)
OWNERSHIP_OPTIONS = (1, 2, 3)
EXPERIENCE_OPTIONS = (1, 2, 3, 4, 5)
SIMPLE_CODES = (
    "min_age",
    "min_ownership",
    "has_certification",
    "prior_agency",
    "min_experience",
)
CONDITIONAL_CODES = (
    "age_requires_certification",
    "age_requires_asset",
    "age_requires_prior_agency",
    "owns_requires_certification",
    "owns_requires_experience",
    "owns_requires_prior_agency",
    "experience_requires_certification",
)
ODD_CODES = (
    "exact_name",
    "name_initial",
    "employment_ended_month",
    "exact_ownership",
    "job_count",
    "ended_job_count",
)
MATH_CODES = (
    "name_vowel_count",
    "name_letter_count",
    "name_consonant_count",
    "total_asset_quantity",
    "asset_kind_count",
    "whole_years_worked",
    "vowels_equal_jobs",
    "letters_equal_assets",
)
CODES = SIMPLE_CODES + CONDITIONAL_CODES
ALL_CODES = CODES + ODD_CODES + MATH_CODES
MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


def codes_for_day(day: int) -> tuple:
    """Later days stop posting plain rules and ask for stranger checks."""
    if day <= 1:
        return CODES
    if day <= 3:
        return CONDITIONAL_CODES + ODD_CODES
    return ODD_CODES + MATH_CODES


def blank_spec(code: str, organization_id, role_id) -> dict:
    return {
        "code": code,
        "organization_id": organization_id,
        "role_id": role_id,
        "minimum_value": None,
        "asset_type_id": None,
        "certification_id": None,
        "history_organization_id": None,
        "detail": None,
    }


def rule_key(spec: dict) -> tuple:
    counted = spec["code"] in ODD_CODES + MATH_CODES
    return (
        spec["code"],
        spec.get("organization_id"),
        spec.get("role_id"),
        spec.get("asset_type_id"),
        spec.get("certification_id"),
        spec.get("history_organization_id"),
        spec.get("detail"),
        spec.get("minimum_value") if counted else None,
    )


def fill_spec(spec: dict, catalog: dict, rng) -> dict:
    code = spec["code"]
    if code == "min_age":
        spec["minimum_value"] = rng.choice(AGE_OPTIONS)
    elif code == "min_ownership":
        spec["minimum_value"] = rng.choice(OWNERSHIP_OPTIONS)
        spec["asset_type_id"] = rng.choice(catalog["assets"])["asset_type_id"]
    elif code == "has_certification":
        spec["certification_id"] = rng.choice(catalog["certifications"])["certification_id"]
    elif code == "prior_agency":
        spec["history_organization_id"] = rng.choice(catalog["organizations"])["organization_id"]
    elif code == "min_experience":
        spec["minimum_value"] = rng.choice(EXPERIENCE_OPTIONS)
    elif code == "age_requires_certification":
        spec["minimum_value"] = rng.choice(AGE_OPTIONS)
        spec["certification_id"] = rng.choice(catalog["certifications"])["certification_id"]
    elif code == "age_requires_asset":
        spec["minimum_value"] = rng.choice(AGE_OPTIONS)
        spec["asset_type_id"] = rng.choice(catalog["assets"])["asset_type_id"]
    elif code == "age_requires_prior_agency":
        spec["minimum_value"] = rng.choice(AGE_OPTIONS)
        spec["history_organization_id"] = rng.choice(catalog["organizations"])["organization_id"]
    elif code == "owns_requires_certification":
        spec["asset_type_id"] = rng.choice(catalog["assets"])["asset_type_id"]
        spec["certification_id"] = rng.choice(catalog["certifications"])["certification_id"]
    elif code == "owns_requires_experience":
        spec["asset_type_id"] = rng.choice(catalog["assets"])["asset_type_id"]
        spec["minimum_value"] = rng.choice(EXPERIENCE_OPTIONS)
    elif code == "owns_requires_prior_agency":
        spec["asset_type_id"] = rng.choice(catalog["assets"])["asset_type_id"]
        spec["history_organization_id"] = rng.choice(catalog["organizations"])["organization_id"]
    elif code == "experience_requires_certification":
        spec["minimum_value"] = rng.choice(EXPERIENCE_OPTIONS)
        spec["certification_id"] = rng.choice(catalog["certifications"])["certification_id"]
    elif code == "exact_name":
        spec["detail"] = rng.choice(catalog["people"])["full_name"]
    elif code == "name_initial":
        name = rng.choice(catalog["people"])["full_name"]
        spec["detail"] = next(ch for ch in name if ch.isalpha()).upper()
    elif code == "employment_ended_month":
        spec["minimum_value"] = rng.randint(1, 12)
    elif code == "exact_ownership":
        spec["asset_type_id"] = rng.choice(catalog["assets"])["asset_type_id"]
        spec["minimum_value"] = rng.choice((0, 1, 2, 3))
    elif code in {"job_count", "ended_job_count"}:
        spec["minimum_value"] = rng.choice((0, 1, 2, 3))
    elif code == "name_vowel_count":
        spec["minimum_value"] = rng.choice((2, 3, 4, 5, 6, 7))
    elif code == "name_letter_count":
        spec["minimum_value"] = rng.choice((8, 10, 11, 12, 13, 14, 15))
    elif code == "name_consonant_count":
        spec["minimum_value"] = rng.choice((4, 5, 6, 7, 8, 9, 10))
    elif code == "total_asset_quantity":
        spec["minimum_value"] = rng.choice((0, 1, 2, 3, 4, 5, 6, 8, 10))
    elif code == "asset_kind_count":
        spec["minimum_value"] = rng.choice((0, 1, 2, 3, 4))
    elif code == "whole_years_worked":
        spec["minimum_value"] = rng.choice((0, 1, 3, 5, 8, 10, 15))
    elif code in {"vowels_equal_jobs", "letters_equal_assets"}:
        pass
    else:
        raise ValueError(f"Unknown requirement type: {code}")
    return spec


def make_rule(
    owner_kind: str,
    owner_id: int,
    catalog: dict,
    rng,
    existing_keys: set,
    codes=CODES,
) -> dict | None:
    for _ in range(40):
        code = rng.choice(codes)
        organization_id = owner_id if owner_kind == "organization" else None
        role_id = owner_id if owner_kind == "role" else None
        spec = fill_spec(blank_spec(code, organization_id, role_id), catalog, rng)
        key = rule_key(spec)
        if key not in existing_keys:
            existing_keys.add(key)
            return spec
    return None


def _one_rule_each(owners: list[dict], owner_kind: str, id_field: str, catalog: dict, rng, keys: set):
    specs = []
    for owner in owners:
        spec = make_rule(owner_kind, owner[id_field], catalog, rng, keys)
        if not spec:
            raise ValueError(f"Could not give {owner_kind} {owner[id_field]} a requirement")
        specs.append(spec)
    return specs


def build_starting_requirements(catalog: dict, rng) -> list[dict]:
    orgs = list(catalog["organizations"])
    roles = list(catalog["roles"])
    if not orgs or not roles:
        raise ValueError("Organizations and roles are required")
    keys: set = set()
    specs = _one_rule_each(orgs, "organization", "organization_id", catalog, rng, keys)
    specs += _one_rule_each(roles, "role", "role_id", catalog, rng, keys)
    return specs


def _add_for_kind(
    existing: list[dict],
    owners: list[dict],
    owner_kind: str,
    id_field: str,
    catalog: dict,
    rng,
    keys: set,
    codes,
    day: int,
):
    ordered = list(owners)
    rng.shuffle(ordered)
    ordered.sort(key=lambda owner: sum(1 for row in existing if row.get(id_field) == owner[id_field]))
    for owner in ordered:
        spec = make_rule(owner_kind, owner[id_field], catalog, rng, keys, codes)
        if not spec:
            continue
        if day >= 2:
            for _ in range(15):
                other = make_rule(owner_kind, owner[id_field], catalog, rng, keys, codes)
                if other and other["code"] != spec["code"]:
                    spec["alternate"] = other
                    break
        return spec
    raise RuntimeError(f"Could not add a new {owner_kind} requirement")


def plan_daily_additions(existing: list[dict], catalog: dict, rng, day: int = 1) -> list[dict]:
    """Each new day posts one new agency rule and one new position rule."""
    codes = codes_for_day(day)
    keys = {rule_key(row) for row in existing}
    return [
        _add_for_kind(
            existing,
            catalog["organizations"],
            "organization",
            "organization_id",
            catalog,
            rng,
            keys,
            codes,
            day,
        ),
        _add_for_kind(
            existing, catalog["roles"], "role", "role_id", catalog, rng, keys, codes, day
        ),
    ]
