# PRGuard review

1 Python file(s) · 3 added lines · 2 findings · 0 model calls


### `cart.py:1` · `Shared default`

**Suggestion**  `Use None and allocate the collection inside the function.`

**Regression test**  `Call twice without the argument and check for leaked state.`

### `cart.py:3` · `In-place sort`

**Suggestion**  `If this is a list, use sorted(items) to return a value.`

**Regression test**  `Assert the result contains the ordered elements.`
