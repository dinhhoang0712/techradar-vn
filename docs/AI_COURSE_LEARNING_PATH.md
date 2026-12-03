# AI Course Learning Path & Supplementary Materials
## For: Introduction to AI Course (60 minutes)

**Date:** 2026-11-29  
**Instructor:** Vu Dinh Hoang  
**Target Audience:** 3rd-4th year students (Python + ML basics)

---

## 📚 Pre-Course Reading (Optional, 15 min)

### 1. What is RAG? (Retrieval Augmented Generation)
- **Link:** https://huggingface.co/blog/retrieval-augmented-generation
- **Key Concept:** Combining retrieval systems with generative LLMs
- **Why it matters:** Most real-world AI systems use RAG, not fine-tuning alone

### 2. Knowledge Graphs 101
- **Link:** https://neo4j.com/developer/graph-database/
- **Key Concept:** Structured representation of relationships
- **Example:** Companies → Uses → Technologies → RelatedTo → Other techs

### 3. Vector Search & Embeddings
- **Link:** https://huggingface.co/spaces/mteb/leaderboard
- **Key Concept:** Semantic similarity via embeddings
- **Model in TechRadar:** multilingual-e5-base (768 dimensions)

### 4. HDBSCAN Clustering
- **Link:** https://hdbscan.readthedocs.io/
- **Key Concept:** Density-based clustering (adaptive cluster sizes)
- **Why HDBSCAN over K-Means:** Doesn't require knowing cluster count upfront

---

## 🎓 Learning Outcomes (After 60 min)

**Students will be able to:**

1. ✅ Explain the difference between RAG and fine-tuning
   - When to use each approach
   - Tradeoffs in cost, latency, freshness, explainability

2. ✅ Understand knowledge graph reasoning
   - Multi-hop queries (1-hop, 2-hop, N-hop)
   - Cypher query basics
   - Why graphs matter for structured data

3. ✅ Recognize adaptive strategies in AI systems
   - Rule-based selection (not hard-coded types)
   - Per-domain reranking (not unified scoring)
   - Defensive programming patterns

4. ✅ Know production debugging techniques
   - Data quality tests (before training models)
   - Schema validation on write
   - Monitoring + alerting strategies

5. ✅ Apply clustering to real problems
   - HDBSCAN vs K-Means vs DBSCAN
   - Feature engineering for clustering
   - Silhouette scoring for validation

---

## 🔧 Hands-On Exercises (For After Course)

### Exercise 1: Entity Extraction (30 min)
**Goal:** Build a simple entity extractor for technology names

```python
# Starter code
def extract_techs_simple(text):
    """
    Extract technology names from text.
    Use: dictionary lookup + regex patterns
    """
    tech_dict = ["React", "Python", "Kubernetes", "Docker", ...]
    
    # TODO: Find all techs in text using dict + regex
    # TODO: Handle aliases ("k8s" → "Kubernetes", "py" → "Python")
    
    return extracted_techs

# Test cases
test_cases = [
    "We use React and Node.js for frontend",
    "K8s is running on AWS",
    "Data stored in PostgreSQL, cached with Redis"
]
```

**Difficulty:** Beginner  
**Expected time:** 30 min  
**Skills practiced:** String matching, regex, dictionary data structures

---

### Exercise 2: Building a Simple Knowledge Graph (1 hour)
**Goal:** Create a small Neo4j graph from scratch

```python
# Starter data
companies = [
    {"name": "Tiki", "location": "TP.HCM"},
    {"name": "VNG", "location": "Hà Nội"},
]

technologies = [
    {"name": "React", "type": "Frontend Framework"},
    {"name": "Python", "type": "Language"},
]

relationships = [
    {"company": "Tiki", "tech": "React", "type": "USES"},
    {"company": "VNG", "tech": "Python", "type": "USES"},
]

# TODO: Write to Neo4j using py2neo or official driver
# TODO: Write Cypher queries to find:
#   - All techs used by Tiki
#   - All companies using React
#   - Companies in TP.HCM and their technologies
```

**Difficulty:** Intermediate  
**Expected time:** 1 hour  
**Skills practiced:** Graph databases, Cypher queries, relationships

---

### Exercise 3: Implement Vector Search (1.5 hours)
**Goal:** Build embedding-based search

```python
from sentence_transformers import SentenceTransformer

# Load model
model = SentenceTransformer('sentence-transformers/multilingual-e5-base')

articles = [
    "React 19 is released with new hooks",
    "Kubernetes best practices for production",
    "Python async/await tutorial",
]

# TODO: Embed all articles
# TODO: Embed user queries
# TODO: Find top-3 most similar articles
# TODO: Measure similarity vs keyword search

queries = [
    "Frontend framework updates",
    "Container orchestration",
    "Async Python",
]
```

**Difficulty:** Intermediate  
**Expected time:** 1.5 hours  
**Skills practiced:** Embeddings, cosine similarity, evaluation metrics

---

### Exercise 4: Clustering Experiment (2 hours)
**Goal:** Apply HDBSCAN to real data

```python
from hdbscan import HDBSCAN
from sklearn.metrics import silhouette_score

# Real tech data (400+ technologies with features)
tech_features = load_tech_features()  # 400×100 matrix

# TODO: Apply UMAP for dimensionality reduction
# TODO: Grid search best HDBSCAN hyperparameters
# TODO: Evaluate clustering quality (Silhouette score)
# TODO: Visualize clusters (t-SNE or UMAP)
# TODO: Interpret cluster meanings

# Bonus: Generate cluster labels using GPT-4o-mini
```

**Difficulty:** Advanced  
**Expected time:** 2 hours  
**Skills practiced:** Dimensionality reduction, clustering evaluation, interpretation

---

## 📋 Health Audit Scripts (For System Maintenance)

### Script 1: Data Quality Check

```python
# File: scripts/audit_data_quality.py
# Purpose: Detect common data issues before they reach users

def audit_gold_layer():
    """Check for dead relationships and orphan nodes"""
    
    checks = {
        "dead_relationships": """
            MATCH (a)-[r]->(b)
            WHERE r.created_at < date() - duration('P30D')
            AND NOT EXISTS ((a)-[newer_rel]->(b))
            RETURN COUNT(r) as dead_rels
        """,
        
        "orphan_nodes": """
            MATCH (n)
            WHERE NOT (n)--()
            RETURN COUNT(n) as orphan_count
        """,
        
        "missing_properties": """
            MATCH (t:Technology)
            WHERE t.name IS NULL
            OR t.embedding IS NULL
            RETURN COUNT(t) as incomplete_techs
        """,
    }
    
    for check_name, query in checks.items():
        result = neo4j_driver.run(query)
        print(f"{check_name}: {result}")

# Usage: python audit_data_quality.py
# Output: Stats on data health (target: all zeros)
```

### Script 2: Entity Extraction Quality Report

```python
# File: scripts/audit_entity_extraction.py
# Purpose: Measure precision/recall of entity extraction

def audit_entity_extraction():
    """
    Measure how well we extract entities from articles
    """
    
    # Ground truth: manually labeled 100 articles
    ground_truth = load_ground_truth("manual_labels.json")
    
    metrics = {}
    
    for domain in ['tech_names', 'company_names', 'locations']:
        extracted = extract_entities(ground_truth['text'], domain)
        expected = ground_truth[domain]
        
        precision = len(extracted & expected) / len(extracted)
        recall = len(extracted & expected) / len(expected)
        f1 = 2 * (precision * recall) / (precision + recall)
        
        metrics[domain] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
    
    return metrics

# Usage: python audit_entity_extraction.py
# Output: Per-domain precision/recall (target: > 0.9)
```

### Script 3: RAG Pipeline Evaluation

```python
# File: scripts/audit_rag_pipeline.py
# Purpose: Measure end-to-end RAG quality

def audit_rag_quality():
    """
    Use RAGAS framework to measure RAG quality
    """
    from ragas import evaluate
    
    test_queries = [
        "Công ty nào dùng Kubernetes?",
        "So sánh React vs Vue",
        "Xu hướng lương Python?",
    ]
    
    results = []
    
    for query in test_queries:
        response = rag_pipeline.answer(query)
        
        # Evaluate: Faithfulness (is it grounded in context?)
        # Evaluate: Relevance (does answer match query?)
        # Evaluate: Coherence (is answer well-written?)
        
        score = evaluate(
            query=query,
            response=response['answer'],
            context=response['context'],
            ground_truth=response['expected_answer']
        )
        
        results.append({
            "query": query,
            "faithfulness": score.faithfulness,
            "relevance": score.relevance,
            "coherence": score.coherence,
        })
    
    return results

# Usage: python audit_rag_pipeline.py
# Output: Quality scores (target: > 0.5 faithfulness)
```

---

## 🎯 Key Concepts Summary

| Concept | Definition | Why It Matters |
|---------|-----------|-----------------|
| **RAG** | Retrieve relevant context, then generate | Fresh data + explainability |
| **Knowledge Graph** | Nodes + relationships in structured form | Enable multi-hop reasoning |
| **Vector Search** | Find semantically similar items | Better than keyword matching |
| **HDBSCAN** | Density-based clustering | Finds variable-sized clusters |
| **Silhouette Score** | Measure cluster quality (-1 to +1) | Evaluate clustering results |
| **Entity Extraction** | Identify named entities in text | Input for graph queries |
| **Cypher Queries** | Graph query language (Neo4j) | Access structured knowledge |
| **Reranking** | Re-score retrieval results | Filter out noise before LLM |

---

## 🚨 Common Mistakes & How to Avoid Them

### ❌ Mistake 1: Trusting AI without data quality checks
**What goes wrong:** 90% of AI failures are data problems, not model problems  
**Fix:** Implement health audit scripts (see above)  
**Example:** Dead relationships in Neo4j returned 0 results for 6/8 queries

---

### ❌ Mistake 2: Fine-tuning when RAG is better
**What goes wrong:** High cost, slow to update, stale data  
**Fix:** Use RAG for real-time, explainable systems  
**Example:** TechRadar chose RAG (cost 10x lower, updates daily)

---

### ❌ Mistake 3: Over-parameterizing clustering
**What goes wrong:** Too many features → overfitting → meaningless clusters  
**Fix:** Use dimensionality reduction (UMAP, PCA)  
**Example:** 400 techs × 100 features → UMAP → 32 features

---

### ❌ Mistake 4: Single entity extraction method
**What goes wrong:** NER alone misses edge cases  
**Fix:** Combine dictionary + regex + NER  
**Example:** Only 6/425 companies found until we added CompanyNameCache

---

## 📖 Recommended Follow-Up Courses

**After mastering this course, explore:**

1. **Advanced RAG:**
   - Chunk-based embeddings (instead of whole document)
   - Query expansion (rephrase query multiple ways)
   - Hypothetical document embeddings (HyDE)

2. **Graph ML:**
   - Graph neural networks (GNNs)
   - Node embeddings (Node2Vec, GraphSAGE)
   - Knowledge graph completion

3. **LLM Fine-tuning:**
   - When RAG isn't enough
   - Domain-specific model training
   - Cost-benefit analysis

4. **Production ML Systems:**
   - Model monitoring & retraining
   - A/B testing for ML systems
   - Cost optimization

---

## 🔗 Useful Links & Resources

### Papers
- **"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"** (Lewis et al., 2020)
  - https://arxiv.org/abs/2005.11401
  
- **"Density-based Clustering based on Hierarchical Density Estimates"** (Campello et al., 2013)
  - https://hdbscan.readthedocs.io/

### Tools & Libraries
- **Neo4j:** Graph database (https://neo4j.com)
- **Sentence Transformers:** Embedding models (https://www.sbert.net/)
- **HDBSCAN:** Clustering library (https://hdbscan.readthedocs.io/)
- **Langchain:** RAG frameworks (https://www.langchain.com/)
- **RAGAS:** RAG evaluation (https://github.com/explodinggradients/ragas)

### Code Repositories
- **TechRadar VN:** This project (https://github.com/your-org/tech-radar)
- **e5-base Examples:** Embedding tutorials (https://github.com/microsoft/unilm/tree/master/e5)
- **Neo4j Examples:** Knowledge graph patterns (https://github.com/neo4j-examples)

---

## ✅ Verification Checklist

After completing the course, students should be able to:

- [ ] Explain RAG vs fine-tuning (at least 3 tradeoffs)
- [ ] Draw a knowledge graph with 3+ node types and relationships
- [ ] Write a Cypher query to find multi-hop paths
- [ ] Implement vector search using embeddings
- [ ] Apply HDBSCAN to cluster data
- [ ] Identify at least 2 production bugs (from examples in course)
- [ ] Design a data quality audit for their own system

---

**Last Updated:** 2026-11-29  
**Course Difficulty:** Intermediate (Year 3-4)  
**Time Commitment:** 60 min course + 4-5 hours hands-on exercises
