"""Variant B — E-Ticarət Platformasında Məhsul Axtarışı və Çeşidləmə Mühərriki.

Bütün əsas alqoritmlər (Insertion / Merge / Quick Sort, ayrı zəncirli heş cədvəli,
BST) hazır kitabxana funksiyalarından (`list.sort()`, `sorted()`, `heapq`, `bisect`)
istifadə edilmədən sıfırdan yazılıb. Heş cədvəli Lab 4-dəki ayrı zəncirli sxemanın
(poly hash + MAD) ümumi (key, value) variantıdır.
"""

import random
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Məhsul modeli və test datası
# ---------------------------------------------------------------------------

@dataclass
class Product:
    product_id: int
    name: str
    price: int
    rating: float


BRANDS = [
    "Nexa", "Voltis", "PrimeX", "Orbita", "Zenka",
    "TechMax", "Lumina", "CoreLine", "Aurora", "BakuDigital",
]

CATEGORIES = [
    "Smartfon", "Noutbuk", "Planşet", "Qulaqlıq", "Ağıllı saat",
    "Kamera", "Oyun konsolu", "Monitor", "Klaviatura", "Siçan",
    "Güc bankı", "Wi-Fi router",
]


def generate_products(count, seed=None, min_price=5, max_price=2000):
    """Sabit seed ilə təkrarlanan məhsul siyahısı yaradır."""
    rng = random.Random(seed)
    products = []
    for index in range(count):
        products.append(Product(
            product_id=index + 1,
            name="%s %s %05d" % (rng.choice(BRANDS), rng.choice(CATEGORIES), 10001 + index),
            price=rng.randint(min_price, max_price),
            rating=round(rng.uniform(1.0, 5.0), 1),
        ))
    return products


# ---------------------------------------------------------------------------
# Çeşidləmə alqoritmləri (hamısı orijinal siyahını dəyişmir, yeni siyahı qaytarır)
# ---------------------------------------------------------------------------

def insertion_sort(items, key=None):
    """Hər elementi qonşu dəyişmələrlə soldakı yerinə aparır — stabil, O(N^2).

    Yalnız ciddi böyük qonşudla dəyişmə edildiyi üçün bərabər açarların
    nisbi sırası qorunur.
    """
    result = list(items)
    keys = [(key(item) if key is not None else item) for item in result]
    for i in range(1, len(result)):
        j = i
        while j > 0 and keys[j - 1] > keys[j]:
            keys[j - 1], keys[j] = keys[j], keys[j - 1]
            result[j - 1], result[j] = result[j], result[j - 1]
            j -= 1
    return result


def merge_sort(items, key=None):
    """Böl və birləşdir — stabil, Θ(N·log N)."""
    # (element, achdar) cütləri ilə işləyirik ki, key bir dəfən hesablansın
    pairs = [(item, (key(item) if key is not None else item)) for item in items]
    _merge_sort_range(pairs, 0, len(pairs))
    return [item for item, _ in pairs]


def _merge_sort_range(pairs, start, end):
    if end - start <= 1:
        return
    middle = (start + end) // 2
    _merge_sort_range(pairs, start, middle)
    _merge_sort_range(pairs, middle, end)
    _merge(pairs, start, middle, end)


def _merge(pairs, start, middle, end):
    left = pairs[start:middle]
    right = pairs[middle:end]
    i = j = 0
    k = start
    while i < len(left) and j < len(right):
        # `<=` sol tərəfi üstün tutur — buna görə çeşidləmə stabildir
        if left[i][1] <= right[j][1]:
            pairs[k] = left[i]
            i += 1
        else:
            pairs[k] = right[j]
            j += 1
        k += 1
    while i < len(left):
        pairs[k] = left[i]
        i += 1
        k += 1
    while j < len(right):
        pairs[k] = right[j]
        j += 1
        k += 1


def quick_sort(items, key=None):
    """Lomuto bölgəsi, sonuncu element pivot — iterativ (rekursiya limiti yoxdur).

    Qeyd: stabil deyil — bərabər açarlı elementlərin nisbi sırası pozula bilər.
    """
    keys = [(key(item) if key is not None else item) for item in items]
    result = list(items)
    stack = [(0, len(result) - 1)]
    while stack:
        low, high = stack.pop()
        if low >= high:
            continue
        pivot_index = _partition(result, keys, low, high)
        stack.append((low, pivot_index - 1))
        stack.append((pivot_index + 1, high))
    return result


def _partition(items, keys, low, high):
    pivot = keys[high]
    store = low
    for i in range(low, high):
        if keys[i] <= pivot:
            keys[store], keys[i] = keys[i], keys[store]
            items[store], items[i] = items[i], items[store]
            store += 1
    keys[store], keys[high] = keys[high], keys[store]
    items[store], items[high] = items[high], items[store]
    return store


SORT_ALGORITHMS = {
    "insertion": insertion_sort,
    "merge": merge_sort,
    "quick": quick_sort,
}


# ---------------------------------------------------------------------------
# Yoxlama köməkçiləri (testlər və benchmark üçün)
# ---------------------------------------------------------------------------

def is_sorted_by(items, key=None):
    for index in range(1, len(items)):
        previous = key(items[index - 1]) if key is not None else items[index - 1]
        current = key(items[index]) if key is not None else items[index]
        if previous > current:
            return False
    return True


def is_stable(original, ordered, key=None):
    """Bərabər açarlı elementlərin orijinal sırası pozulmayıbsa True."""
    if len(original) != len(ordered):
        return False
    first_seen = {}
    for index, item in enumerate(original):
        first_seen.setdefault(id(item), index)
    last_key = None
    last_pos = -1
    for item in ordered:
        item_key = key(item) if key is not None else item
        position = first_seen[id(item)]
        if item_key == last_key and position < last_pos:
            return False
        last_key = item_key
        last_pos = position
    return True


def contains_same_items(first, second):
    """İki siyahı eyni obyektlərdən (sayı ilə) ibarətdirmi?"""
    if len(first) != len(second):
        return False
    remaining = list(first)
    for item in second:
        for index, candidate in enumerate(remaining):
            if candidate is item:
                remaining.pop(index)
                break
        else:
            return False
    return True


# ---------------------------------------------------------------------------
# Ayrı zəncirli heş cədvəli (Lab 4 sxemasının (key, value) variantı)
# ---------------------------------------------------------------------------

def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    divisor = 3
    while divisor * divisor <= n:
        if n % divisor == 0:
            return False
        divisor += 2
    return True


def next_prime(n):
    while not is_prime(n):
        n += 1
    return n


class SeparateChainingHash:
    """Poly hash (a=37) + MAD sıxma, zəncirlərlə kolliziya həlli, avtomatik rehash."""

    def __init__(self, initial_size=11):
        self._n = next_prime(initial_size)
        self._p = next_prime(initial_size * 10 + 7)
        self._a = 37
        self._b = 11
        self._count = 0
        self._table = [[] for _ in range(self._n)]

    @staticmethod
    def poly_hash_code(key, a=37):
        code = 0
        for ch in key:
            code = code * a + ord(ch)
        return code

    def _index(self, key):
        code = self.poly_hash_code(key, self._a)
        return ((self._a * code + self._b) % self._p) % self._n

    def insert(self, key, value):
        bucket = self._table[self._index(key)]
        for stored_key, _ in bucket:
            if stored_key == key:
                return False
        bucket.append((key, value))
        self._count += 1
        if self.load_factor() >= 1.0:
            self._rehash(next_prime(2 * self._n))
        return True

    def find(self, key):
        for stored_key, value in self._table[self._index(key)]:
            if stored_key == key:
                return value
        return None

    def remove(self, key):
        bucket = self._table[self._index(key)]
        for index, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                bucket.pop(index)
                self._count -= 1
                if self._n > 11 and self.load_factor() < 0.25:
                    self._rehash(max(11, next_prime(self._n // 2)))
                return True
        return False

    def load_factor(self):
        return self._count / self._n if self._n else 0.0

    def table_size(self):
        return self._n

    def size(self):
        return self._count

    def chain_lengths(self):
        return [len(bucket) for bucket in self._table]

    def _rehash(self, new_n):
        old_table = self._table
        self._n = new_n
        self._p = next_prime(new_n * 10 + 7)
        self._count = 0
        self._table = [[] for _ in range(new_n)]
        for bucket in old_table:
            for key, value in bucket:
                self.insert(key, value)


# ---------------------------------------------------------------------------
# İkili axtarış ağacı (qiymət açarı üzrə)
# ---------------------------------------------------------------------------

class BSTNode:
    __slots__ = ("key", "values", "left", "right")

    def __init__(self, key, value):
        self.key = key
        self.values = [value]
        self.left = None
        self.right = None


class BinarySearchTree:
    """Eyni açarlı dəyərlər bir düyündə siyahı şəklində saxlanılır."""

    def __init__(self):
        self._root = None
        self._nodes = 0
        self._values = 0

    def __len__(self):
        return self._values

    def insert(self, key, value):
        if self._root is None:
            self._root = BSTNode(key, value)
            self._nodes += 1
            self._values += 1
            return
        node = self._root
        while True:
            if key == node.key:
                node.values.append(value)
                self._values += 1
                return
            branch = "left" if key < node.key else "right"
            child = getattr(node, branch)
            if child is None:
                setattr(node, branch, BSTNode(key, value))
                self._nodes += 1
                self._values += 1
                return
            node = child

    def find(self, key):
        node = self._root
        while node is not None:
            if key == node.key:
                return list(node.values)
            node = node.left if key < node.key else node.right
        return None

    def contains(self, key):
        return self.find(key) is not None

    def min_key(self):
        node = self._root
        if node is None:
            return None
        while node.left is not None:
            node = node.left
        return node.key

    def max_key(self):
        node = self._root
        if node is None:
            return None
        while node.right is not None:
            node = node.right
        return node.key

    def inorder(self):
        output = []
        stack = []
        node = self._root
        while node is not None or stack:
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            output.append((node.key, list(node.values)))
            node = node.right
        return output

    def range_query(self, low, high):
        """[low, high] aralığına düşən (açar, dəyərlər) cütləri — artan sıra ilə.

        `low`-dan kiçik açarlı alt ağaclarına tam enmir, `high`-dan böyük açar
        görünəndə dayanır — ona görə yalnız diapazona yaxın düyünlər gəzilir.
        """
        output = []
        stack = []
        node = self._root
        while node is not None or stack:
            while node is not None:
                if node.key < low:
                    node = node.right
                else:
                    stack.append(node)
                    node = node.left
            if not stack:
                break
            node = stack.pop()
            if node.key > high:
                break
            output.append((node.key, list(node.values)))
            node = node.right
        return output

    def height(self):
        if self._root is None:
            return 0
        level = [self._root]
        depth = 0
        while level:
            depth += 1
            level = [child for node in level
                     for child in (node.left, node.right) if child is not None]
        return depth

    def node_count(self):
        return self._nodes


# ---------------------------------------------------------------------------
# Kataloq mühərriki — strukturları bir yerdə birləşdirir
# ---------------------------------------------------------------------------

class ProductCatalog:
    """Məhsullar: siyahıda + heş cədvəlində (ad üzrə) + BST-də (qiymət üzrə)."""

    def __init__(self):
        self._items = []
        self._by_name = SeparateChainingHash()
        self._by_price = BinarySearchTree()

    def __len__(self):
        return len(self._items)

    def add_product(self, product):
        if self._by_name.find(product.name) is not None:
            return False
        self._items.append(product)
        self._by_name.insert(product.name, product)
        self._by_price.insert(product.price, product)
        return True

    def all_products(self):
        return list(self._items)

    def find_by_name(self, name):
        return self._by_name.find(name)

    def search_by_price_range(self, low, high):
        found = []
        for _, values in self._by_price.range_query(low, high):
            found.extend(values)
        return found

    def min_price(self):
        return self._by_price.min_key()

    def max_price(self):
        return self._by_price.max_key()

    def sort_by_price(self, algorithm="merge"):
        if algorithm not in SORT_ALGORITHMS:
            raise ValueError("Naməlum alqoritm: %s" % algorithm)
        return SORT_ALGORITHMS[algorithm](self._items, key=lambda p: p.price)

    def sort_by_rating(self, algorithm="merge"):
        if algorithm not in SORT_ALGORITHMS:
            raise ValueError("Naməlum alqoritm: %s" % algorithm)
        return SORT_ALGORITHMS[algorithm](self._items, key=lambda p: -p.rating)


if __name__ == "__main__":
    catalog = ProductCatalog()
    for product in generate_products(10, seed=1):
        catalog.add_product(product)

    print("Kataloqda məhsul sayı:", len(catalog))
    print("Ən ucuz qiymət:", catalog.min_price(), "AZN")
    print("Ən bahalı qiymət:", catalog.max_price(), "AZN")

    sample = catalog.all_products()[0]
    print("Ad üzrə axtarış:", catalog.find_by_name(sample.name).name)

    print("Qiyməti 100–300 AZN olan məhsullar:")
    for product in catalog.search_by_price_range(100, 300):
        print("  ", product.name, "—", product.price, "AZN")

    print("Qiymət üzrə ilk 5 (merge sort):")
    for product in catalog.sort_by_price("merge")[:5]:
        print("  ", product.price, "AZN —", product.name)
