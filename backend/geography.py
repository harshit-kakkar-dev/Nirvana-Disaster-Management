# backend/geography.py

# LGD codes verified from the official LGD district dataset.
RAKSHA_LGD_DISTRICTS = {
    "350": {
        "district": "Cuttack",
        "state": "Odisha",
    },
    "555": {
        "district": "Ernakulam",
        "state": "Kerala",
    },
}


def resolve_lgd_codes(lgd_codes):
    """
    Resolve LGD district codes into RAKSHA-supported districts.

    Returns a list because a single SACHET alert can cover
    multiple districts.
    """

    resolved = []

    for code in lgd_codes or []:
        code = str(code).strip()

        match = RAKSHA_LGD_DISTRICTS.get(code)

        if match:
            resolved.append({
                "lgd_code": code,
                "district": match["district"],
                "state": match["state"],
            })

    return resolved


def is_supported_district(district):
    """
    Check whether a resolved district is currently
    supported by RAKSHA.
    """

    if not district:
        return False

    return district in {
        "Cuttack",
        "Ernakulam",
    }
