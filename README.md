# CUB-200-2011 Hierarchical Taxonomy Visualization

Interactive tree visualization and confusion sampling tool for the 200 bird species in CUB-200-2011 dataset with bilingual (English/Chinese) labels.

## Quick Start

```bash
# 1. Generate hierarchy data (if not already done)
python generate_hierarchy.py

# 2. Open visualization in browser
start hierarchy_tree_visualization.html   # Windows

# 3. Sample confusing categories for a quiz
python confusion_sampler.py 73 --difficulty 0.8
```

## Files

| File | Description |
|------|-------------|
| `hierarchy_tree_visualization.html` | Interactive D3.js tree visualization |
| `hierarchy_data.json` | Generated tree structure (JSON) |
| `generate_hierarchy.py` | Generates JSON from source data |
| `confusion_sampler.py` | Samples confusing categories by difficulty |
| `classes_wikispecies_hierarchy.txt` | Wikispecies taxonomy mapping (source) |
| `cub_parent_child.txt` | Parent-child relationships (source) |

---

## Confusion Sampler Tool

### Purpose

A tool for generating bird classification quiz questions. Given an input bird category, it samples confusing alternatives based on taxonomic similarity.

### Usage

```bash
python confusion_sampler.py <class_id> [--difficulty D] [--num N] [--seed S] [--verbose] [--quiet]
```

**Arguments:**
- `class_id`: Input class ID (1-200)
- `-d, --difficulty`: Difficulty level 0.0-1.0 (default: 0.5)
- `-n, --num`: Number of confusing categories (default: 3)
- `-s, --seed`: Random seed for reproducibility
- `-v, --verbose`: Show detailed taxonomy information
- `-q, --quiet`: Output space-separated IDs only (for scripting)

### Examples

```bash
# Default difficulty (0.5) for Blue Jay
python confusion_sampler.py 73

# Hardest mode: most similar species
python confusion_sampler.py 73 --difficulty 1.0

# Random mode: no similarity consideration
python confusion_sampler.py 73 --difficulty 0.0

# 5 confusing categories with reproducible seed
python confusion_sampler.py 1 --num 5 --seed 42 --verbose

# Quiet mode for scripting (outputs: "74 75 107")
python confusion_sampler.py 73 -q -d 1.0 -s 42
```

### Quiet Mode (for other programs)

Use `-q` or `--quiet` to output only space-separated class IDs:

```bash
$ python confusion_sampler.py 73 -q -d 1.0
74 75 107

$ python confusion_sampler.py 100 -q -n 5
101 84 72 8 5
```

**Shell integration example:**
```bash
# Bash: capture as array
confusions=$(python confusion_sampler.py 73 -q -d 0.8)
echo "Confusions: $confusions"

# Use in a loop
for id in $(python confusion_sampler.py 73 -q); do
    echo "Processing class $id"
done
```

**Python integration:**
```python
import subprocess
result = subprocess.run(
    ['python', 'confusion_sampler.py', '73', '-q', '-d', '0.8'],
    capture_output=True, text=True
)
confusion_ids = [int(x) for x in result.stdout.strip().split()]
```

### Difficulty Levels

| Difficulty | Behavior | Use Case |
|------------|----------|----------|
| `0.0` | Completely random sampling | Easy quiz, beginners |
| `0.5` | Balanced random + similarity | Normal quiz |
| `1.0` | Only most similar species | Hard quiz, experts |

### Algorithm

The sampler uses **Lowest Common Ancestor (LCA) depth** to measure taxonomic similarity:

1. **Build hierarchy tree** from the 421-node taxonomy (200 species + 221 higher taxa)

2. **Compute similarity** between species A and B:
   ```
   similarity(A, B) = LCA_depth(A, B) / max_tree_depth
   ```
   - LCA = Lowest Common Ancestor (most recent shared taxon)
   - Higher LCA depth = more similar (share genus > family > order)

3. **Sample with weighted probability**:
   ```
   weight(candidate) = similarity^(difficulty × 5) + (1 - difficulty) × 0.1
   ```
   - `difficulty=0`: All weights equal → uniform random
   - `difficulty=1`: Weights ∝ similarity^5 → strongly favor similar species

4. **Return top N** sampled categories sorted by similarity

### Example Output

```
============================================================
Input Class: [073] Blue Jay / 冠蓝鸦 (1)
Difficulty: 1.0 (0=random, 1=hardest)
============================================================

Sampled 3 Confusing Categories:
------------------------------------------------------------
  1. [074] Florida Jay / 佛罗里达灌丛鸦 (1)
     Similarity: [███████░░░] 0.71

  2. [075] Green Jay / 绿鸦 (1)
     Similarity: [███████░░░] 0.71

  3. [107] Common Raven / 渡鸦 (1)
     Similarity: [███████░░░] 0.71
============================================================
```

### Programmatic Use

```python
from confusion_sampler import HierarchySampler

sampler = HierarchySampler()

# Sample confusions for Blue Jay (class 73)
confusions = sampler.sample_confusions(
    class_id=73,
    difficulty=0.8,
    num_samples=3
)

for class_id, name, similarity in confusions:
    print(f"{class_id}: {name} (sim={similarity:.2f})")
```

---

## Tree Visualization

### Label Format

**Species nodes (leaf):**
```
[001] Black footed Albatross / 黑脚信天翁 (1)
[073] Blue Jay / 冠蓝鸦 (1)
```

**Taxonomy nodes (internal):**
```
Passeriformes / 雀形目 (120)
Corvidae / 鸦科 (5)
Setophaga / 林莺属 (15)
```

### Interaction

- **Click** nodes to expand/collapse
- **Hover** for details (name, species count, level)
- **Scroll** to zoom, **drag** to pan
- **Buttons**: Expand All / Collapse All / Reset View

---

## Data Sources

- **Wikispecies Taxonomy**: [cvjena/semantic-embeddings](https://github.com/cvjena/semantic-embeddings)
- **Hierarchy Structure**: [vaishwarya96/Hierarchy-image-retrieval](https://github.com/vaishwarya96/Hierarchy-image-retrieval)
- **CUB-200-2011 Dataset**: [Caltech-UCSD Birds](http://www.vision.caltech.edu/datasets/cub_200_2011/)

## Hierarchy Statistics

- **Total nodes**: 421
- **Species (1-200)**: 200 bird species
- **Taxonomy (201-421)**: Orders, families, genera
- **Max tree depth**: ~10 levels

## Requirements

- Python 3.6+ (standard library only)
- Modern web browser (for HTML visualization)

## Regenerate Data

```bash
python generate_hierarchy.py
```

Then refresh the HTML page in your browser.
