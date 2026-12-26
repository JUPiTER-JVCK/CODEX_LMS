# Outline: Maths for Machine Learning

This file is an outline for Step 2B. It is not the finished chapter. British spelling throughout.

Chapter identity: ID `ml-maths`, proposed title **Maths for Machine Learning: Vectors, Matrices and Gradients**.

---

## Goals

After this chapter the reader can:

- Treat a feature vector as an ordered list of numbers, compute its length, and interpret a dot product as “how aligned two directions are”.
- Multiply a matrix by a vector and say which output coordinate combines which inputs (rows of weights against a feature column).
- Read a simple derivative as “how fast the output changes when one input nudges”, and compute partial derivatives of a small polynomial by hand.
- Assemble partial derivatives into a **gradient** and take one step of gradient descent on a quadratic loss in two weights.
- Use NumPy for the above without treating it as a black box: `np.dot`, `@`, shapes, and why `(3,2) @ (2,)` yields `(3,)`.
- Enter `#ml-linear` already fluent in the notation used for perceptrons, logits and loss slopes.

---

## Position in the book

| Item | Value |
| --- | --- |
| Part | 10, Machine Learning (`mlearn`) |
| Proposed order | After `#ml`, immediately before `#ml-linear` |
| Reserved place | Matches “Vectors, Matrices and Derivatives” in `docs/restructure/PLAN.md` (Part 10, before `ml-linear`). |
| Neighbours | Before: `#ml` (splits, baselines, informal gradient intuition in `gradient-intuition`). After: `#ml-linear` (perceptron, logistic, softmax, Newton). |
| Level | **intermediate** (same part as neighbours; concrete numbers, not proof-heavy) |
| Planned chapter time | **160 minutes** (project extra). Inside the 160–180 band. |

```text
… → reliability → ml → ml-maths → ml-linear → ml-trees → …
```

---

## Prerequisites

Proposed `needs` (at most three):

1. `#ml` — features, labels, loss as “price of a mistake”, train/validation/test, informal slope in `gradient-intuition`.
2. `#stats` — mean, variance, notation for samples; optional link to normal distribution for least squares.
3. `#py-data` — lists of numbers, simple comprehensions; NumPy already appears in `#stats` runs.

`#datascience` is a link for plotting, not a `needs` slot. `#py-flow` stays on `#ml-linear` unless the lead moves it.

---

## What the book already covers (link, do not reteach)

| Where | Topic | This chapter |
| --- | --- | --- |
| `#ml/gradient-intuition` | One-parameter slope, step size too large | **Formal home** moves here for vectors and partials; `#ml` keeps the story about downtime prediction and links: “The symbols are developed in the next chapter.” |
| `#ml/fit` | Weighted sum, one update anatomy | Link; do not repeat the widget narrative. |
| `#ml-linear/perceptron` | Dot product as score | Prerequisites satisfied here; chapter opens assuming notation. |
| `#ml-linear/descent` | Walking downhill | Link from gradient descent section. |
| `#ml-linear/logistic` | Sigmoid, cross-entropy | Name them as “next chapter”; optional single sentence preview. |
| `#ml-neural` / `#ai-transformer` | Heavy linear algebra | Out of scope except one forward-looking sentence. |
| `#structures` | Lists, matrices as nested lists in Python | Link if matrix storage is mentioned. |

**One concept, one home:** partial derivatives and the gradient vector are **taught here**, not again in `#ml-linear` except in application.

---

## What this chapter is not

- Not a full linear algebra course (eigenvalues, SVD, rank–nullity proofs).
- Not multivariable calculus on manifolds; stop at polynomials, dot products, and matrix–vector multiply.
- Not implementation of full training loops (that is `#ml-linear` and `#ml-neural`).
- Not statistics (hypothesis tests stay in `#stats`).

---

## Sections and labs

Each major topic below includes a **small lab** as requested.

### 1. Opening: numbers as geometry (`vectors`)

- Feature vector as a point or arrow in 2D/3D; generalise to *n* dimensions without drawing.
- Addition, scalar multiplication, intuition for “same direction, different length”.
- **Lab `lab-mlmath-vectors`:** interactive add/subtract/scale two vectors in 2D; show components and length.

### 2. Length, distance and dot product (`dot`)

- Euclidean norm; dot product \(a \cdot b = \sum_i a_i b_i\); cosine similarity mentioned without deriving cos θ.
- “If the dot product is zero, the directions are orthogonal” — enough for perceptron geometry.
- **Lab `lab-mlmath-dot`:** drag two vectors; watch dot product sign flip when the angle passes 90°.

### 3. Matrices as tables of weights (`matrices`)

- Rows as equations, columns as features; shape `(m, n)`; transpose named, not emphasised.
- Matrix–vector multiply: each output row dots with the input.
- Connect to “one neuron per row” picture before `#ml-linear`.
- **Lab `lab-mlmath-matvec`:** adjust a 2×2 matrix and input vector; see output coordinates as bar chart.

### 4. NumPy shapes (`numpy`)

- `np.array`, `shape`, `dtype`; `@` and `np.dot`; broadcasting only as far as adding a bias vector to rows.
- **Runnable:** small matrix times vector matches hand calculation.
- Common mistake: confusing `(n,)` with `(n, 1)`.
- **Lab `lab-mlmath-shapes`:** show two arrays, try `@` and `+`, and say whether the shapes fit. A wrong shape is refused, with the two shapes named. The lab runs in the page.

### 5. Derivatives in one variable (`derivative`)

- Derivative as instantaneous slope; powers, sums, constant multiple; no quotient rule required.
- Numerical check: \((f(x+h)-f(x))/h\) for small *h*.
- Link `#stats` if “rate of change” language appears there.
- **Lab `lab-mlmath-derivative`:** slider moves *x* along \(f(x)=x^2\); secant line approaches tangent; read slope at a point.

### 6. Partial derivatives (`partials`)

- Function of several weights; hold others fixed; notation \(\partial f / \partial w_j\).
- Example: \(f(w_0,w_1) = (w_0 x_0 + w_1 x_1 - y)^2\) for one data point.
- **Lab `lab-mlmath-partials`:** two sliders for \(w_0, w_1\); heat or contour of loss; show which partial pushes which way.

### 7. The gradient and one descent step (`gradient`)

- Gradient as the vector of partials; direction of steepest ascent; descent is minus gradient.
- Tie to `#ml/gradient-intuition` learning rate lesson: same formula, now in vector form.
- One step on two weights with fixed learning rate \(\eta\).
- **Lab `lab-mlmath-gradient`:** click “step”; ball moves downhill on a quadratic bowl; show \((w_0, w_1)\) and loss.

### 8. Putting it together for one example (`worked`)

- Linear prediction \(\hat{y} = w \cdot x + b\) with vector *w*; MSE on one or two points; compute gradient by hand then with NumPy.
- Bridge sentence to `#ml-linear`: “The next chapter trains this on many points and adds the threshold and sigmoid.”

### 9. Common mistakes (`common-mistakes`)

- Confusing derivative with the function value; wrong shape after `@`; updating bias with the wrong partial; forgetting to average over batch (name only).

### 10. Practice (`practice`)

See **Practice** below.

### 11. See it for real (`real`)

- Open a tiny CSV from the lab kit; form `X` and `y`; one gradient step in NumPy; compare loss before and after.
- Link `#datascience` for plotting optional.

### 12. Key terms and what comes next (`glossary-and-next-steps`)

- feature vector, dot product, matrix, partial derivative, gradient, learning rate.
- Next: `#ml-linear`.

---

## Labs summary

| Lab ID | Section | Topic |
| --- | --- | --- |
| `lab-mlmath-vectors` | `vectors` | Vector geometry |
| `lab-mlmath-dot` | `dot` | Dot product |
| `lab-mlmath-matvec` | `matrices` | Matrix–vector |
| `lab-mlmath-shapes` | `numpy` | Array shapes |
| `lab-mlmath-derivative` | `derivative` | Single-variable slope |
| `lab-mlmath-partials` | `partials` | Partials on a loss surface |
| `lab-mlmath-gradient` | `gradient` | One gradient descent step |

Seven labs, including array shapes in the NumPy section.

---

## Practice

Proposed practice IDs (not present in baseline):

| ID | Kind | Title |
| --- | --- | --- |
| `mlmath-ex-dot` | Exercise (py) | Dot product by hand and with NumPy |
| `mlmath-ex-shape` | Exercise (py) | Predict `shape` after `@` |
| `mlmath-ex-partial` | Exercise (py) | Partial derivatives of a quadratic |
| `mlmath-ex-step` | Exercise (py) | One gradient descent step on two weights |
| `mlmath-check` | Checkpoint | Norms, shapes, direction of descent |
| `mlmath-project` | Project | Fit a line with manual gradient steps |

Project: start from two points, implement loss and gradient in plain Python/NumPy, stop after loss drops below a threshold, plot path (optional).

---

## Time budget

Target **160 minutes**:

| Item | Count | Minutes |
| ---: | ---: | ---: |
| Prose | ~8,000 words | 40 |
| Code | ~70 lines | 12 |
| Runnable | 5 | 2.5 |
| Labs | 7 | 35 |
| Python exercises | 4 | 48 |
| Checkpoint | 1 | 1 |
| Project | 1 | 35 (stated on project) |

---

## Sources

- Strang, *Introduction to Linear Algebra* (chapters on vectors and matrix multiplication) — geometric intuition.
- [NumPy basics](https://numpy.org/doc/stable/user/basics.html) — `shape`, `dot`, `@`.
- [3Blue1Brown, Essence of linear algebra](https://www.youtube.com/playlist?list=PLZHQObOWTQDOMyeVKRmMCrD1V1sFJ-NLV) — optional “See also” for visual learners (no dependency on video in exercises).
- Goodfellow, Bengio & Courville, *Deep Learning*, §2.3–2.6 — notation alignment for gradient (conceptual level only).
- Book-internal: `#ml` `gradient-intuition` RUN blocks — keep numeric examples consistent where possible.

---

## Open questions for Gotti

1. **`#ml` surgery:** Should Step 2B shorten `gradient-intuition` to a teaser and move the formalism here, or leave the full intuitive section and accept brief overlap?
2. **`needs` on `#ml-linear`:** Add `ml-maths` and drop `py-flow` from `needs`, or keep three slots as `ml`, `ml-maths`, `stats` only?
3. **Chapter time:** Aim for 160+ minutes (may require another exercise or terminal task) to match expand chapter norms.
4. **Proofs:** Any appetite for showing why the gradient points uphill (one paragraph proof sketch) or stay purely operational?

---

## Proposed new IDs

| ID | Kind |
| --- | --- |
| `ml-maths` | Chapter |
| `mlmath-ex-dot` | Exercise |
| `mlmath-ex-shape` | Exercise |
| `mlmath-ex-partial` | Exercise |
| `mlmath-ex-step` | Exercise |
| `mlmath-check` | Checkpoint |
| `mlmath-project` | Project |
| `lab-mlmath-vectors` | Lab |
| `lab-mlmath-dot` | Lab |
| `lab-mlmath-matvec` | Lab |
| `lab-mlmath-shapes` | Lab |
| `lab-mlmath-derivative` | Lab |
| `lab-mlmath-partials` | Lab |
| `lab-mlmath-gradient` | Lab |

Section IDs: `vectors`, `dot`, `matrices`, `numpy`, `derivative`, `partials`, `gradient`, `worked`, `common-mistakes`, `practice`, `real`, `glossary-and-next-steps`.