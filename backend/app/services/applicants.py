from app.services.qualification import band_for_failure_count, evaluate_all


def choose_band(weight_qualified: int, weight_nearly: int, weight_not_close: int, rng) -> str:
    weights = (
        ("qualified", weight_qualified),
        ("nearly", weight_nearly),
        ("not_close", weight_not_close),
    )
    total = sum(weight for _, weight in weights)
    if total <= 0:
        raise ValueError("Draw weights must add up to a positive number")
    roll = rng.randrange(total)
    cursor = 0
    for band, weight in weights:
        cursor += weight
        if roll < cursor:
            return band
    return weights[-1][0]


def classify(requirements, person: dict, today=None) -> dict:
    _, failed = evaluate_all(requirements, person, today=today)
    return {
        "person": person,
        "failure_count": len(failed),
        "band": band_for_failure_count(len(failed)),
        "failed": failed,
    }


def nearest(classified: list[dict], target_band: str, rng) -> dict:
    ideal = {"qualified": 0, "nearly": 1, "not_close": 2}[target_band]

    def distance(item: dict) -> int:
        return abs(min(item["failure_count"], 2) - ideal)

    best = min(distance(item) for item in classified)
    pool = [item for item in classified if distance(item) == best]
    return rng.choice(pool)


def draw_case(people: list[dict], pairs: list[tuple], weights: dict, rng, today=None) -> dict:
    if not people:
        raise ValueError("No applicants")
    if not pairs:
        raise ValueError("No postings")
    target = choose_band(
        weights["qualified"], weights["nearly"], weights["not_close"], rng
    )
    order = list(pairs)
    rng.shuffle(order)
    for organization_id, role_id, requirements in order:
        classified = [classify(requirements, person, today=today) for person in people]
        pool = [item for item in classified if item["band"] == target]
        if pool:
            chosen = rng.choice(pool)
            return {
                "organization_id": organization_id,
                "role_id": role_id,
                "person": chosen["person"],
                "selection_band": target,
            }
    organization_id, role_id, requirements = order[0]
    classified = [classify(requirements, person, today=today) for person in people]
    chosen = nearest(classified, target, rng)
    return {
        "organization_id": organization_id,
        "role_id": role_id,
        "person": chosen["person"],
        "selection_band": chosen["band"],
    }


def posting_pairs(requirements: list[dict], catalog: dict) -> list[tuple]:
    org_ids = []
    role_ids = []
    seen_orgs = set()
    seen_roles = set()
    for req in requirements:
        if req["organization_id"] and req["organization_id"] not in seen_orgs:
            seen_orgs.add(req["organization_id"])
            org_ids.append(req["organization_id"])
        if req["role_id"] and req["role_id"] not in seen_roles:
            seen_roles.add(req["role_id"])
            role_ids.append(req["role_id"])
    if not org_ids:
        org_ids = [org["organization_id"] for org in catalog["organizations"]]
    if not role_ids:
        role_ids = [role["role_id"] for role in catalog["roles"]]
    pairs = []
    for organization_id in org_ids:
        for role_id in role_ids:
            applicable = [
                req
                for req in requirements
                if req["organization_id"] == organization_id or req["role_id"] == role_id
            ]
            if applicable:
                pairs.append((organization_id, role_id, applicable))
    return pairs
