MATCH (j:Job {id: '177c7d82d746926a226d725e78efef5a'})
OPTIONAL MATCH (j)-[r:REQUIRES]->(t:Technology)
WITH j, collect(DISTINCT {relationship: type(r), technology: t.name,
                          properties: properties(r)}) AS requirements
OPTIONAL MATCH (j)-[p:POSTED_BY]->(c:Company)
RETURN j.id AS job_id, j.name AS title, j.requirement AS requirement,
       requirements, type(p) AS company_relationship,
       c.id AS company_id, c.name AS company_name, c.location AS company_location,
       properties(p) AS relationship_properties
