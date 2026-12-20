"""Variant B — 17 test ssenarisi (unit + edge case).

İşə salma:  cd src/part2/tests && python tests.py
Bütün testlər assert əsaslıdır; təsadüfi verilenler sabit seed ilə generasiya
olunur — hər işə salmada eyni nəticəni verir.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from main import (SORT_ALGORITHMS, BinarySearchTree, Product, ProductCatalog,
                  SeparateChainingHash, contains_same_items, generate_products,
                  insertion_sort, is_sorted_by, is_stable, merge_sort, quick_sort)


def make_products(pairs):
    return [Product(product_id=index + 1, name="Məhsul %d" % (index + 1),
                    price=price, rating=rating)
            for index, (price, rating) in enumerate(pairs)]


def price_key(product):
    return product.price


# --- Çeşidləmə: sərhəd halları ------------------------------------------------

def test_sorting_empty_list():
    assert insertion_sort([]) == []
    assert merge_sort([]) == []
    assert quick_sort([]) == []
    assert insertion_sort([], key=price_key) == []
    assert merge_sort([], key=price_key) == []
    assert quick_sort([], key=price_key) == []


def test_sorting_single_element():
    for algorithm in SORT_ALGORITHMS.values():
        assert algorithm([42]) == [42]
        assert algorithm([42], key=lambda item: item) == [42]


def test_sorting_duplicate_keys():
    products = make_products([(7, 3.1), (4, 2.2), (7, 4.0), (4, 3.3), (7, 2.5), (4, 1.0)])
    for algorithm in SORT_ALGORITHMS.values():
        result = algorithm(products, key=price_key)
        assert is_sorted_by(result, key=price_key)
        assert contains_same_items(products, result)
        assert [p.price for p in result] == [4, 4, 4, 7, 7, 7]


def test_sorting_negative_and_zero_values():
    data = [5, -4, 0, 11, -9, 3, 0, -1]
    for algorithm in SORT_ALGORITHMS.values():
        assert algorithm(data) == [-9, -4, -1, 0, 0, 3, 5, 11]


def test_sorting_already_sorted_input():
    data = [2, 4, 6, 8, 10, 12, 14]
    for algorithm in SORT_ALGORITHMS.values():
        assert algorithm(data) == data


def test_sorting_reverse_sorted_input():
    data = [14, 12, 10, 8, 6, 4, 2]
    for algorithm in SORT_ALGORITHMS.values():
        assert algorithm(data) == [2, 4, 6, 8, 10, 12, 14]


# --- Stabillik -----------------------------------------------------------------

def test_insertion_sort_stable():
    products = make_products([(5, 1.1), (9, 4.4), (5, 2.2), (5, 3.3), (9, 1.5)])
    result = insertion_sort(products, key=price_key)
    assert is_stable(products, result, key=price_key)
    assert [p.rating for p in result if p.price == 5] == [1.1, 2.2, 3.3]
    assert [p.rating for p in result if p.price == 9] == [4.4, 1.5]


def test_merge_sort_stable():
    products = make_products([(5, 1.1), (9, 4.4), (5, 2.2), (5, 3.3), (9, 1.5)])
    result = merge_sort(products, key=price_key)
    assert is_stable(products, result, key=price_key)
    assert [p.rating for p in result if p.price == 5] == [1.1, 2.2, 3.3]
    assert [p.rating for p in result if p.price == 9] == [4.4, 1.5]


def test_quick_sort_stability_not_guaranteed():
    products = make_products([(2, 4.0), (2, 3.0), (1, 2.0)])
    result = quick_sort(products, key=price_key)
    assert is_sorted_by(result, key=price_key)
    assert contains_same_items(products, result)
    assert not is_stable(products, result, key=price_key)


def test_all_sort_algorithms_agree():
    products = generate_products(300, seed=99)
    reference_keys = None
    for name, algorithm in SORT_ALGORITHMS.items():
        result = algorithm(products, key=price_key)
        assert is_sorted_by(result, key=price_key)
        assert contains_same_items(products, result)
        keys = [p.price for p in result]
        if reference_keys is None:
            reference_keys = keys
        else:
            assert keys == reference_keys


def test_stability_helper():
    a = make_products([(1, 3.0), (2, 4.0), (2, 5.0)])
    assert is_stable(a, [a[0], a[1], a[2]], key=price_key)
    swapped = [a[0], a[2], a[1]]
    assert not is_stable(a, swapped, key=price_key)
    assert is_stable([1, 2, 3], [1, 2, 3])


# --- Heş cədvəli -----------------------------------------------------------------

def test_hash_table_operations():
    table = SeparateChainingHash(11)
    assert table.find("yoxdur") is None
    assert table.remove("yoxdur") is False

    assert table.insert("kamera", 1) is True
    assert table.insert("monitor", 2) is True
    assert table.insert("kamera", 3) is False
    assert table.size() == 2
    assert table.find("kamera") == 1
    assert table.find("monitor") == 2

    assert table.remove("kamera") is True
    assert table.find("kamera") is None
    assert table.size() == 1

    big = SeparateChainingHash(11)
    names = ["məhsul-%d" % index for index in range(300)]
    for index, name in enumerate(names):
        assert big.insert(name, index) is True
    assert big.size() == 300
    assert big.load_factor() <= 1.0
    for index, name in enumerate(names):
        assert big.find(name) == index
    assert max(big.chain_lengths()) < 10


# --- BST -------------------------------------------------------------------------

def test_bst_basic_operations():
    tree = BinarySearchTree()
    assert len(tree) == 0
    assert tree.find(25) is None
    assert tree.contains(25) is False
    assert tree.min_key() is None
    assert tree.max_key() is None
    assert tree.height() == 0
    assert tree.inorder() == []
    assert tree.range_query(0, 100) == []

    tree.insert(25, "kök")
    assert tree.height() == 1
    assert tree.min_key() == 25
    assert tree.max_key() == 25
    assert tree.find(25) == ["kök"]

    for key, value in [(12, "sol"), (37, "sağ"), (6, "sol-sol"), (18, "sol-sağ"),
                       (30, "sağ-sol"), (42, "sağ-sağ")]:
        tree.insert(key, value)
    assert tree.height() == 3
    assert [key for key, _ in tree.inorder()] == [6, 12, 18, 25, 30, 37, 42]
    assert [key for key, _ in tree.range_query(12, 37)] == [12, 18, 25, 30, 37]
    assert tree.range_query(13, 36) == [(18, ["sol-sağ"]), (25, ["kök"]), (30, ["sağ-sol"])]


def test_bst_duplicate_keys():
    tree = BinarySearchTree()
    first = Product(1, "A", 120, 4.0)
    second = Product(2, "B", 120, 3.0)
    third = Product(3, "C", 120, 2.0)
    other = Product(4, "D", 260, 1.0)
    tree.insert(first.price, first)
    tree.insert(second.price, second)
    tree.insert(third.price, third)
    tree.insert(other.price, other)
    assert len(tree) == 4
    assert tree.find(120) == [first, second, third]
    assert tree.min_key() == 120
    assert tree.max_key() == 260


def test_bst_height_random_vs_sorted():
    rng = random.Random(19)
    keys = rng.sample(range(100000), 400)
    random_tree = BinarySearchTree()
    for key in keys:
        random_tree.insert(key, key)
    sorted_tree = BinarySearchTree()
    for key in merge_sort(keys):
        sorted_tree.insert(key, key)
    assert sorted_tree.height() == 400
    assert random_tree.height() < 100


# --- Kataloq ----------------------------------------------------------------------

def test_catalog_integration():
    catalog = ProductCatalog()
    assert len(catalog) == 0
    assert catalog.find_by_name("yoxdur") is None

    products = generate_products(500, seed=4)
    for product in products:
        assert catalog.add_product(product) is True
    assert catalog.add_product(products[0]) is False
    assert len(catalog) == 500

    probe = products[77]
    assert catalog.find_by_name(probe.name) is probe
    assert catalog.find_by_name("Belə məhsul yoxdur") is None

    low, high = 200, 600
    ranged = catalog.search_by_price_range(low, high)
    expected = [p for p in products if low <= p.price <= high]
    assert len(ranged) == len(expected)
    assert contains_same_items(expected, ranged)
    assert is_sorted_by(ranged, key=price_key)

    prices = merge_sort([p.price for p in products])
    assert catalog.min_price() == prices[0]
    assert catalog.max_price() == prices[-1]

    for name in SORT_ALGORITHMS:
        result = catalog.sort_by_price(name)
        assert is_sorted_by(result, key=price_key)
        assert contains_same_items(products, result)
    stable_result = catalog.sort_by_price("merge")
    assert is_stable(catalog.all_products(), stable_result, key=price_key)


def test_catalog_unknown_algorithm():
    catalog = ProductCatalog()
    try:
        catalog.sort_by_price("bubble")
        assert False
    except ValueError:
        assert True


def run_tests():
    tests = [value for name, value in sorted(globals().items())
             if name.startswith("test_") and callable(value)]
    passed = 0
    for test in tests:
        try:
            test()
            print("PASS: %s" % test.__name__)
            passed += 1
        except AssertionError as error:
            print("FAIL: %s %s" % (test.__name__, error))
    print("%d / %d test uğurla keçdi" % (passed, len(tests)))
    return passed == len(tests)


if __name__ == "__main__":
    raise SystemExit(0 if run_tests() else 1)
