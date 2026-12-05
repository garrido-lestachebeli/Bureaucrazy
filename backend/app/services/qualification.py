from datetime import date


def years_experience(employment, today: date) -> float:
    # Overlapping jobs are added separately. A person with two jobs at once
    # counts both stretches toward the experience rule.
    total_days = 0
    for job in employment:
        start = job["start_date"]
        end = job["end_date"] or today
        if start is None or end < start:
            continue
        total_days += (end - start).days
    return total_days / 365


def _years(value: int) -> str:
    unit = "year" if value == 1 else "years"
    return f"{value} {unit}"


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
VOWELS = set("aeiou")


def _letters(name: str) -> str:
    return "".join(ch for ch in name.lower() if ch.isalpha())


def _vowel_count(name: str) -> int:
    return sum(ch in VOWELS for ch in _letters(name))


def _consonant_count(name: str) -> int:
    return sum(ch not in VOWELS for ch in _letters(name))


def _total_assets(person: dict) -> int:
    return sum(person["assets"].values())


def _asset_kinds(person: dict) -> int:
    return sum(1 for quantity in person["assets"].values() if quantity > 0)


def _finished_jobs(employment) -> list:
    return [job for job in employment if job.get("end_date")]


def describe_requirement(req: dict) -> str:
    code = req["code"]
    if code == "min_age":
        return f"At least {req['minimum_value']} years old"
    if code == "min_ownership":
        return f"Own at least {req['minimum_value']} ({req['asset_name']})"
    if code == "has_certification":
        return f"Hold a {req['certification_name']} license"
    if code == "prior_agency":
        return f"Have worked for {req['history_organization_name']}"
    if code == "min_experience":
        return f"At least {_years(req['minimum_value'])} of work experience"
    if code == "age_requires_certification":
        return (
            f"If at least {req['minimum_value']} years old, "
            f"hold a {req['certification_name']} license"
        )
    if code == "age_requires_asset":
        return f"If at least {req['minimum_value']} years old, own a {req['asset_name']}"
    if code == "age_requires_prior_agency":
        return (
            f"If at least {req['minimum_value']} years old, "
            f"have worked for {req['history_organization_name']}"
        )
    if code == "owns_requires_certification":
        return (
            f"If they own a {req['asset_name']}, hold a {req['certification_name']} license"
        )
    if code == "owns_requires_experience":
        return (
            f"If they own a {req['asset_name']}, "
            f"have at least {_years(req['minimum_value'])} of work experience"
        )
    if code == "owns_requires_prior_agency":
        return (
            f"If they own a {req['asset_name']}, "
            f"have worked for {req['history_organization_name']}"
        )
    if code == "experience_requires_certification":
        return (
            f"If they have at least {_years(req['minimum_value'])} of work experience, "
            f"hold a {req['certification_name']} license"
        )
    if code == "exact_name":
        return f"The name on the file is {req['detail']}"
    if code == "name_initial":
        return f"The name begins with {req['detail']}"
    if code == "employment_ended_month":
        return f"A finished job ended in {MONTHS[req['minimum_value'] - 1]}"
    if code == "exact_ownership":
        return f"Own exactly {req['minimum_value']} ({req['asset_name']})"
    if code == "job_count":
        count = req["minimum_value"]
        unit = "job" if count == 1 else "jobs"
        return f"Exactly {count} {unit} on the file"
    if code == "ended_job_count":
        count = req["minimum_value"]
        unit = "job" if count == 1 else "jobs"
        return f"Exactly {count} finished {unit} on the file"
    if code == "name_vowel_count":
        count = req["minimum_value"]
        unit = "vowel" if count == 1 else "vowels"
        return f"The name contains exactly {count} {unit} (a, e, i, o, u)"
    if code == "name_letter_count":
        count = req["minimum_value"]
        unit = "letter" if count == 1 else "letters"
        return f"The name contains exactly {count} {unit}, ignoring spaces"
    if code == "name_consonant_count":
        count = req["minimum_value"]
        unit = "consonant" if count == 1 else "consonants"
        return f"The name contains exactly {count} {unit}"
    if code == "total_asset_quantity":
        return f"Asset quantities add up to exactly {req['minimum_value']}"
    if code == "asset_kind_count":
        count = req["minimum_value"]
        unit = "asset" if count == 1 else "different assets"
        return f"Own exactly {count} {unit}"
    if code == "whole_years_worked":
        return (
            f"Whole years on file equal {req['minimum_value']}. "
            "Overlapping jobs count twice"
        )
    if code == "vowels_equal_jobs":
        return "Vowels in the name equal the number of jobs"
    if code == "letters_equal_assets":
        return "Letters in the name equal the total number of assets"
    raise ValueError(f"Unknown requirement type: {code}")


def evaluate_requirement(req: dict, person: dict, today: date) -> tuple[bool, str]:
    label = describe_requirement(req)
    code = req["code"]
    if code == "min_age":
        return person["age"] >= req["minimum_value"], label
    if code == "min_ownership":
        owned = person["assets"].get(req["asset_type_id"], 0)
        return owned >= req["minimum_value"], label
    if code == "has_certification":
        return req["certification_id"] in person["certification_ids"], label
    if code == "prior_agency":
        worked = any(
            job["organization_id"] == req["history_organization_id"] for job in person["employment"]
        )
        return worked, label
    if code == "min_experience":
        return years_experience(person["employment"], today) >= req["minimum_value"], label
    if code == "age_requires_certification":
        if person["age"] < req["minimum_value"]:
            return True, label
        return req["certification_id"] in person["certification_ids"], label
    if code == "age_requires_asset":
        if person["age"] < req["minimum_value"]:
            return True, label
        return person["assets"].get(req["asset_type_id"], 0) >= 1, label
    if code == "age_requires_prior_agency":
        if person["age"] < req["minimum_value"]:
            return True, label
        worked = any(
            job["organization_id"] == req["history_organization_id"] for job in person["employment"]
        )
        return worked, label
    if code == "owns_requires_certification":
        if person["assets"].get(req["asset_type_id"], 0) < 1:
            return True, label
        return req["certification_id"] in person["certification_ids"], label
    if code == "owns_requires_experience":
        if person["assets"].get(req["asset_type_id"], 0) < 1:
            return True, label
        return years_experience(person["employment"], today) >= req["minimum_value"], label
    if code == "owns_requires_prior_agency":
        if person["assets"].get(req["asset_type_id"], 0) < 1:
            return True, label
        worked = any(
            job["organization_id"] == req["history_organization_id"] for job in person["employment"]
        )
        return worked, label
    if code == "experience_requires_certification":
        if years_experience(person["employment"], today) < req["minimum_value"]:
            return True, label
        return req["certification_id"] in person["certification_ids"], label
    if code == "exact_name":
        return person["full_name"] == req["detail"], label
    if code == "name_initial":
        first = next((ch for ch in person["full_name"] if ch.isalpha()), "")
        return first.upper() == req["detail"], label
    if code == "employment_ended_month":
        ended = any(
            job.get("end_date") is not None and job["end_date"].month == req["minimum_value"]
            for job in person["employment"]
        )
        return ended, label
    if code == "exact_ownership":
        owned = person["assets"].get(req["asset_type_id"], 0)
        return owned == req["minimum_value"], label
    if code == "job_count":
        return len(person["employment"]) == req["minimum_value"], label
    if code == "ended_job_count":
        return len(_finished_jobs(person["employment"])) == req["minimum_value"], label
    if code == "name_vowel_count":
        return _vowel_count(person["full_name"]) == req["minimum_value"], label
    if code == "name_letter_count":
        return len(_letters(person["full_name"])) == req["minimum_value"], label
    if code == "name_consonant_count":
        return _consonant_count(person["full_name"]) == req["minimum_value"], label
    if code == "total_asset_quantity":
        return _total_assets(person) == req["minimum_value"], label
    if code == "asset_kind_count":
        return _asset_kinds(person) == req["minimum_value"], label
    if code == "whole_years_worked":
        whole = int(years_experience(person["employment"], today))
        return whole == req["minimum_value"], label
    if code == "vowels_equal_jobs":
        return _vowel_count(person["full_name"]) == len(person["employment"]), label
    if code == "letters_equal_assets":
        return len(_letters(person["full_name"])) == _total_assets(person), label
    raise ValueError(f"Unknown requirement type: {code}")


def describe_group(requirements: list[dict]) -> str:
    labels = [describe_requirement(req) for req in requirements]
    if len(labels) == 1:
        return labels[0]
    rest = [label[0].lower() + label[1:] if label else label for label in labels[1:]]
    return "; or ".join([labels[0], *rest])


def requirement_groups(requirements) -> list[list[dict]]:
    children: dict[int, list[dict]] = {}
    roots = []
    for req in requirements:
        parent = req.get("parent_requirement_id")
        if parent:
            children.setdefault(parent, []).append(req)
        else:
            roots.append(req)
    return [[req, *children.get(req.get("requirement_id"), [])] for req in roots]


def evaluate_all(requirements, person: dict, today: date | None = None) -> tuple[bool, list[str]]:
    today = today or date.today()
    failed = []
    for group in requirement_groups(requirements):
        passed = False
        for req in group:
            ok, _label = evaluate_requirement(req, person, today)
            passed = passed or ok
        if not passed:
            failed.append(describe_group(group))
    return len(failed) == 0, failed


def band_for_failure_count(count: int) -> str:
    if count <= 0:
        return "qualified"
    if count == 1:
        return "nearly"
    return "not_close"
