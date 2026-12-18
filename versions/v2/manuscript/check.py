"""Finite checks for the displayed twin graphs and binary control inputs."""

from itertools import combinations


def connect(graph, left, right):
    graph[left].add(right)
    graph[right].add(left)


def witness(size):
    base_size = (size - 1) // 2
    base = [set()]
    while len(base) < base_size:
        old_size = len(base)
        base = [set(range(old_size + 1)) - row - {vertex}
                for vertex, row in enumerate(base)] + [set(range(old_size))]
    graph = [set() for _ in range(size)]
    for left, right in combinations(range(base_size), 2):
        if right in base[left]:
            for left_side in range(2):
                for right_side in range(2):
                    connect(graph, 2 * left + left_side, 2 * right + right_side)
    for vertex in range(1, base_size):
        if len(base[vertex]) >= (base_size + 1) // 2:
            connect(graph, 2 * vertex, 2 * vertex + 1)
    for root in (0, 1):
        connect(graph, 2 * base_size, root)
    if size % 2 == 0:
        for vertex in range(size - 1):
            connect(graph, size - 1, vertex)
    return graph


def laplacian(graph):
    return [[len(row) if i == j else -int(j in row)
             for j in range(len(graph))] for i, row in enumerate(graph)]


def characteristic(matrix, prime):
    size = len(matrix)
    traces = [0]
    power = [[int(i == j) for j in range(size)] for i in range(size)]
    for _ in range(size):
        columns = list(zip(*power))
        power = [[sum(a * b for a, b in zip(row, col)) % prime
                  for col in columns] for row in matrix]
        traces.append(sum(power[i][i] for i in range(size)) % prime)
    coeffs = [1]
    for degree in range(1, size + 1):
        total = sum(coeffs[degree - i] * traces[i] for i in range(1, degree + 1))
        coeffs.append(-total * pow(degree, -1, prime) % prime)
    return coeffs[::-1]


def remainder(dividend, divisor, prime):
    residue = dividend[:]
    inverse = pow(divisor[-1], -1, prime)
    while len(residue) >= len(divisor):
        factor = residue[-1] * inverse % prime
        start = len(residue) - len(divisor)
        for offset, value in enumerate(divisor):
            residue[start + offset] = (residue[start + offset] - factor * value) % prime
        while residue and not residue[-1]:
            residue.pop()
    return residue


def squarefree_mod_prime(coeffs, prime):
    derivative = [degree * coeffs[degree] % prime for degree in range(1, len(coeffs))]
    while derivative:
        coeffs, derivative = derivative, remainder(coeffs, derivative, prime)
    return len(coeffs) == 1


def check_graph(graph):
    size = len(graph)
    reached = {0}
    frontier = [0]
    while frontier:
        new = graph[frontier.pop()] - reached
        frontier.extend(new)
        reached.update(new)
    assert len(reached) == size
    twins = [(left, right) for left, right in combinations(range(size), 2)
             if graph[left] - {right} == graph[right] - {left}]
    assert len(twins) == (size - 1) // 2
    return twins


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for left_index, left_value in enumerate(left):
        for right_index, right_value in enumerate(right):
            result[left_index + right_index] += left_value * right_value
    return result


def check_small_orders():
    examples = {
        3: ([(0, 1), (0, 2)], [0, 1, 3], [1]),
        4: ([(0, 1), (0, 2), (0, 3), (1, 2)], [0, 1, 3, 4], [1]),
        5: ([(0, 2), (0, 3), (1, 2), (1, 3), (0, 4), (1, 4), (2, 3)],
            [0, 2, 3, 4, 5], [1]),
        6: ([(0, 2), (0, 3), (0, 4), (0, 5), (1, 4), (1, 5)],
            [0, 1, 2, 3], [4, -6, 1]),
    }
    prime = 1009
    for size, (edges, roots, factor) in examples.items():
        graph = [set() for _ in range(size)]
        for left, right in edges:
            connect(graph, left, right)
        twins = check_graph(graph)
        for root in roots:
            factor = multiply(factor, [-root, 1])
        matrix = laplacian(graph)
        assert characteristic(matrix, prime) == [value % prime for value in factor]
        assert squarefree_mod_prime(characteristic(matrix, prime), prime)
        print(f"n={size:2d}: connected, {len(twins)} twin pairs, squarefree mod {prime}")
    print("Scope: the four displayed examples at orders 3 through 6.")


def controllable_mod_prime(matrix, indicator, prime):
    size = len(matrix)
    basis = {}
    column = indicator[:]
    for _ in range(size):
        residual = column[:]
        for pivot, vector in sorted(basis.items()):
            scale = residual[pivot]
            residual = [(value - scale * entry) % prime
                        for value, entry in zip(residual, vector)]
        pivot = next((index for index, value in enumerate(residual) if value), None)
        if pivot is None:
            return False
        inverse = pow(residual[pivot], -1, prime)
        basis[pivot] = [value * inverse % prime for value in residual]
        column = [sum(entry * value for entry, value in zip(row, column)) % prime
                  for row in matrix]
    return True


def main():
    check_small_orders()
    for size in range(7, 25):
        graph = witness(size)
        actual = check_graph(graph)
        count = (size - 1) // 2
        assert actual == [(2 * i, 2 * i + 1) for i in range(count)]
        matrix = laplacian(graph)
        selected = {left for left, _ in actual}
        indicator = [int(vertex in selected) for vertex in range(size)]
        for prime in (1009, 1013, 1019, 1021, 1031, 1033):
            if (squarefree_mod_prime(characteristic(matrix, prime), prime)
                    and controllable_mod_prime(matrix, indicator, prime)):
                print(f"n={size:2d}: connected, {count:2d} twin pairs, squarefree and controllable mod {prime}")
                break
        else:
            raise AssertionError(f"No simultaneous modular certificates found for n={size}")
    print("Scope: one explicit graph and binary input per order 7 through 24.")


if __name__ == "__main__":
    main()
