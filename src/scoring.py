
# Weight assigned to each requirement category

PRIORITY_WEIGHTS = {
    "required": 3,
    "preferred": 2,
    "responsibilities": 1,
    "general": 1,
    "optional": 0
}


def calculate_weighted_score(results):
    """
    Calculate the weighted requirement match score.
    """

    total_weight = 0
    earned_weight = 0

    # Prevent identical requirements from
    # being counted multiple times

    unique_results = {}

    for result in results:

        key = (
            tuple(sorted(result["skills"])),
            result["type"]
        )

        priority = result["priority"]

        weight = PRIORITY_WEIGHTS.get(
            priority, 1
        )

        if key not in unique_results:

            unique_results[key] = result

        else:

            existing_priority = (
                unique_results[key]["priority"]
            )

            existing_weight = PRIORITY_WEIGHTS.get(
                existing_priority, 1
            )

            if weight > existing_weight:

                unique_results[key] = result

    for result in unique_results.values():

        weight = PRIORITY_WEIGHTS.get(
            result["priority"], 1
        )

        total_weight += weight

        if result["satisfied"]:

            earned_weight += weight

    if total_weight == 0:

        score = None

    else:

        score = (
            earned_weight / total_weight
        ) * 100

    return {
        "weighted_score": (
            round(score, 2)
            if score is not None
            else None
        ),
        "earned_weight": earned_weight,
        "total_weight": total_weight
    }


def calculate_category_scores(results):
    """
    Calculate coverage for each
    requirement category separately.
    """

    category_scores = {}

    for category in PRIORITY_WEIGHTS:

        category_results = [
            result
            for result in results
            if result["priority"] == category
        ]

        total = len(category_results)

        matched = sum(
            1
            for result in category_results
            if result["satisfied"]
        )

        if total > 0:

            percentage = (matched / total) * 100

        else:

            percentage = None

        category_scores[category] = {
            "matched": matched,
            "total": total,
            "percentage": (
                round(percentage, 2)
                if percentage is not None
                else None
            )
        }

    return category_scores


def generate_score_summary(results):
    """
    Generate the complete scoring summary.
    """

    weighted_result = calculate_weighted_score(
        results
    )

    category_scores = calculate_category_scores(
        results
    )

    matched_requirements = [
        result
        for result in results
        if result["satisfied"]
    ]

    missing_requirements = [
        result
        for result in results
        if result["status"] == "missing"
    ]

    optional_unmatched = [
        result
        for result in results
        if result["status"] == "optional_unmatched"
    ]

    return {
        **weighted_result,
        "category_scores": category_scores,
        "matched_requirements": matched_requirements,
        "missing_requirements": missing_requirements,
        "optional_unmatched": optional_unmatched
    }
