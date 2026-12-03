MATCH (n)
WHERE n:Job OR n:Company OR n:Article
WITH labels(n) AS labels, keys(n) AS property_keys
UNWIND property_keys AS property_key
WITH labels, property_key
RETURN labels, property_key, count(*) AS nodes_with_property
ORDER BY labels, property_key
