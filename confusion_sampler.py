#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUB-200-2011 Confusion Category Sampler
=======================================
Samples confusing bird categories based on taxonomic hierarchy distance.

Usage:
    python confusion_sampler.py <class_id> [--difficulty 0.5] [--num 3]
    
Examples:
    python confusion_sampler.py 73                    # Sample for Blue Jay (default difficulty 0.5)
    python confusion_sampler.py 73 --difficulty 1.0  # Hardest: most similar categories
    python confusion_sampler.py 73 --difficulty 0.0  # Random sampling
    python confusion_sampler.py 73 --num 5           # Sample 5 confusing categories
"""

import json
import random
import argparse
import os
from collections import defaultdict


class HierarchySampler:
    """Samples confusing categories based on taxonomic hierarchy."""
    
    def __init__(self, hierarchy_file=None):
        """Initialize sampler with hierarchy data."""
        if hierarchy_file is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            hierarchy_file = os.path.join(base_dir, 'hierarchy_data.json')
        
        with open(hierarchy_file, 'r', encoding='utf-8') as f:
            self.tree = json.load(f)
        
        # Build lookup structures
        self.node_to_parent = {}  # node_id -> parent_id
        self.node_to_depth = {}   # node_id -> depth from root
        self.node_to_name = {}    # node_id -> display name
        self.species_ids = []     # List of species (1-200)
        
        self._build_index(self.tree, parent_id=None, depth=0)
        self.max_depth = max(self.node_to_depth.values())
        
        # Precompute ancestors for each node
        self.node_to_ancestors = {}
        for node_id in self.node_to_parent:
            self.node_to_ancestors[node_id] = self._get_ancestors(node_id)
    
    def _build_index(self, node, parent_id, depth):
        """Recursively build node index from tree."""
        node_id = node['id']
        self.node_to_parent[node_id] = parent_id
        self.node_to_depth[node_id] = depth
        self.node_to_name[node_id] = node.get('display_name', node.get('name', str(node_id)))
        
        if node_id >= 1 and node_id <= 200:
            self.species_ids.append(node_id)
        
        for child in node.get('children', []):
            self._build_index(child, node_id, depth + 1)
    
    def _get_ancestors(self, node_id):
        """Get list of ancestors from node to root."""
        ancestors = []
        current = node_id
        while current is not None:
            ancestors.append(current)
            current = self.node_to_parent.get(current)
        return ancestors
    
    def get_lca_depth(self, id1, id2):
        """
        Get depth of Lowest Common Ancestor (LCA).
        Higher depth = more similar (closer in taxonomy).
        """
        ancestors1 = set(self.node_to_ancestors.get(id1, []))
        ancestors2 = self.node_to_ancestors.get(id2, [])
        
        for ancestor in ancestors2:
            if ancestor in ancestors1:
                return self.node_to_depth.get(ancestor, 0)
        return 0
    
    def get_similarity(self, id1, id2):
        """
        Compute similarity between two species (0 to 1).
        Based on LCA depth normalized by max depth.
        Higher = more similar.
        """
        if id1 == id2:
            return 1.0
        lca_depth = self.get_lca_depth(id1, id2)
        # Normalize by max possible LCA depth
        return lca_depth / self.max_depth
    
    def sample_confusions(self, class_id, difficulty=0.5, num_samples=3, seed=None):
        """
        Sample confusing categories for a given class.
        
        Args:
            class_id: Input class ID (1-200)
            difficulty: 0.0 = random, 1.0 = most similar (hardest)
            num_samples: Number of confusing categories to return
            seed: Random seed for reproducibility
            
        Returns:
            List of (class_id, class_name, similarity) tuples
        """
        if seed is not None:
            random.seed(seed)
        
        if class_id < 1 or class_id > 200:
            raise ValueError(f"class_id must be 1-200, got {class_id}")
        
        difficulty = max(0.0, min(1.0, difficulty))
        
        # Get all other species
        candidates = [s for s in self.species_ids if s != class_id]
        
        # Compute similarities
        similarities = [(s, self.get_similarity(class_id, s)) for s in candidates]
        
        # Compute sampling weights based on difficulty
        # difficulty=0: uniform weights
        # difficulty=1: weight proportional to similarity
        weights = []
        for s, sim in similarities:
            # Use exponential scaling for difficulty effect
            # At difficulty=0, all weights equal
            # At difficulty=1, weights strongly favor similar items
            if difficulty == 0:
                weight = 1.0
            else:
                # Scale similarity to amplify differences
                # Higher difficulty = more emphasis on similarity
                weight = (sim ** (difficulty * 5)) + (1 - difficulty) * 0.1
            weights.append(weight)
        
        # Normalize weights
        total_weight = sum(weights)
        weights = [w / total_weight for w in weights]
        
        # Sample without replacement
        num_samples = min(num_samples, len(candidates))
        
        # Weighted sampling without replacement
        sampled = []
        remaining_candidates = list(zip(candidates, similarities, weights))
        
        for _ in range(num_samples):
            if not remaining_candidates:
                break
            
            # Extract current weights and normalize
            current_weights = [w for _, _, w in remaining_candidates]
            total = sum(current_weights)
            current_weights = [w / total for w in current_weights]
            
            # Sample one
            r = random.random()
            cumsum = 0
            for i, (cand, (_, sim), _) in enumerate(remaining_candidates):
                cumsum += current_weights[i]
                if r <= cumsum:
                    sampled.append((cand, self.node_to_name.get(cand, str(cand)), sim))
                    remaining_candidates.pop(i)
                    break
        
        # Sort by similarity (descending) for display
        sampled.sort(key=lambda x: x[2], reverse=True)
        
        return sampled
    
    def get_class_name(self, class_id):
        """Get display name for a class."""
        return self.node_to_name.get(class_id, f"Class {class_id}")
    
    def get_taxonomy_path(self, class_id):
        """Get taxonomy path from root to class."""
        ancestors = self.node_to_ancestors.get(class_id, [])
        path = []
        for anc in reversed(ancestors):
            if anc != class_id:  # Exclude self
                name = self.node_to_name.get(anc, '')
                # Extract just the taxonomy name (before the count)
                if ' (' in name:
                    name = name.split(' (')[0]
                path.append(name)
        return path


def main():
    parser = argparse.ArgumentParser(
        description='Sample confusing bird categories based on taxonomic hierarchy.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s 73                     # Blue Jay, default difficulty 0.5
  %(prog)s 73 -d 1.0              # Hardest: most similar to Blue Jay
  %(prog)s 73 -d 0.0              # Random sampling
  %(prog)s 1 -n 5 -d 0.8          # 5 hard confusions for Black-footed Albatross
  %(prog)s 73 -q                  # Quiet mode: output "74 75 107" only
        """
    )
    parser.add_argument('class_id', type=int, help='Input class ID (1-200)')
    parser.add_argument('-d', '--difficulty', type=float, default=0.5,
                        help='Difficulty 0.0-1.0 (0=random, 1=most similar)')
    parser.add_argument('-n', '--num', type=int, default=3,
                        help='Number of confusing categories to sample')
    parser.add_argument('-s', '--seed', type=int, default=None,
                        help='Random seed for reproducibility')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Show detailed taxonomy information')
    parser.add_argument('-q', '--quiet', action='store_true',
                        help='Quiet mode: output space-separated IDs only')
    
    args = parser.parse_args()
    
    # Initialize sampler
    sampler = HierarchySampler()
    
    # Sample confusions
    confusions = sampler.sample_confusions(
        args.class_id, 
        difficulty=args.difficulty,
        num_samples=args.num,
        seed=args.seed
    )
    
    # Quiet mode: output IDs only
    if args.quiet:
        print(' '.join(str(cid) for cid, _, _ in confusions))
        return
    
    # Normal output
    input_name = sampler.get_class_name(args.class_id)
    
    print(f"\n{'='*60}")
    print(f"Input Class: {input_name}")
    print(f"Difficulty: {args.difficulty:.1f} (0=random, 1=hardest)")
    print(f"{'='*60}")
    
    if args.verbose:
        path = sampler.get_taxonomy_path(args.class_id)
        print(f"Taxonomy: {' > '.join(path[-4:]) if len(path) > 4 else ' > '.join(path)}")
        print()
    
    print(f"\nSampled {len(confusions)} Confusing Categories:")
    print("-" * 60)
    
    for i, (cid, name, sim) in enumerate(confusions, 1):
        sim_bar = '█' * int(sim * 10) + '░' * (10 - int(sim * 10))
        print(f"  {i}. {name}")
        print(f"     Similarity: [{sim_bar}] {sim:.2f}")
        
        if args.verbose:
            path = sampler.get_taxonomy_path(cid)
            shared = []
            input_path = sampler.get_taxonomy_path(args.class_id)
            for p in path:
                if p in input_path:
                    shared.append(p)
            if shared:
                print(f"     Shared taxonomy: {' > '.join(shared[-3:])}")
        print()
    
    print("=" * 60)


if __name__ == '__main__':
    main()
