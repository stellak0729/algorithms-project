"""Method 03 — Quadtree: 원이 몰린 영역만 더 잘게 4분할한다.

구성
  - 노드 안의 원 수가 용량(capacity)을 넘으면 4개의 자식으로 나눈다(최대 깊이 max_depth).
  - 원의 경계 상자가 자식 하나에 완전히 들어가면 자식으로 내려보내고,
    자식 경계선에 걸치면 부모 노드에 남긴다.
    (경계선에 '닿기만' 해도 부모에 남긴다 → 서로 다른 형제 노드의 원끼리는 절대 충돌하지 않는다.)

검색
  - 같은 노드 안의 원끼리는 모두 후보.
  - 노드에 남은 원은 자기 경계 상자와 겹치는 자손 노드의 원들과만 후보.
  - 이렇게 하면 모든 후보 쌍이 정확히 한 번만 만들어지므로 중복 제거 집합이 필요 없다.

기대 복잡도: 생성 O(N log N), 검색은 분포가 고르면 대략 O(N log N + K)
약점: 경계에 걸쳐 부모에 남는 원이 많아지면(큰 원, 밀집 분포) 부모 원이 자손 전체와 비교되어 느려진다.
"""

from src.collision import Stats, collide


class _Node:
    __slots__ = ("x0", "y0", "x1", "y1", "depth", "items", "children")

    def __init__(self, x0, y0, x1, y1, depth):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.depth = depth
        self.items = []        # 이 노드에 보관된 원 인덱스
        self.children = None   # 분할 후 자식 4개: [좌하, 우하, 좌상, 우상] (y가 큰 쪽이 위)


def _child_index(node, box):
    """상자가 들어갈 자식 노드를 찾는다.
    분할선에 걸치거나 닿으면 None을 반환해 부모 노드에 남긴다.
    """
    mx = (node.x0 + node.x1) / 2
    my = (node.y0 + node.y1) / 2

    if box[2] < mx:
        col = 0
    elif box[0] > mx:
        col = 1
    else:
        return None

    if box[3] < my:
        row = 0
    elif box[1] > my:
        row = 1
    else:
        return None

    return row * 2 + col

def _overlaps(node, box):
    return not (box[2] < node.x0 or box[0] > node.x1 or box[3] < node.y0 or box[1] > node.y1)


class _Tree:
    def __init__(self, boxes, capacity, max_depth):
        self.boxes = boxes
        self.capacity = capacity
        self.max_depth = max_depth
        x0 = min(b[0] for b in boxes)
        y0 = min(b[1] for b in boxes)
        side = max(max(b[2] for b in boxes) - x0, max(b[3] for b in boxes) - y0) or 1.0
        self.root = _Node(x0, y0, x0 + side, y0 + side, 0)
        for idx in range(len(boxes)):
            self._insert(self.root, idx)

    def _insert(self, node, idx):
        while node.children is not None:
            ci = _child_index(node, self.boxes[idx])
            if ci is None:
                node.items.append(idx)      # 경계에 걸침 → 부모에 보관
                return
            node = node.children[ci]
        node.items.append(idx)
        if len(node.items) > self.capacity and node.depth < self.max_depth:
            self._split(node)

    def _split(self, node):
        mx = (node.x0 + node.x1) / 2
        my = (node.y0 + node.y1) / 2
        d = node.depth + 1
        node.children = [
            _Node(node.x0, node.y0, mx, my, d), _Node(mx, node.y0, node.x1, my, d),
            _Node(node.x0, my, mx, node.y1, d), _Node(mx, my, node.x1, node.y1, d),
        ]
        old, node.items = node.items, []
        for idx in old:
            ci = _child_index(node, self.boxes[idx])
            if ci is None:
                node.items.append(idx)
            else:
                self._insert(node.children[ci], idx)

    def info(self):
        """노드 수, 실제 최대 깊이, 내부(부모) 노드에 남은 원 수."""
        nodes = depth = held = 0
        stack = [self.root]
        while stack:
            nd = stack.pop()
            nodes += 1
            depth = max(depth, nd.depth)
            if nd.children is not None:
                held += len(nd.items)
                stack.extend(nd.children)
        return nodes, depth, held


def quadtree(circles, capacity=8, max_depth=8):
    """충돌하는 모든 원 쌍을 찾는다.

    circles:   [(x, y, r), ...]
    capacity:  노드 용량 (실험에서는 8 / 16)
    max_depth: 최대 깊이 (실험에서는 8)
    반환:      (pairs, stats)
               stats = {"candidates", "checks", "nodes", "depth", "parent_held"}
                 parent_held — 경계에 걸쳐 내부 노드에 남은 원 수
    """
    stats = Stats()
    pairs = set()
    if not circles:
        r = stats.as_dict()
        r.update(nodes=0, depth=0, parent_held=0)
        return pairs, r

    boxes = [(x - r, y - r, x + r, y + r) for x, y, r in circles]
    tree = _Tree(boxes, capacity, max_depth)

    def check(i, j):
        stats.candidates += 1
        stats.checks += 1
        if collide(circles[i], circles[j]):
            pairs.add((i, j) if i < j else (j, i))

    def query(node, i, box):
        # 원 i(조상 노드에 보관됨)와 이 서브트리 원들 비교 — 겹치지 않는 노드는 통째로 건너뜀
        if not _overlaps(node, box):
            return
        for j in node.items:
            check(i, j)
        if node.children is not None:
            for ch in node.children:
                query(ch, i, box)

    stack = [tree.root]
    while stack:
        node = stack.pop()
        items = node.items
        m = len(items)
        for p in range(m - 1):                 # 같은 노드 안
            for q in range(p + 1, m):
                check(items[p], items[q])
        if node.children is not None:
            for i in items:                    # 부모에 남은 원 vs 자손
                box = boxes[i]
                for ch in node.children:
                    query(ch, i, box)
            stack.extend(node.children)

    result = stats.as_dict()
    nodes, depth, held = tree.info()
    result.update(nodes=nodes, depth=depth, parent_held=held)
    return pairs, result
