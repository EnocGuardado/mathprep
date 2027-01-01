# Functions

A **function** is a rule that gives exactly one result for each input. You write `f(x)` to mean "the result of the function `f` when the input is `x`." Read `f(2)` as "f of 2," not "f times 2."

## Substitute with brackets

When you put a number into a function, write it in brackets. This keeps the sign with the number.

    f(x) = x^2. Find f(-2).
    f(-2) = (-2)^2 = 4     The brackets make it (-2) squared.

A common mistake is to write `-2^2` without brackets. That means `-(2^2) = -4`, which is not `f(-2)`.

## Level 1: Evaluate a function

    f(x) = 2x^2 + 3x + 1. Find f(2).
    f(2) = 2(2)^2 + 3(2) + 1     Substitute 2 for x.
    f(2) = 8 + 6 + 1              Work out the powers and products.
    f(2) = 15                     Add and subtract from left to right.

## Level 2: Compose two functions

**Composition** means you use the result of one function as the input of another. Write `f(g(x))` and read it as "f of g of x." Start inside: work out `g(x)` first, then put that result into `f`.

    f(x) = 2x + 1, g(x) = x^2 - 3. Find f(g(2)).
    g(2) = (2)^2 - 3              Start inside: substitute 2 for x in g(x).
    g(2) = 1                       Work out g(2).
    f(1) = 2(1) + 1                Substitute the result into f(x).
    f(1) = 3                       Work out f(1).

Notice that the order matters: `f(g(2)) = 3` but `g(f(2))` is different.  
`f(2) = 2(2) + 1 = 5`, then `g(5) = 5^2 - 3 = 22`, so `g(f(2)) = 22`.

## Level 3: Use an inverse function

The **inverse** of `f` undoes what `f` does. `f^-1(7)` asks: which `x` gives 7? It does **not** mean `1 / f(7)`.

    f(x) = 3x - 5. Find f^-1(7).
    3x - 5 = 7       f^-1(7) is the x for which f(x) = 7. Write that equation.
    3x = 12          Add 5 to both sides.
    x = 4            Divide both sides by 3.

So `f^-1(7) = 4`. Check: `f(4) = 3(4) - 5 = 7`.

## Check your answer

For evaluation (level 1), work it out a second time and look closely at the signs.

    f(x) = 2x^2 + 3x + 1. Check f(2) = 15:
    2(2)^2 + 3(2) + 1 = 8 + 6 + 1 = 15    Matches.

For composition (level 2), work it out a second time and look closely at the signs. Remember that `g` comes first.

    f(x) = 2x + 1, g(x) = x^2 - 3. Check f(g(2)) = 3:
    g(2) = 2^2 - 3 = 1, then f(1) = 2(1) + 1 = 3    Matches.

Notice that the order matters: for the same functions, `f(g(2)) = 3` but `g(f(2))` is different:
    f(2) = 2(2) + 1 = 5, then g(5) = 5^2 - 3 = 22, so g(f(2)) = 22.

For inverse, put your `x` into the original function.

    f(x) = 3x - 5. Check f^-1(7) = 4:
    f(4) = 3(4) - 5 = 12 - 5 = 7           Gives the original 7.

## How to type an answer

Type the number only, or with `x =`:

- `15`
- `x = 4`
- `-3`
- `x = -3`

Every answer in this unit is a whole number.
