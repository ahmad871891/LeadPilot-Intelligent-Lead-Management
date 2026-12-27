import re
from lead_manager import get_all_leads, update_lead


EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

FIELD_POINTS = [
    ("company_name", 5, "Company name available"),
    ("contact_name", 5, "Contact name available"),
    ("phone", 5, "Phone number available"),
    ("website", 5, "Website available"),
    ("industry", 5, "Industry identified"),
    ("source", 2, "Lead source identified"),
    ("summary", 8, "Business summary available"),
]

STATUS_POINTS = {
    "new": 0,
    "contacted": 10,
    "qualified": 30,
    "converted": 40,
}


def score_lead(lead):
    """Calculate an explainable lead qualification score from 0 to 90."""

    lead = dict(lead)
    score = 0
    reasons = []

    for field, points, description in FIELD_POINTS:
        value = str(lead.get(field) or "").strip()

        if value:
            score += points
            reasons.append(f"+{points}: {description}")
        else:
            reasons.append(f"0: {description} missing")

    email = str(lead.get("email") or "").strip()

    email_valid = bool(re.fullmatch(EMAIL_PATTERN, email))

    if email_valid:
        score += 15
        reasons.append("+15: Valid email format")
    else:
        reasons.append("0: Invalid or missing email format")

    status = str(lead.get("status") or "new").strip().lower()

    status_points = STATUS_POINTS.get(status, 0)

    if status in STATUS_POINTS:
        score += status_points
        reasons.append(
            f"+{status_points}: Lead status is {status.title()}"
        )
    else:
        reasons.append("0: Unrecognized lead status")

    unsubscribed = str(
        lead.get("is_unsubscribed", 0)
    ).strip().lower() in {"1", "true", "yes"}

    score = min(score, 90)

    if unsubscribed:
        qualification = "Do Not Contact"
        reasons.append("Contact has unsubscribed")
    elif not email_valid:
        qualification = "Cold"
        reasons.append("Cold: Email format is invalid")
    elif score >= 70 and status in {"qualified", "converted"}:
        qualification = "Hot"
        reasons.append("Hot: High score and qualified pipeline status")
    elif score >= 45:
        qualification = "Warm"
        reasons.append("Warm: Some useful lead information is available")
    else:
        qualification = "Cold"
        reasons.append("Cold: Low qualification score")

    return {
        "score": score,
        "qualification": qualification,
        "reasons": reasons,
    }


def qualify_lead(lead):
    """Return a lead with its qualification results."""

    result = score_lead(lead)

    return {
        **dict(lead),
        "qualification_score": result["score"],
        "qualification": result["qualification"],
        "qualification_reason": "; ".join(result["reasons"]),
    }


def update_all_lead_scores():
    """Calculate and save qualification scores for all database leads."""

    leads = get_all_leads()
    updated = 0

    for lead in leads:
        result = score_lead(lead)

        update_lead(
            lead["id"],
            qualification_score=result["score"],
            qualification_reason="; ".join(result["reasons"])
        )

        updated += 1

    return updated

