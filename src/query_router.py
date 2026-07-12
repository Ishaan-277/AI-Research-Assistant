def route_query(query):

    query = query.lower()

    metadata_keywords = [
        "author",
        "authors",
        "abstract",
        "title",
        "published",
        "publication",
        "affiliation",
        "institution",
        "email",
        "journal",
        "conference"
    ]

    for keyword in metadata_keywords:

        if keyword in query:
            return "metadata"

    return "semantic"