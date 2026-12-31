# Solving quadratics by factoring

A **quadratic equation** has the form `ax^2 + bx + c = 0`. When you can write the left side as a product of two factors, like `(x + 2)(x + 3) = 0`, the **zero product property** tells you that one of the factors must be zero. If a product equals zero, at least one factor equals zero.

So from `(x + 2)(x + 3) = 0` you get `x + 2 = 0` or `x + 3 = 0`, giving the two solutions `x = -2` and `x = -3`.

## How to factor

For `x^2 + bx + c = 0` (the leading number is 1), find two numbers that **multiply to c** and **add to b**.

- `x^2 - x - 6 = 0` — numbers that multiply to -6 and add to -1 are 2 and -3.
  Factors: `(x + 2)(x - 3) = 0`

If there is no constant term (`c = 0`), factor out `x`:
`x^2 + 5x = 0` → `x(x + 5) = 0` → `x = -5` or `x = 0`.

If the leading number is greater than 1, use the **ac method**. For `ax^2 + bx + c = 0`:

1. Multiply `a` and `c`.
2. Find two numbers that multiply to `a*c` and add to `b`.
3. Split the middle term using those two numbers.
4. Group and factor by grouping.

**Example: `2x^2 + 7x + 3 = 0`**

```
2x^2 + 7x + 3 = 0
a = 2, b = 7, c = 3
a * c = 6
```

Find two numbers that multiply to 6 and add to 7: **1 and 6**.

```
2x^2 + 1x + 6x + 3 = 0    Split the middle term
(2x^2 + 1x) + (6x + 3) = 0   Group
x(2x + 1) + 3(2x + 1) = 0    Factor each group
(2x + 1)(x + 3) = 0          Factor out the common binomial
```

This gives the same factors as the Level 3 example.

## Level 1: No constant term

    x^2 + 5x = 0
    x(x + 5) = 0           Factor out x
    x = 0 or x + 5 = 0     Zero product property
    x = -5 or x = 0        Solve each one

## Level 2: Leading coefficient 1

    x^2 + 5x + 6 = 0
    (x + 3)(x + 2) = 0     Find two numbers that multiply to 6 and add to 5
    x + 3 = 0 or x + 2 = 0 Zero product property
    x = -3 or x = -2       Solve each one

## Level 3: Leading coefficient greater than 1

    2x^2 + 7x + 3 = 0
    (x + 3)(2x + 1) = 0    Factors with numbers on the x terms
    x + 3 = 0 or 2x + 1 = 0 Zero product property
    x = -3 or x = -1/2     Solve each one

## Check your answer

Put each solution back into the original equation. For `x = -3` and `x = -2` in `x^2 + 5x + 6 = 0`:

    (-3)^2 + 5(-3) + 6 = 9 - 15 + 6 = 0
    (-2)^2 + 5(-2) + 6 = 4 - 10 + 6 = 0

Both equal 0, so both are right.

## How to type an answer

Type both solutions in any order, using any of these forms:

- `x = -3 or x = -2`
- `x = -2 or x = -3`
- `-3, -2`
- `-2, -3`
- `-3 and -2`
- `x = -1/2 or x = -3`
- `-1/2, -3`

For fractions, use `/` like `-1/2`. For decimals, use a dot like `-0.5`.