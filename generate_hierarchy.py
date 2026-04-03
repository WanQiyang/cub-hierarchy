#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUB-200-2011 Hierarchy Tree Generator
=====================================
Generates a hierarchical JSON structure for visualizing the 200 bird species
in the CUB-200-2011 dataset with bilingual (English/Chinese) labels.

Data sources (from GitHub):
- classes_wikispecies_hierarchy.txt: Wikispecies taxonomy mapping (cvjena/semantic-embeddings)
- cub_parent_child.txt: Parent-child relationships (vaishwarya96/Hierarchy-image-retrieval)

Output:
- hierarchy_data.json: Tree structure for D3.js visualization

Usage:
    python generate_hierarchy.py
"""

import json
from collections import defaultdict
import os

# =============================================================================
# EMBEDDED DATA: Taxonomy translations (English -> Chinese)
# =============================================================================
TAXONOMY_TRANSLATIONS = {
    # Orders (目)
    "Passeriformes": "雀形目", "Charadriiformes": "鸻形目", "Piciformes": "啄木鸟目",
    "Cuculiformes": "鹃形目", "Coraciiformes": "佛法僧目", "Gaviiformes": "潜鸟目",
    "Suliformes": "鲣鸟目", "Pelecaniformes": "鹈形目", "Podicipediformes": "鸊鷉目",
    "Anseriformes": "雁形目", "Caprimulgiformes": "夜鹰目", "Trochiliformes": "蜂鸟目",
    # Suborders (亚目)
    "Passeri": "鸣禽亚目", "Tyranni": "阔嘴亚目", "Alcae": "海雀亚目", "Lari": "鸥亚目",
    # Superfamilies (总科)
    "Passeroidea": "雀总科",
    # Families (科)
    "Cuculidae": "杜鹃科", "Tyrannidae": "霸鹟科", "Gaviidae": "潜鸟科",
    "Diomedeidae": "信天翁科", "Ptilonorhynchidae": "园丁鸟科", "Podicipedidae": "鸊鷉科",
    "Vireonidae": "绿鹃科", "Alcedinidae": "翠鸟科", "Trochilidae": "蜂鸟科",
    "Picidae": "啄木鸟科", "Alcidae": "海雀科", "Laridae": "鸥科", "Sternidae": "燕鸥科",
    "Fringillidae": "燕雀科", "Cardinalidae": "红雀科", "Icteridae": "拟鹂科",
    "Parulidae": "森莺科", "Corvidae": "鸦科", "Hirundinidae": "燕科",
    "Certhiidae": "旋木雀科", "Sittidae": "鳾科", "Troglodytidae": "鹪鹩科",
    "Mimidae": "嘲鸫科", "Sturnidae": "椋鸟科", "Bombycillidae": "太平鸟科",
    "Phalacrocoracidae": "鸬鹚科", "Fregatidae": "军舰鸟科", "Pelecanidae": "鹈鹕科",
    "Procellariidae": "鹱科", "Anatidae": "鸭科", "Caprimulgidae": "夜鹰科",
    "Stercorariidae": "贼鸥科", "Emberizidae": "鹀科", "Passerellidae": "雀鹀科",
    # Genera (属)
    "Phoebastria": "信天翁属", "Phoebetria": "乌信天翁属", "Crotophaga": "犀鹃属",
    "Aethia": "海雀属", "Cerorhinca": "角嘴海雀属", "Euphagus": "拟鹂属",
    "Agelaius": "红翅鸫属", "Xanthocephalus": "黄头鹂属", "Dolichonyx": "稻鹂属",
    "Passerina": "蓝鵐属", "Cardinalis": "主红雀属", "Ailuroedus": "猫鸟属",
    "Dumetella": "灰嘲鸫属", "Icteria": "黄胸鹀属", "Pipilo": "斑唧鹀属",
    "Caprimulgus": "夜鹰属", "Phalacrocorax": "鸬鹚属", "Molothrus": "牛鹂属",
    "Certhia": "旋木雀属", "Corvus": "鸦属", "Coccyzus": "美洲鹃属",
    "Leucosticte": "朱雀属", "Haemorhous": "紫朱雀属", "Colaptes": "扑翅䴕属",
    "Empidonax": "姬霸鹟属", "Myiarchus": "冠霸鹟属", "Contopus": "绿霸鹟属",
    "Tyrannus": "王霸鹟属", "Pyrocephalus": "朱霸鹟属", "Fregata": "军舰鸟属",
    "Fulmarus": "暴风鹱属", "Anas": "鸭属", "Spinus": "金翅雀属",
    "Carduelis": "金翅雀属", "Quiscalus": "拟八哥属", "Podiceps": "鸊鷉属",
    "Setophaga": "林莺属", "Geothlypis": "地莺属", "Vermivora": "虫莺属",
    "Cardellina": "红脸森莺属", "Vireo": "绿鹃属", "Megaceryle": "冠鱼狗属",
    "Chloroceryle": "绿鱼狗属", "Ceryle": "斑鱼狗属", "Selasphorus": "红蜂鸟属",
    "Calypte": "安娜蜂鸟属", "Archilochus": "红喉蜂鸟属", "Colibri": "紫耳蜂鸟属",
    "Picoides": "啄木鸟属", "Melanerpes": "梯啄木鸟属", "Dryocopus": "黑啄木鸟属",
    "Sphyrapicus": "吸汁啄木鸟属", "Gavia": "潜鸟属", "Stercorarius": "贼鸥属",
    "Cyanocitta": "冠蓝鸦属", "Aphelocoma": "灌丛鸦属", "Cyanocorax": "绿鸦属",
    "Zonotrichia": "带鹀属", "Nucifraga": "星鸦属", "Sitta": "鳾属",
    "Icterus": "黄鹂属", "Troglodytes": "鹪鹩属", "Thryomanes": "贝氏鹪鹩属",
    "Cistothorus": "沼泽鹪鹩属", "Campylorhynchus": "仙人掌鹪鹩属",
    "Toxostoma": "矢嘲鸫属", "Mimus": "嘲鸫属", "Sturnus": "椋鸟属",
    "Bombycilla": "太平鸟属", "Tachycineta": "树燕属", "Petrochelidon": "崖燕属",
    "Hirundo": "家燕属", "Riparia": "沙燕属", "Pelecanus": "鹈鹕属",
    "Aechmophorus": "䴙䴘属", "Podilymbus": "小䴙䴘属", "Sturnella": "草地鹨属",
    "Anthus": "鹨属", "Chordeiles": "夜鹰属", "Fratercula": "海鹦属",
    "Cepphus": "海鸠属", "Larus": "鸥属", "Pagophila": "象牙鸥属",
    "Rissa": "三趾鸥属", "Thalasseus": "凤头燕鸥属", "Sterna": "燕鸥属",
    "Chlidonias": "浮鸥属", "Geococcyx": "走鹃属", "Lanius": "伯劳属",
    "Spizella": "雀鹀属", "Spizelloides": "美洲树雀属", "Passerella": "狐雀属",
    "Melospiza": "歌雀属", "Ammodramus": "草雀属", "Passerculus": "稀树草雀属",
    "Passer": "麻雀属", "Junco": "灯草鹀属", "Piranga": "唐加拉雀属",
    "Protonotaria": "蛋白森莺属", "Parkesia": "北水鸫属", "Lophodytes": "冠秋沙鸭属",
    "Mergus": "秋沙鸭属",
    # Misc
    "Aves": "鸟纲", "Higher taxon": "高级分类单元", "Taxonomic group": "分类群",
    "Parent of": "父级", "Clade": "演化支",
}

# =============================================================================
# EMBEDDED DATA: CUB-200 Bird Chinese Names
# =============================================================================
BIRD_CHINESE_NAMES = {
    1: "黑脚信天翁", 2: "黑背信天翁", 3: "乌信天翁", 4: "沟嘴犀鹃",
    5: "凤头海雀", 6: "小海雀", 7: "长嘴海雀", 8: "角嘴海雀",
    9: "布氏拟鹂", 10: "红翅黑鹂", 11: "锈色黑鹂", 12: "黄头黑鹂",
    13: "稻鹂", 14: "靛蓝彩鹀", 15: "丽色彩鹀", 16: "彩鹀",
    17: "主红雀", 18: "斑猫鸟", 19: "灰嘲鸫", 20: "黄胸鹀",
    21: "东方唧鹀", 22: "卡罗莱纳夜鹰", 23: "布氏鸬鹚", 24: "红脸鸬鹚",
    25: "海鸬鹚", 26: "青铜牛鹂", 27: "辉牛鹂", 28: "褐旋木雀",
    29: "美洲鸦", 30: "鱼鸦", 31: "黑嘴美洲鹃", 32: "红树林美洲鹃",
    33: "黄嘴美洲鹃", 34: "灰头朱雀", 35: "紫朱雀", 36: "北扑翅䴕",
    37: "阿卡迪亚霸鹟", 38: "冠霸鹟", 39: "小霸鹟", 40: "橄榄侧霸鹟",
    41: "剪尾霸鹟", 42: "朱霸鹟", 43: "黄腹霸鹟", 44: "军舰鸟",
    45: "暴风鹱", 46: "赤膀鸭", 47: "美洲金翅雀", 48: "欧洲金翅雀",
    49: "船尾拟八哥", 50: "黑颈鸊鷉", 51: "角鸊鷉", 52: "斑嘴鸊鷉",
    53: "西鸊鷉", 54: "蓝彩鹀", 55: "黄昏彩鹀", 56: "松彩鹀",
    57: "玫胸彩鹀", 58: "鸽海鸠", 59: "加州鸥", 60: "灰翅鸥",
    61: "黑尾鸥", 62: "银鸥", 63: "象牙鸥", 64: "环嘴鸥",
    65: "黑背鸥", 66: "西鸥", 67: "安娜蜂鸟", 68: "红喉蜂鸟",
    69: "棕煌蜂鸟", 70: "绿紫耳蜂鸟", 71: "长尾贼鸥", 72: "中贼鸥",
    73: "冠蓝鸦", 74: "佛罗里达灌丛鸦", 75: "绿鸦", 76: "暗眼灯草鹀",
    77: "热带王霸鹟", 78: "灰王霸鹟", 79: "斑鱼狗", 80: "绿鱼狗",
    81: "斑翡翠", 82: "冠鱼狗", 83: "白胸翡翠", 84: "红脚三趾鸥",
    85: "角百灵", 86: "太平洋潜鸟", 87: "绿头鸭", 88: "西草地鹨",
    89: "冠秋沙鸭", 90: "红胸秋沙鸭", 91: "嘲鸫", 92: "夜鹰",
    93: "星鸦", 94: "白胸鳾", 95: "巴尔的摩黄鹂", 96: "橙头黄鹂",
    97: "果园黄鹂", 98: "斯氏黄鹂", 99: "灶鸟", 100: "褐鹈鹕",
    101: "白鹈鹕", 102: "西绿霸鹟", 103: "黑头霸鹟", 104: "美洲鹨",
    105: "三声夜鹰", 106: "角海鹦", 107: "渡鸦", 108: "白颈渡鸦",
    109: "美洲林莺", 110: "走鹃", 111: "大灰伯劳", 112: "灰伯劳",
    113: "贝氏雀鹀", 114: "黑喉雀", 115: "布氏雀鹀", 116: "削雀鹀",
    117: "灰雀鹀", 118: "家麻雀", 119: "田雀鹀", 120: "狐雀",
    121: "蝗雀", 122: "哈氏雀鹀", 123: "亨氏雀鹀", 124: "勒氏雀鹀",
    125: "林肯雀鹀", 126: "尖尾雀鹀", 127: "稀树草雀", 128: "海滨雀鹀",
    129: "歌雀", 130: "美洲树雀", 131: "陵雀", 132: "白冠雀鹀",
    133: "白喉雀鹀", 134: "丽椋鸟", 135: "沙燕", 136: "家燕",
    137: "崖燕", 138: "树燕", 139: "猩红唐加拉雀", 140: "夏唐加拉雀",
    141: "北极燕鸥", 142: "黑浮鸥", 143: "红燕鸥", 144: "普通燕鸥",
    145: "凤头燕鸥", 146: "福氏燕鸥", 147: "小燕鸥", 148: "绿尾唧鹀",
    149: "褐矢嘲鸫", 150: "鼠灰矢嘲鸫", 151: "黑头绿鹃", 152: "蓝头绿鹃",
    153: "费城绿鹃", 154: "红眼绿鹃", 155: "莺绿鹃", 156: "白眼绿鹃",
    157: "黄喉绿鹃", 158: "栗胁林莺", 159: "黑白森莺", 160: "黑喉蓝林莺",
    161: "蓝翅林莺", 162: "加拿大林莺", 163: "角蜂林莺", 164: "蔚蓝林莺",
    165: "栗侧林莺", 166: "金翅林莺", 167: "黑头林莺", 168: "肯塔基林莺",
    169: "木兰林莺", 170: "哀林莺", 171: "黄腰林莺", 172: "纳氏林莺",
    173: "橙冠林莺", 174: "棕榈林莺", 175: "松林莺", 176: "草原林莺",
    177: "蛋白森莺", 178: "斯氏林莺", 179: "田纳西林莺", 180: "威尔逊林莺",
    181: "蠕虫森莺", 182: "黄林莺", 183: "北水鸫", 184: "路易斯安那水鸫",
    185: "波西米亚太平鸟", 186: "雪松太平鸟", 187: "美洲三趾啄木鸟",
    188: "冠红啄木鸟", 189: "红腹啄木鸟", 190: "红冠啄木鸟",
    191: "红头啄木鸟", 192: "绒啄木鸟", 193: "贝氏鹪鹩", 194: "仙人掌鹪鹩",
    195: "卡罗莱纳鹪鹩", 196: "家鹪鹩", 197: "沼泽鹪鹩", 198: "岩鹪鹩",
    199: "冬鹪鹩", 200: "黄喉地莺",
}


def load_data_files(base_dir):
    """Load taxonomy and parent-child data from source files."""
    # Load Wikispecies taxonomy (nodes 1-383)
    classes = {}
    wiki_file = os.path.join(base_dir, 'classes_wikispecies_hierarchy.txt')
    with open(wiki_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                parts = line.split(' ', 1)
                if len(parts) == 2:
                    classes[int(parts[0])] = parts[1]
    
    # Load CUB common names
    cub_classes = {}
    cub_file = os.path.join(base_dir, '..', 'classes.txt')
    with open(cub_file, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split(' ', 1)
            if len(parts) == 2:
                class_id = int(parts[0])
                cub_classes[class_id] = parts[1].split('.')[-1].replace('_', ' ')
    
    # Load parent-child relationships
    parent_child = defaultdict(list)
    all_nodes = set()
    children_set = set()
    pc_file = os.path.join(base_dir, 'cub_parent_child.txt')
    with open(pc_file, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 2:
                parent_id, child_id = int(parts[0]), int(parts[1])
                parent_child[parent_id].append(child_id)
                all_nodes.add(parent_id)
                all_nodes.add(child_id)
                children_set.add(child_id)
    
    return classes, cub_classes, parent_child, all_nodes, children_set


def infer_missing_names(classes, parent_child, all_nodes):
    """Generate names for intermediate nodes (384-421) without official names."""
    def get_descendants(node_id, max_depth=10):
        descendants = []
        to_visit = [(node_id, 0)]
        visited = set()
        while to_visit:
            current, depth = to_visit.pop(0)
            if current in visited or depth > max_depth:
                continue
            visited.add(current)
            for child in parent_child.get(current, []):
                descendants.append(child)
                to_visit.append((child, depth + 1))
        return descendants

    for node_id in all_nodes:
        if node_id > 200 and node_id not in classes:
            children = parent_child.get(node_id, [])
            child_names = [(c, classes.get(c, '')) for c in children if c in classes]
            descendants = get_descendants(node_id)
            species_count = len([d for d in descendants if d <= 200])
            
            if child_names:
                families = [n for _, n in child_names if n.endswith('idae')]
                genera = [n for _, n in child_names if n and n[0].isupper() and 
                         not any(n.endswith(x) for x in ['idae', 'formes', 'oidea'])]
                if len(families) >= 2:
                    classes[node_id] = f"Higher taxon"
                elif len(genera) >= 2:
                    classes[node_id] = f"Higher taxon"
                elif len(child_names) == 1:
                    classes[node_id] = f"Parent of {child_names[0][1]}"
                else:
                    classes[node_id] = "Taxonomic group"
            else:
                classes[node_id] = f"Clade ({species_count} species)"


def get_chinese_name(en_name, node_id=None):
    """Get Chinese translation for a taxonomy name."""
    if node_id and node_id <= 200:
        return BIRD_CHINESE_NAMES.get(node_id, '')
    
    # Direct lookup
    if en_name in TAXONOMY_TRANSLATIONS:
        return TAXONOMY_TRANSLATIONS[en_name]
    
    # Try "Parent of X" pattern
    if en_name.startswith("Parent of "):
        child_name = en_name[10:]
        child_zh = TAXONOMY_TRANSLATIONS.get(child_name, child_name)
        return f"{child_zh}的父级"
    
    return ''


def build_tree(node_id, classes, cub_classes, parent_child, visited=None):
    """Recursively build tree structure."""
    if visited is None:
        visited = set()
    if node_id in visited:
        return None
    visited.add(node_id)
    
    # Get node name with bilingual labels
    if node_id in classes:
        en_name = classes[node_id]
        if node_id <= 200:
            common_name = cub_classes.get(node_id, en_name)
            zh_name = BIRD_CHINESE_NAMES.get(node_id, '')
            name = f"[{node_id:03d}] {common_name} / {zh_name}" if zh_name else f"[{node_id:03d}] {common_name}"
        else:
            zh_name = get_chinese_name(en_name)
            name = f"{en_name} / {zh_name}" if zh_name else en_name
    else:
        name = f"Node {node_id}"
    
    # Build children
    children = []
    for child_id in sorted(parent_child.get(node_id, [])):
        child_tree = build_tree(child_id, classes, cub_classes, parent_child, visited)
        if child_tree:
            children.append(child_tree)
    
    # Count species
    def count_species(node):
        if not node.get('children'):
            return 1 if node['id'] <= 200 else 0
        return sum(count_species(c) for c in node['children'])
    
    node = {'id': node_id, 'name': name, 'children': children}
    species_count = count_species(node)
    if species_count > 0:
        node['species_count'] = species_count
        node['display_name'] = f"{name} ({species_count})"
    else:
        node['display_name'] = name
    
    return node


def main():
    """Main function to generate hierarchy JSON."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    print("Loading data files...")
    classes, cub_classes, parent_child, all_nodes, children_set = load_data_files(base_dir)
    
    print("Inferring names for intermediate nodes...")
    infer_missing_names(classes, parent_child, all_nodes)
    
    print("Building tree structure...")
    root_nodes = all_nodes - children_set
    
    if len(root_nodes) == 1:
        root_id = list(root_nodes)[0]
        tree = build_tree(root_id, classes, cub_classes, parent_child)
    else:
        forest = [build_tree(r, classes, cub_classes, parent_child) for r in sorted(root_nodes)]
        tree = {'id': 0, 'name': 'CUB-200-2011 Birds / 鸟类', 'children': [t for t in forest if t],
                'species_count': 200, 'display_name': 'CUB-200-2011 Birds / 鸟类 (200)'}
    
    output_file = os.path.join(base_dir, 'hierarchy_data.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(tree, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Generated: {output_file}")
    print(f"   - Total nodes: {len(all_nodes)}")
    print(f"   - Species (1-200): 200")
    print(f"   - Taxonomy nodes (201-421): {len(all_nodes) - 200}")


if __name__ == '__main__':
    main()
