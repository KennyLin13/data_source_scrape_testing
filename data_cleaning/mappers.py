"""One function per source: turns its raw payload into reviews with common
field names. Values are still uncleaned here. To support a new source, add a
function and list it in MAPPERS."""


def okendo(p):
    yield {
        "external_id": p["reviewId"], "review_type": "product",
        "product_external_id": p.get("productId"), "product_name": p.get("productName"),
        "rating": p.get("rating"), "title": p.get("title"), "body": p.get("body"),
        "reviewed_at": p.get("dateCreated"), "updated_at": p.get("dateUpdated"),
        "is_verified": (p.get("reviewer") or {}).get("isVerified"),
        "is_incentivized": p.get("isIncentivized"), "language": p.get("languageCode"),
    }


def feefo(p):
    """One Feefo entry holds a service review, product reviews, or both."""
    parts = [("service", p.get("service"))] + [("product", part) for part in p.get("products") or []]
    for kind, part in parts:
        if not part:
            continue
        product = part.get("product") or {}
        yield {
            "external_id": f"{kind}:{part['id']}", "review_type": kind,
            "product_external_id": product.get("sku") or product.get("title"), "product_name": product.get("title"),
            "rating": (part.get("rating") or {}).get("rating"),
            "title": part.get("title"), "body": part.get("review"),
            "reviewed_at": part.get("created_at"), "updated_at": p.get("last_updated_date"),
            "is_verified": part.get("feedbackVerificationState") == "feefoVerified",
            "is_incentivized": None, "language": p.get("locale"),
        }


def reviews_io(p):
    yield {
        "external_id": p["id"], "review_type": "service",
        "product_external_id": None, "product_name": None,
        "rating": p.get("rating"), "title": p.get("title"), "body": p.get("comments"),
        "reviewed_at": p.get("date_created"), "updated_at": None,
        "is_verified": None if p.get("verified") is None else bool(p["verified"]),
        "is_incentivized": None, "language": None,
    }


MAPPERS = {"okendo": okendo, "feefo": feefo, "reviews_io": reviews_io}
