from more import *

blocks = [
    P('[Machine Learning Fundamentals](#ml) treated a model as a rule that turns measured features into a prediction, and it priced a mistake with a loss. The same chapter already followed one slope on a downtime model. This chapter gives those numbers a geometry. A row of features becomes a vector. A table of weights becomes a matrix. A slope in several directions becomes a gradient. The next chapter, [Linear Models from Scratch](#ml-linear), writes a perceptron score as a dot product and trains with gradient descent. It assumes the notation developed here.'),
    P('Nothing below is a full course in linear algebra or in calculus. The work stops at vectors, matrix–vector products, derivatives of small polynomials, and one step downhill. That is enough to read a weighted sum without treating NumPy as a black box, and enough to compute a gradient by hand before a library does it for you.'),
    P('The symbols in [the informal slope story](#ml/gradient-intuition) are developed here for more than one weight.'),
    H2('Vectors: numbers as geometry', 'vectors'),
    P('A **feature vector** is an ordered list of numbers that describe one example. Order matters. The pair `(vibration, temperature)` is a different measurement from `(temperature, vibration)`, even though the two lists hold the same values. In two dimensions you can draw the pair as a point, or as an arrow from the origin to that point. In ten dimensions you cannot draw it, and the arithmetic stays the same: ten ordered coordinates, still one example.'),
    P('Length, in this picture, is how far the point sits from the origin. Direction is which way the arrow points. Two arrows can share a direction and differ in length. A quiet machine and a loud one of the same type may produce feature vectors that point the same way, with the louder one farther from the origin. A model that only cares about the type of machine often cares about direction more than length. A model that predicts a physical quantity often cares about both.'),
    P('**Addition** of two vectors adds matching coordinates. The geometric reading is tip to tail: walk along the first arrow, then walk along the second, and the sum is the single arrow that reaches the same place. **Scalar multiplication** multiplies every coordinate by the same number. Multiplying by 2 keeps the direction and doubles the length. Multiplying by −1 keeps the length and reverses the direction. Multiplying by 0 collapses the arrow to the origin, which is the zero vector: no features, no direction.'),
    P('These two operations are enough to write a weighted sum. If `w` holds weights and `x` holds features, the combination `w[0]*x[0] + w[1]*x[1]` is already waiting for the next section. First, practise seeing a list as an arrow, and practise the two operations until the components and the picture agree.'),
    WIDGET('mlmathvectors', id='mlmath-vectors', title='Add, subtract and scale two arrows',
           about='Change or drag two vectors in the plane. Watch addition, subtraction and scaling, and read each length from the components.'),
    P('In the lab, set `a` to `(3, 1)` and `b` to `(1, 2)`. Addition lands at `(4, 3)`. Subtraction `a − b` lands at `(2, −1)`, which is the arrow from the tip of `b` to the tip of `a`. Scaling `a` by 2 lands at `(6, 2)`, on the same ray as `a`. If a length readout surprises you, compute the square root of the sum of squares by hand and compare.'),
    RUN('''
    a = [3.0, 1.0]
    b = [1.0, 2.0]
    print("a + b", [a[0] + b[0], a[1] + b[1]])
    print("2a", [2 * a[0], 2 * a[1]])
    print("length of a", round((a[0] ** 2 + a[1] ** 2) ** 0.5, 3))
    ''', 'a + b [4.0, 3.0]\n2a [6.0, 2.0]\nlength of a 3.162'),
    P('The page runner has the Python standard library. The same sums, written for NumPy, were run locally. NumPy stores the vector as an array, not as a Python list. Addition of two arrays of the same shape adds matching positions. Multiplying an array by a number scales every entry. `np.linalg.norm` is the Euclidean length used throughout this chapter. [Python Data Structures](#py-data) already held ordered collections; an array is that idea with arithmetic attached.'),
    FILE('vectors.py', '''
    import numpy as np

    a = np.array([3.0, 1.0])
    b = np.array([1.0, 2.0])
    print("a + b", a + b)
    print("2a", 2 * a)
    print("length of a", round(float(np.linalg.norm(a)), 3))
    '''),
    P('That local run printed `a + b [4. 3.]`, then `2a [6. 2.]`, then `length of a 3.162`. The values match the page run. The spacing of a printed array is NumPy’s, not a different sum.'),
    P('A third coordinate would be drawn as height. A tenth coordinate would not be drawn at all. Write the components anyway. Every later formula in this chapter is a statement about those components, and the picture is only a guide for the cases you can sketch. When a colleague says “this example is a point in feature space”, they mean this list, not a mysterious extra object.'),
    TABLE(['Operation', 'On components', 'On the picture'], [
        ['Add `a + b`', 'Add matching coordinates', 'Tip-to-tail walk'],
        ['Subtract `a − b`', 'Subtract matching coordinates', 'Arrow from `b` to `a`'],
        ['Scale `k a`', 'Multiply every coordinate by `k`', 'Same ray if `k > 0`, reversed if `k < 0`'],
        ['Length of `a`', 'Square root of the sum of squares', 'Distance from the origin'],
    ]),
    P('Keep one habit from the start: write the shape of every array you create. A feature vector with two numbers has shape `(2,)`. The comma matters. It says “one axis, length 2”. The next sections will refuse products when two shapes do not fit, and the refusal is easier to read if you already know how to say the shape aloud.'),
    P('Work one addition without a library. Let `a = (3, 1)` and `b = (1, 2)`. The sum is `(3+1, 1+2) = (4, 3)`. The length of the sum is the square root of `16 + 9 = 25`, which is 5. The length of `a` is about 3.162, and the length of `b` is about 2.236. The sum is shorter than the two lengths added together, because the arrows do not point the same way. Only when two arrows share a direction does `‖a + b‖` equal `‖a‖ + ‖b‖`. That triangle inequality is the geometric form of a fact you already know from walking: a detour is at least as long as the direct path.'),
    P('Subtraction is addition of a reversed arrow. `a − b = a + (−b) = (3−1, 1−2) = (2, −1)`. The length of that difference is the square root of `4 + 1`, about 2.236. If `a` and `b` were two machines, this length would be the distance between their feature points. A later nearest-neighbour rule compares such distances. Here the distance is only a length of a difference, and the arithmetic is ordinary subtraction followed by a norm.'),
    P('Scaling by a negative number is easy to misread on a sketch. `−0.5 a = (−1.5, −0.5)`. The length halves, and the arrow points into the opposite quadrant. A weight of −0.5 on a feature does the same thing inside a score: it keeps the feature’s information and reverses its vote. When a trained weight comes out negative, read it as a reverse vote, not as a broken measurement.'),
    RUN('''
    a = [3.0, 1.0]
    b = [1.0, 2.0]
    summed = [a[0] + b[0], a[1] + b[1]]
    diff = [a[0] - b[0], a[1] - b[1]]
    scaled = [-0.5 * a[0], -0.5 * a[1]]
    length = lambda v: (v[0] ** 2 + v[1] ** 2) ** 0.5
    print("sum", summed, "length", round(length(summed), 3))
    print("difference", diff, "length", round(length(diff), 3))
    print("scaled", scaled, "length", round(length(scaled), 3))
    ''', 'sum [4.0, 3.0] length 5.0\ndifference [2.0, -1.0] length 2.236\nscaled [-1.5, -0.5] length 1.581'),
    P('The plain-Python run uses no arrays. It is the same arithmetic. Prefer this loop while the vectors are short and you are still checking a definition. Move to NumPy when the same operation has to run on every row of a table. The definition does not change when the notation does.'),
    P('A unit vector is a vector scaled to length 1. Divide each coordinate of `a` by `‖a‖`. For `(3, 1)` that is about `(0.949, 0.316)`. The direction is unchanged. Many alignment scores quietly replace a vector by its unit vector so that a long measurement cannot dominate a short one. This chapter uses that idea only when it talks about cosine similarity. The labs keep the original lengths visible, because a feature’s size is often part of the meaning.'),
    P('If two examples differ only by a scale, their unit vectors agree. A vibration of 3 and a vibration of 6, with every other coordinate scaled the same way, become the same direction. Whether that is helpful depends on the question. Predicting a physical duration usually needs the size. Recognising a pattern that is merely louder often does not. Write down which of those questions you are asking before you normalise anything.'),
    H3('From one reading to a row of features'),
    P('A single vibration reading is a vector of length 1, which is a clumsy way to say “a number”. The moment a second sensor joins, the example is genuinely a vector. Adding a third sensor appends a coordinate. Nothing in addition or scaling cares how many coordinates there are, provided both vectors have the same length. If they do not, the lists do not describe the same kind of example, and the sum is refused rather than padded in silence.'),
    P('You will sometimes centre a batch of vectors by subtracting their mean, or scale them so that each coordinate has a similar spread. Those preprocessing steps live in [Machine Learning Fundamentals](#ml) and in [Probability and Statistics](#stats). Here it is enough to know that both steps are vector operations: subtract one vector from many, or divide coordinates by a length-like scale. The geometry does not change. The numbers become easier for a later training step to walk across.'),
    H2('Length, distance and the dot product', 'dot'),
    P('The **Euclidean norm**, written `‖a‖`, is the length of `a`. For two coordinates it is Pythagoras: the square root of `a[0]² + a[1]²`. For `n` coordinates it is the same recipe with `n` squares. Distance between two examples `a` and `b` is the length of `a − b`. Nearest-neighbour methods in the previous chapter compared examples with exactly this distance, even when they did not write the symbol.'),
    P('The **dot product** of two vectors of equal length multiplies matching coordinates and adds the products: `a · b = a[0]*b[0] + a[1]*b[1] + …`. In NumPy that is `np.dot(a, b)` or `a @ b` when both sides are one-dimensional. The number is a scalar. It is not a vector. If you expected an arrow and received a single number, you computed a dot product, not a sum of arrows.'),
    P('The useful reading is alignment. If both arrows point the same way, every product `a[i]*b[i]` tends to be positive and the sum is large and positive. If they point opposite ways, the products tend to be negative. If they are at right angles, the positive and negative contributions cancel and the dot product is zero. Two directions with dot product zero are **orthogonal**. A perceptron in the next chapter uses a dot product as a score: features that align with the weight vector score high, features orthogonal to it score zero, features that oppose it score negative.'),
    P('Cosine similarity is the dot product after both vectors have been scaled to length 1. It reports alignment without rewarding a long vector merely for being long. This chapter names that idea and does not derive the cosine formula. Length and the raw dot product are enough for the models that follow. When two documents or two sensor traces are compared later in the book, the same two ingredients return: a length, and a sum of products.'),
    WIDGET('mlmathdot', id='mlmath-dot', title='Watch the dot product change sign',
           about='Drag two arrows. Read the dot product, the angle, and whether the directions sit on the same side of a right angle.'),
    P('In the lab, place one arrow along the positive first axis and the other along the positive second axis. The dot product is zero and the angle is 90°. Swing the second arrow towards the first. The product becomes positive as soon as the angle drops below 90°. Swing it the other way, past 90°, and the product becomes negative. The sign flip is the whole lesson. A classifier that only looks at the sign of a score is asking which side of that right angle the example sits on, after the weight vector has been chosen.'),
    RUN('''
    pairs = [([3.0, 1.0], [1.0, 2.0]), ([1.0, 0.0], [0.0, 1.0]), ([2.0, 1.0], [-1.0, 2.0])]
    for a, b in pairs:
        print(a, b, float(sum(x * y for x, y in zip(a, b))))
    ''', '[3.0, 1.0] [1.0, 2.0] 5.0\n[1.0, 0.0] [0.0, 1.0] 0.0\n[2.0, 1.0] [-1.0, 2.0] 0.0'),
    P('Run this listing locally. The page runner cannot import NumPy. `np.dot` is the library form of the loop above.'),
    FILE('dots.py', '''
    import numpy as np

    a = np.array([3.0, 1.0])
    b = np.array([1.0, 2.0])
    print("dot", float(np.dot(a, b)))
    print("orthogonal", float(np.dot([2.0, 1.0], [-1.0, 2.0])))
    '''),
    P('That local run printed `dot 5.0` and `orthogonal 0.0`. The loop on the page printed the same two products.'),
    P('The first pair points into the same quadrant, and the product is 5. The second pair is a classic right angle. The third pair also has product 0, even though neither arrow lies on an axis: `2*(−1) + 1*2 = 0`. Orthogonality is about the products cancelling, not about the drawing looking like a letter L. Compute the products when the picture is crowded.'),
    P('Length and the dot product are related by `a · a = ‖a‖²`. That identity is a useful check. If you claim a length of 5 for a vector whose self-dot is 16, one of the two numbers is wrong. Distance uses the same identity: `‖a − b‖² = (a − b) · (a − b)`. Expanding that expression produces `‖a‖² + ‖b‖² − 2 a · b`. Two long vectors that point the same way are closer than two long vectors that point opposite ways. The middle term is the alignment.'),
    TABLE(['You computed', 'You received', 'A sensible next question'], [
        ['`a + b`', 'A vector', 'Where does the sum sit?'],
        ['`‖a‖`', 'A non-negative number', 'How far from the origin?'],
        ['`a · b`', 'A signed number', 'Do the directions agree?'],
        ['`‖a − b‖`', 'A non-negative number', 'How far apart are the examples?'],
    ]),
    P('A zero vector has length 0 and is orthogonal to every vector, including itself, because every product with zero is zero. It has no direction. Do not divide by its length to form a cosine. In data, a zero feature vector is an example with every measurement at the origin of the chosen units. After centring, that can be an average example. Before centring, it may be a missing row that was filled with zeros. The arithmetic will not tell you which. The data notes will.'),
    H3('A score is a dot product in disguise'),
    P('Write a linear score as `s = w · x + b`. The bias `b` shifts every score by the same amount. The interesting geometry is the dot product. If `x` grows in a direction that `w` likes, `s` rises. If `x` grows in an orthogonal direction, `s` stays put. Training will later move `w` so that the liked direction matches the labels. For now, take a proposed `w` and a proposed `x` and compute the score by hand. If you cannot, the later training loop will be a sequence of unexplained updates.'),
    P('[Data Mining](#datamining) already compared rows with a cosine. The formula there is this section with both lengths divided out. You do not need that chapter to continue. You do need to be able to say, of two feature vectors, whether their dot product is positive, negative or zero, and what that says about the angle between them.'),
    P('Compute one product slowly. `a = (3, 1)`, `b = (1, 2)`, so `a · b = 3*1 + 1*2 = 5`. The lengths are about 3.162 and 2.236, and the cosine is `5 / (3.162*2.236) ≈ 0.707`. The angle is 45°. You do not need the angle to train the models in the next chapter. You do need the sign, and you need to know that a larger positive product can come from longer arrows as well as from closer alignment. Two unit vectors with product 0.707 are at 45°. Two long vectors can produce a larger product at a wider angle.'),
    P('A second product: `(2, 1)` and `(−1, 2)`. The products of matching coordinates are `−2` and `2`, and the sum is 0. Draw it if you can. The first arrow sits in the first quadrant. The second sits in the second quadrant. Their slopes multiply to −1, which is the school rule for perpendicular lines. The coordinate rule is more general: it still works when neither arrow is a slope you would plot in a school exercise, and it still works in ten dimensions.'),
    RUN('''
    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))

    def length(v):
        return dot(v, v) ** 0.5

    a, b = [3.0, 1.0], [1.0, 2.0]
    print("dot", dot(a, b))
    print("cosine", round(dot(a, b) / (length(a) * length(b)), 3))
    print("self dot", dot(a, a), "length squared", round(length(a) ** 2, 3))
    print("orthogonal", dot([2.0, 1.0], [-1.0, 2.0]))
    ''', 'dot 5.0\ncosine 0.707\nself dot 10.0 length squared 10.0\northogonal 0.0'),
    P('The self-dot of `(3, 1)` is 10, and the squared length is 10. Use that as a checksum whenever you implement a norm. If a library length disagrees with the square root of the self-dot, one of the two implementations is looking at the wrong coordinates, or one of them is using a different norm. This chapter uses only the Euclidean norm, the one that matches Pythagoras.'),
    P('Distance squared is often cheaper than distance, and for comparisons it is enough: the nearest of several points is the same whether you compare distances or squared distances, because the square root preserves order. Training code therefore often minimises a squared error and never takes the square root. The loss in the later sections is of that kind. When a person has to read the number, take the root and restore the original units.'),
    P('Projection is the geometric reading of a score. The signed length of `a` in the direction of a unit vector `u` is `a · u`. If `u` is a weight vector that has been scaled to length 1, the score `a · u` says how far the example reaches along that weight. A raw weight vector that is not unit length mixes direction with a scale. Training often lets that scale grow or shrink. Reading the weights still starts with the same products.'),
    P('Two examples can be close in distance and still have a small dot product, if both sit near the origin. Two examples can be far apart and still have a large positive dot product, if both are long and aligned. Distance asks “how far apart”. The dot product asks “how much do they agree in direction and size”. A model chooses which question it needs. A report that quotes one number without saying which question it answers is incomplete.'),
    H2('Matrices as tables of weights', 'matrices'),
    P('A **matrix** is a rectangular table of numbers. Shape `(m, n)` means `m` rows and `n` columns. In a linear model the columns usually correspond to features and the rows to outputs, or to equations. One row of weights, dotted with one feature vector, produces one score. Several rows produce several scores. That is a matrix–vector product: each output coordinate is one row dotted with the input.'),
    P('Write the product as `y = W @ x`. If `W` has shape `(3, 2)` and `x` has shape `(2,)`, then `y` has shape `(3,)`. The inner lengths match: each row of `W` has two weights, and `x` has two features. The outer lengths survive: three rows become three outputs. If you remember only one shape rule from this chapter, remember that one. The NumPy section will show the refusal when the inner lengths do not match.'),
    P('A single neuron is one row. A layer of three neurons with two inputs is a `(3, 2)` matrix. The next chapter’s perceptron uses one row and a threshold. A later network stacks such products. The picture “one neuron per row” is the same picture as “one equation per row”. Each equation says: take this weighted sum of the inputs. The matrix is the stack of those equations.'),
    P('The **transpose**, written `W.T`, swaps rows and columns. A `(3, 2)` matrix becomes `(2, 3)`. Transposition appears when a gradient is collected from several examples, because the features then have to line up with the residuals. This chapter names the operation and uses it once in the worked section. It does not linger on the algebra of transposes.'),
    WIDGET('mlmathmatvec', id='mlmath-matvec', title='A matrix writes two weighted sums',
           about='Edit a 2×2 matrix and an input vector. Each output bar is one row dotted with the input.'),
    P('In the lab, set the first row to `(2, −1)` and the input to `(1.5, −0.5)`. The first output is `2*1.5 + (−1)*(−0.5) = 3.5`. Change only the second weight of the first row. Only the first bar should move. That is the point of rows: each output coordinate has its own weights, and a feature that is zero in the input cannot carry a weight into the sum. Try an input of `(1, 0)`. The second column of the matrix becomes idle, and each output equals the first weight of its row.'),
    RUN('''
    W = [[2.0, -1.0],
         [0.5,  3.0],
         [1.0,  1.0]]
    x = [4.0, 2.0]
    y = [sum(weight * value for weight, value in zip(row, x)) for row in W]
    print("hand", y)
    print("shape", (len(y),))
    ''', 'hand [6.0, 8.0, 6.0]\nshape (3,)'),
    P('Each output is one row dotted with the input. The first output, 6, is `2*4 − 1*2`. The second, 8, is `0.5*4 + 3*2`. The third, 6, is `4 + 2`. The result has three numbers, which is shape `(3,)`. If a library result disagrees with this hand result on a table this small, the usual causes are a transposed matrix, a swapped feature order, or a silent conversion of the vector into a column. Print the shapes before you print the values.'),
    P('A local NumPy run of `W @ x` on the same table printed `[6. 8. 6.]` and shape `(3,)`. The hand calculation and `@` agree.'),
    P('Matrix storage in plain Python is a list of rows, which is a nested list. [Structures](#structures) already used that layout. NumPy’s two-dimensional array is the same table with a shape and with `@` defined. Prefer the array once the table is numeric. Prefer the nested list only while you are still building the rows from raw records.'),
    TABLE(['Object', 'Shape', 'A typical meaning'], [
        ['One feature vector `x`', '`(n,)`', 'One example, `n` measurements'],
        ['One weight vector `w`', '`(n,)`', 'One score, `n` weights'],
        ['A batch of examples `X`', '`(m, n)`', '`m` rows, each an example'],
        ['A layer of weights `W`', '`(k, n)`', '`k` outputs, each with `n` weights'],
        ['The product `W @ x`', '`(k,)`', 'One score per row of `W`'],
    ]),
    H3('Rows, columns and a batch'),
    P('When many examples arrive together, stack them as rows of a matrix `X` with shape `(m, n)`. A weight vector `w` of shape `(n,)` still produces one score per example: `X @ w` has shape `(m,)`. Each row of `X` is dotted with `w`. This is the same arithmetic as a loop over examples, written as one product. The worked section uses a two-row batch of this kind. If you later see `X @ W.T`, the transpose is there so that each row of weights meets each row of examples.'),
    P('Bias is a vector of length equal to the number of outputs, added after the product. For one score, the bias is a single number. For a layer of `k` neurons, the bias has shape `(k,)`. Adding it uses broadcasting, which the next section treats only as far as this chapter needs. The geometry is simple: the product chooses the direction of each score, and the bias slides the zero of that score.'),
    P('Write one product as nested loops, so that `@` is never a mystery. For each output row `i`, start a total at 0. For each feature `j`, add `W[i][j] * x[j]`. Store the total as `y[i]`. Three rows and two features make six multiplies and three stored outputs. NumPy does the same arithmetic, usually faster, and it checks the shapes first. If you can write the loops, you can debug a shape error: the inner loop length is the length that failed to match.'),
    CODE('python', '''
    def matvec(W, x):
        y = []
        for row in W:
            total = 0.0
            for weight, value in zip(row, x):
                total += weight * value
            y.append(total)
        return y

    W = [[2.0, -1.0], [0.5, 3.0], [1.0, 1.0]]
    print(matvec(W, [4.0, 2.0]))
    '''),
    P('The printed list should be `[6.0, 8.0, 6.0]`, matching the run above. The function does not check lengths. A short `x` would stop at the shorter zip. NumPy would refuse. When you move from the loop to `@`, you gain that refusal, and you should welcome it.'),
    P('A matrix can also hold a batch of scores for many examples. If `X` has shape `(m, n)` and `W` has shape `(k, n)`, a common layout is `X @ W.T`, with shape `(m, k)`: one row per example, one column per output. The transpose is there because `@` matches the last axis of the left side with the first axis of the right side. You can avoid the transpose by storing `W` as `(n, k)` instead. Libraries differ. Print the shapes, then decide whether a transpose is required. Do not insert `.T` because a formula in a paper used a column convention you are not using.'),
    P('Identity is the matrix that leaves a vector unchanged: ones on the diagonal, zeros elsewhere. For two features it is `[[1, 0], [0, 1]]`. Multiplying by it is a useful test of a matvec implementation. If `I @ x` is not `x`, the loops are wrong. A diagonal matrix of scales multiplies each coordinate by its own factor. That is a common preprocessing step written as a product. Off-diagonal weights mix coordinates. A model with only diagonal weights cannot let one feature influence another feature’s contribution. Linear models usually allow the mix. That is why a row has one weight per feature, not one weight for the whole row.'),
    P('Read a trained row aloud. Weights `(2, −1)` on features `(vibration, temperature)` say: each extra unit of vibration adds 2 to the score, and each extra unit of temperature subtracts 1. The row is an equation. The matrix is a list of such sentences. If a weight is near zero, that feature barely speaks in that output. The next chapter will show trained rows of this kind. The reading skill is the one practised here.'),
    H2('NumPy shapes', 'numpy'),
    P('`np.array` builds an array from a list or a nested list. `.shape` reports the length of each axis. `.dtype` reports the type of the entries, often `float64` for the measurements in this chapter. A one-dimensional array of three numbers has shape `(3,)`. A column with the same three numbers has shape `(3, 1)`. Those are different objects. The first is a vector. The second is a matrix with one column. Mixing them is the most common shape error in this material.'),
    P('The operator `@` is matrix multiplication, and for two one-dimensional arrays it is the dot product. `np.dot` agrees with `@` on the products used here. Prefer `@` in new code, and recognise `np.dot` when you read older notes. Addition `+` is entrywise. For two arrays of the same shape it adds matching entries. For a matrix of shape `(m, n)` and a vector of shape `(n,)`, NumPy **broadcasts**: it adds the vector to every row. That is how a bias of shape `(n,)` can be added to a batch, and how a bias of shape `(k,)` is added after a layer has produced `k` scores. Broadcasting is not a licence to add any two arrays. If the trailing lengths cannot be aligned, NumPy refuses.'),
    RUN('''
    def shape(a):
        return (len(a), len(a[0])) if a and isinstance(a[0], list) else (len(a),)

    def matvec(A, x):
        if len(shape(x)) != 1 or shape(A)[1] != shape(x)[0]:
            raise ValueError("Cannot multiply shapes %s and %s." % (shape(A), shape(x)))
        return [sum(weight * value for weight, value in zip(row, x)) for row in A]

    def add_rows(A, v):
        if shape(v) != (shape(A)[1],):
            raise ValueError("Cannot add shapes %s and %s." % (shape(A), shape(v)))
        return [[row[j] + v[j] for j in range(len(v))] for row in A]

    A = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
    flat = [10.0, 1.0]
    print("A", shape(A), "flat", shape(flat))
    y = matvec(A, flat)
    print("A @ flat", y, shape(y))
    print("A + flat", add_rows(A, flat))
    print("column", shape([[10.0], [1.0]]))
    try:
        matvec(A, [1.0, 2.0, 3.0])
    except ValueError as err:
        print("refused:", err)
    ''', 'A (3, 2) flat (2,)\nA @ flat [12.0, 34.0, 56.0] (3,)\nA + flat [[11.0, 3.0], [13.0, 5.0], [15.0, 7.0]]\ncolumn (2, 1)\nrefused: Cannot multiply shapes (3, 2) and (3,).'),
    P('Read the printed shapes before the values. `(3, 2) @ (2,)` yields `(3,)`, as the rule promised. Adding the flat vector to `A` succeeds because length 2 matches the two columns: each row of `A` receives `+10` on the first entry and `+1` on the second. The same numbers written as a column have shape `(2, 1)`. NumPy’s `@` then returns a column of shape `(3, 1)` rather than a flat `(3,)`. The values match. The shapes do not. A later line that expects a flat vector will then fail, or worse, broadcast in a way you did not intend. The last line shows a refusal: a length-3 vector cannot multiply a matrix whose rows have length 2. The message names both shapes.'),
    FILE('shapes.py', '''
    import numpy as np

    A = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    flat = np.array([10.0, 1.0])
    print("A", A.shape, "flat", flat.shape)
    print("A @ flat", A @ flat, (A @ flat).shape)
    print("A + flat", A + flat)
    column = flat.reshape(2, 1)
    print("column", column.shape, "A @ column", (A @ column).shape)
    try:
        A @ np.array([1.0, 2.0, 3.0])
    except ValueError as err:
        print("refused:", err)
    '''),
    P('The local NumPy run printed `A @ flat [12. 34. 56.] (3,)`, added the flat vector to every row, and printed `A @ column (3, 1)`. The refused product named the mismatch: size 3 is different from 2. The page run names the two shapes in its own sentence. Both refusals are the check doing its job.'),
    WIDGET('mlmathshapes', id='mlmath-shapes', title='Ask whether two shapes fit',
           about='The lab shows two arrays. Try @ and +. A wrong shape is refused, and both shapes are named.'),
    P('Use the lab before you trust a product in an exercise. Choose the pair whose inner sizes match, and confirm that `@` reports shape `(3,)`. Choose the pair whose lengths cannot meet, and read the refusal: both shapes appear in the sentence. Try `+` on a `(3, 2)` table and a length-2 vector, and notice that this addition is allowed. Try `+` on a `(3, 2)` table and a length-3 vector, and notice that it is not. The lab is a shape checker, not a second NumPy. Its job is to make the refusal ordinary.'),
    TABLE(['Left', 'Right', '`@`', '`+`'], [
        ['`(3, 2)`', '`(2,)`', '`(3,)`', '`(3, 2)`, vector added to each row'],
        ['`(3, 2)`', '`(2, 1)`', '`(3, 1)`', 'refused'],
        ['`(3, 2)`', '`(3,)`', 'refused', 'refused'],
        ['`(2,)`', '`(2,)`', 'a scalar, the dot product', '`(2,)`'],
        ['`(3,)`', '`(3, 1)`', 'not the product this chapter uses', '`(3, 3)` by broadcasting'],
    ]),
    P('The last row of the table is a trap. A flat vector of length 3 and a column of shape `(3, 1)` can be added, and the result is a full `(3, 3)` table, because one side contributes rows and the other contributes columns. That is broadcasting doing exactly what its rules say, and it is almost never the bias add you wanted. Keep biases flat, keep batches as `(m, n)`, and print the shape after every add until the habit is dull.'),
    H3('dtype and a silent integer'),
    P('An array built from Python integers may have an integer dtype. Division then truncates in older habits of thought, and a mean of counts can surprise you. Build feature arrays with floats when the measurements are floats, or cast with `.astype(float)`. The examples in this chapter write `3.0` rather than `3` for that reason. The shape does not change when the dtype does. The printed values do.'),
    P('[Python Data Structures](#py-data) stored tables as lists of lists. NumPy is the same table with a contract: every row has the same length, every entry has the same dtype, and arithmetic is defined on the whole array. The contract is why a shape error can be raised before any multiply happens. Treat that error as information. It names the two shapes that failed to meet.'),
    P('Build the three shapes of one vector on purpose. A list `[10.0, 1.0]` is not an array. `np.array([10.0, 1.0])` has shape `(2,)`. `np.array([[10.0], [1.0]])` has shape `(2, 1)`. `reshape(1, -1)` would make a row `(1, 2)`. These four objects can print similar numbers and still refuse different products. When a function receives an array, print `x.shape` at the start until the caller’s convention is known. A function that silently flattens every input will hide a column that should have been refused.'),
    RUN('''
    def shape(a):
        return (len(a), len(a[0])) if a and isinstance(a[0], list) else (len(a),)

    flat = [10.0, 1.0]
    column = [[10.0], [1.0]]
    row = [[10.0, 1.0]]
    print(shape(flat), shape(column), shape(row))
    table = [[column[i][0] + flat[j] for j in range(2)] for i in range(2)]
    print(shape(table), table)
    ''', '(2,) (2, 1) (1, 2)\n(2, 2) [[20.0, 11.0], [11.0, 2.0]]'),
    P('The last printed shape is the trap from the table: a column plus a flat vector became `(2, 2)`. The numbers in that square are not a bias add. They are every combination of a column entry and a flat entry. If a loss later averages that square, the code will run and the model will be nonsense. Shape bugs of this kind are worse than refusals, because nothing crashes. Print the shape after every reshape and every add that mixes ranks.'),
    P('A local NumPy run printed `(2,) (2, 1) (1, 2)`, then `(2,)` after flattening, then `(2, 2)` after adding the column to the flat vector.'),
    P('`axis` tells a reduction which direction to collapse. `X.mean(axis=0)` averages down the rows and returns one mean per feature, shape `(n,)` for a batch of shape `(m, n)`. `X.mean(axis=1)` averages across features and returns one mean per example. Centring a batch subtracts the feature means, which is a broadcast of a `(n,)` vector. If you subtract `X.mean()` with no axis, you subtract a single number from every entry. That is a different operation. The mean of [Statistics](#stats) is the same mean. The axis says which collection was averaged.'),
    P('Copying matters once arrays are large, but even a small example can surprise you. A slice such as `A[:, 0]` can be a view of the first column. Writing into the view writes into `A`. Use `.copy()` when you need a separate column. This chapter’s examples are small enough that a mistaken view will not exhaust memory. It can still change a matrix you meant to keep. Print the original after a slice assignment if a later product looks inexplicable.'),
    P('Integer arrays and float arrays can share a shape. The product of two integer arrays is an integer array, and a later division may then truncate if you expected floats. Cast features to float when they are measurements. Keep integer dtype for counts and labels when that is what they are. Mixing a label vector into a float product without a cast is a common way to obtain a surprising dtype and a later error in a function that expected floating residuals.'),
    H2('Derivatives in one variable', 'derivative'),
    P('A **derivative** answers a rate question: if this input nudges, how fast does the output change? For `f(x) = x²` at `x = 3`, a small increase in `x` increases `f` by about six times as much. The derivative at that point is 6. The derivative is not the function value. `f(3)` is 9. The slope is 6. Confusing those two numbers is a common source of a wrong training step: the loss can be large while the slope is gentle, or the loss can be small while the slope is steep.'),
    P('For the polynomials in this chapter, three rules suffice. The derivative of a constant is 0. The derivative of `xⁿ` is `n xⁿ⁻¹`. The derivative of a sum is the sum of the derivatives, and a constant factor passes through. So `f(x) = 3x² + 2x + 5` has derivative `6x + 2`. No quotient rule is required. No trigonometric derivative is required. If a later chapter needs a sigmoid slope, it will say so there.'),
    P('A numerical check uses a small step `h`: `(f(x + h) − f(x)) / h`. As `h` shrinks, this **secant** slope approaches the derivative, provided `f` is smooth at `x`. The check will not replace the algebra. It will catch an algebra slip. The derivative is the rate with the step sent towards zero.'),
    WIDGET('mlmathderivative', id='mlmath-derivative', title='A secant that becomes a tangent',
           about='Move x along f(x) = x² and shrink h. The chord slope approaches the tangent slope 2x.'),
    P('In the lab, set `x` to 1.5 and `h` to 1. The chord from `x` to `x + h` is visibly steeper or shallower than the dashed tangent, depending on the side. Shrink `h` towards 0.05. The two slopes meet. Repeat at a negative `x`. The tangent slopes downwards there, because `2x` is negative, even though `x²` itself is positive. The sign of the derivative is the direction of change. The sign of the function is a different fact.'),
    RUN('''
    def f(x):
        return x * x

    x = 3.0
    print("true slope", 2 * x)
    for h in [1.0, 0.1, 0.01, 0.001]:
        print(h, round((f(x + h) - f(x)) / h, 4))
    ''', 'true slope 6.0\n1.0 7.0\n0.1 6.1\n0.01 6.01\n0.001 6.001'),
    P('The numerical slopes walk towards 6. At `h = 1` the chord still feels the curvature of the square. At `h = 0.001` the printed slope is 6.001, close enough to trust the algebra and tight enough to catch a missing factor of 2. If your hand derivative of `x²` had been `x`, the numerical check would have stayed near 6 and exposed the slip at once.'),
    P('A minimum of a smooth function of one variable has derivative 0, because the curve is momentarily flat. That is necessary and not always sufficient: `x³` is flat at 0 and is not a minimum. For the squared losses in this chapter the flat place is a minimum, and a training step is finished, for that loss, when the slope is near 0. Until then, the sign of the slope says which way is downhill. Positive slope means the function rises as `x` rises, so a decrease of `x` goes down. Negative slope means the opposite.'),
    TABLE(['Function', 'Derivative', 'At `x = 2`'], [
        ['`5`', '`0`', '`0`'],
        ['`x`', '`1`', '`1`'],
        ['`x²`', '`2x`', '`4`'],
        ['`3x² + 2x + 5`', '`6x + 2`', '`14`'],
        ['`(x − 4)²`', '`2(x − 4)`', '`−4`'],
    ]),
    P('The last row is a squared residual with the prediction equal to `x` and the target equal to 4. At `x = 2` the residual is −2, the loss is 4, and the slope is −4. Increasing `x` would reduce the loss. That one-line story is the whole of gradient descent in one variable. The next two sections repeat it with two weights, where “the slope” becomes a pair of slopes.'),
    H3('Step size is not the derivative'),
    P('Knowing the slope does not tell you how far to walk. A large step can jump across a valley and land higher than it started. [The informal slope story](#ml/gradient-intuition) already showed that with three learning rates on one downtime example. The derivative describes the ground under your feet. The learning rate is a separate choice. Keep the two numbers in different boxes in your notes: slope here, step length there.'),
    P('Differentiate one residual by hand. Let the prediction be `3w` and the target be 10, so the squared residual is `(3w − 10)²`. Expand it as `9w² − 60w + 100`. The derivative with respect to `w` is `18w − 60`. At `w = 2` that slope is `36 − 60 = −24`. The chain-rule recipe `2 e x` gives the same number: `e = 6 − 10 = −4`, and `2*(−4)*3 = −24`. Two routes, one slope. If they disagree, the expansion or the residual sign is wrong. Prefer the recipe once it has been checked on a polynomial you can expand.'),
    RUN('''
    def loss(w):
        return (3 * w - 10) ** 2

    w = 2.0
    print("loss", loss(w))
    print("recipe", 2 * (3 * w - 10) * 3)
    h = 0.001
    print("secant", round((loss(w + h) - loss(w)) / h, 3))
    ''', 'loss 16.0\nrecipe -24.0\nsecant -23.991'),
    P('The loss is 16 and the slope is −24. Those numbers answer different questions. The loss says how wrong the current weight is. The slope says that increasing `w` would reduce that wrongness, and how steeply. A training step uses the slope. A report of model quality uses the loss. Mixing them produces sentences such as “the error is −24”, which is not what either number said.'),
    P('A numerical derivative needs a step that is small compared with the scale of `w`, and not so small that floating-point rounding dominates. The values `0.001` and `0.0001` are reasonable for weights near 1. A step of `1e-12` can make the subtraction `f(x+h) − f(x)` lose every useful digit. If a secant check disagrees with the algebra, try a slightly larger `h` before you rewrite the derivative. If several values of `h` all disagree with the algebra in the same direction, the algebra is the suspect.'),
    P('The derivative of a sum of squares over a batch is the sum of the derivatives, then divided by the batch size if the loss is a mean. Compute one row’s slope, then average. That habit scales from this one-variable example to the two-weight gradient. It also makes a bug local: print one row’s contribution and see whether its sign matches the residual you wrote down.'),
    P('Smoothness is assumed. `|x|` has a corner at 0, and the left and right secants disagree there. Squared error is smooth. Absolute error is not, at a zero residual. This chapter stays with squares, so every loss it trains has a derivative everywhere. A later robust method may use an absolute loss and a different update. Do not reuse a squared-error gradient on a loss that is not a square.'),
    H2('Partial derivatives', 'partials'),
    P('A model with two weights has a loss that depends on both. A **partial derivative** asks the one-variable question while the other weight is held still. The notation `∂L/∂w₀` is read “the partial of `L` with respect to `w₀`”. Compute it with the same rules as an ordinary derivative, treating `w₁` as a constant. Then swap roles and compute `∂L/∂w₁`. The two numbers answer two different nudges. They need not have the same sign, and they need not have the same size.'),
    P('Take one point, features `(x₀, x₁)`, target `y`, prediction `w₀ x₀ + w₁ x₁`, and squared-error loss `L = (w₀ x₀ + w₁ x₁ − y)²`. Write `e` for the residual `prediction − y`. The chain rule, used here only as a recipe, says `∂L/∂w₀ = 2 e x₀` and `∂L/∂w₁ = 2 e x₁`. The residual is shared. Each partial multiplies it by the feature that belongs to that weight. A feature of 0 makes the matching partial 0: that weight did not affect this prediction, so this example does not tell you how to change it.'),
    P('This is the same anatomy as the one-weight update in the previous chapter, with the factor of 2 coming from the square. If a text uses half the squared error, the 2 disappears and the partials are `e x₀` and `e x₁`. Both conventions are common. Mixing them in one calculation is not. This chapter uses the plain square unless it is quoting the half-square from the downtime example.'),
    WIDGET('mlmathpartials', id='mlmath-partials', title='Hold one weight still and nudge the other',
           about='Move w₀ and w₁ on a squared-error bowl. Read both partials and which way each nudge would push the loss.'),
    P('The lab uses `x = (2, 1)` and target 5. Start at `(0, 0)`. The prediction is 0, the residual is −5, the loss is 25. The partial with respect to `w₀` is `2*(−5)*2 = −20`. The partial with respect to `w₁` is `2*(−5)*1 = −10`. Both are negative, so increasing either weight lowers the loss, and `w₀` is the steeper of the two because its feature is larger. Move `w₀` to 2.5 and leave `w₁` at 0. The prediction is 5, the residual is 0, both partials are 0. You have found a point on the pale band where this one example is fitted exactly. Other pairs, such as `(2, 1)` and `(1.5, 2)`, also fit, because one point does not pin two weights. That is a fact about the data, not a failure of the partials.'),
    RUN('''
    def loss(w0, w1, x0=2.0, x1=3.0, y=8.0):
        return (w0 * x0 + w1 * x1 - y) ** 2

    w0 = w1 = 0.0
    h = 0.001
    print("d/dw0", round((loss(w0 + h, w1) - loss(w0, w1)) / h, 3))
    print("d/dw1", round((loss(w0, w1 + h) - loss(w0, w1)) / h, 3))
    ''', 'd/dw0 -31.996\nd/dw1 -47.991'),
    P('The numerical check uses a different point from the lab: features `(2, 3)`, target 8, weights at the origin. The residual is −8. The analytic partials are `2*(−8)*2 = −32` and `2*(−8)*3 = −48`. The printed values, −31.996 and −47.991, sit next to those figures. The small gap is the usual secant error. If a hand partial had been −16, the check would have refused it.'),
    P('Hold `w₁` still and plot `L` against `w₀` alone. You obtain a parabola. Its slope at the current `w₀` is the partial. Hold `w₀` still and you obtain another parabola, with its own slope. The heat picture in the lab is those two families of slices drawn together. Dark means a large loss. The pale band is the set of weight pairs that fit the one point. Walking at right angles to that band changes the residual. Walking along the band keeps the residual and trades one weight against the other.'),
    TABLE(['Symbol', 'Meaning in the one-point loss'], [
        ['`e`', 'Prediction minus target'],
        ['`L`', '`e²`'],
        ['`∂L/∂w₀`', '`2 e x₀`'],
        ['`∂L/∂w₁`', '`2 e x₁`'],
        ['A feature of 0', 'The matching partial is 0 for this example'],
    ]),
    H3('Several examples, still two weights'),
    P('With two examples, add the losses, or average them. The partial of a sum is the sum of the partials. The partial of an average is the average of the partials. A batch gradient is that average. One example may ask `w₀` to rise while another asks it to fall. The average is the compromise. Forgetting to average, and using the sum instead, makes the step grow with the batch size. The update can then look unstable when the only change was that more rows arrived. Name the convention in the code: sum, or mean. This chapter averages.'),
    P('Compute a two-row average by hand. Use the worked batch from later in the chapter, but only the partials: rows `(1, 2)` and `(1, 4)`, targets 5 and 7, weights `(0, 0)`. Residuals −5 and −7. For the first weight, whose feature is 1, the per-row contributions to the mean-square gradient are `2*(−5)*1` and `2*(−7)*1`, average −12. For the second weight the contributions are `2*(−5)*2` and `2*(−7)*4`, average −38. Those are the numbers the later worked run prints. Doing them once on paper is the check that `X.T @ resid` is not a spell.'),
    P('A partial can be checked with the same secant as an ordinary derivative. Nudge `w₀` by `h`, leave `w₁` fixed, and divide the change in loss by `h`. Then nudge `w₁` and leave `w₀` fixed. Two secants, two partials. If the first secant matches and the second does not, the bug is in the second feature or the second weight, not in the loss as a whole. That is why partials are worth computing separately even when a library returns the whole gradient at once.'),
    RUN('''
    def loss(w0, w1):
        return (w0 * 2 + w1 * 1 - 5) ** 2

    w0 = w1 = 0.0
    h = 0.001
    print("secant w0", round((loss(w0 + h, w1) - loss(w0, w1)) / h, 3))
    print("secant w1", round((loss(w0, w1 + h) - loss(w0, w1)) / h, 3))
    print("recipe", 2 * (0 - 5) * 2, 2 * (0 - 5) * 1)
    ''', 'secant w0 -19.996\nsecant w1 -9.999\nrecipe -20 -10'),
    P('The lab’s starting partials were −20 and −10. The secants agree to three decimals. The recipe agrees exactly. Keep all three tools: recipe for speed, secant for checking, lab for the picture of which way is downhill.'),
    P('Partial derivatives ignore how the other weight would have moved if you had allowed it to move. That is the point of the definition, and it is also a limitation of a single coordinate step. Gradient descent moves every weight at once, each according to its own partial at the current point. After the step, every partial is recomputed. Using yesterday’s partials on today’s weights is a different, usually wrong, algorithm. Recompute.'),
    P('If a feature is measured in thousands and another in fractions, the matching partials inherit those scales. The weight on the large feature may receive a huge gradient and need a tiny learning rate, while the other weight barely moves. Scaling inputs, fitted on training data only, makes the partials more comparable. [Machine Learning Fundamentals](#ml/gradient-intuition) already noted that a larger reading makes a weight update bite harder. The partials are where that scale appears as numbers.'),
    H2('The gradient and one descent step', 'gradient'),
    P('The **gradient** of `L` is the vector of its partial derivatives. For two weights, `∇L = (∂L/∂w₀, ∂L/∂w₁)`. It points in the direction of steepest ascent: a small step along the gradient increases `L` faster than a small step of the same length in any other direction. Descent therefore steps the other way. With learning rate `η`, one step is `w ← w − η ∇L`. The minus sign is the whole of “walk downhill”. The learning rate is the same step size the previous chapter already varied.'),
    P('If the gradient is `(−20, −10)` and `η` is 0.1, the step subtracts `(−2, −1)`, which means it adds `(2, 1)`. Both weights increase, which is what the negative partials asked for. If `η` is too large, the same direction can overshoot the pale band and land on a larger loss. The lab lets you cause that on purpose. A diverging run is often a learning rate that is large compared with the curvature of the bowl, not a gradient that pointed the wrong way.'),
    WIDGET('mlmathgradient', id='mlmath-gradient', title='Take one step against the gradient',
           about='Start on a squared-error bowl and click Step. The ball moves opposite the gradient. A large learning rate overshoots.'),
    P('Reset the lab, choose `η = 0.10`, and click Step several times. Watch the loss fall and the weights approach the pale band. Then reset, choose `η = 0.50`, and click once. The step is in the downhill direction and the landing can still be worse, because the bowl curved under the step. Compare that with a tiny `η`: the direction is right and the progress is slow. The gradient is a local signpost. It is not a promise about a long walk.'),
    RUN('''
    w, b, x, target = 2.0, 1.0, 3.0, 10.0
    error = w * x + b - target
    print("error", error, "loss", error ** 2 / 2)
    for rate in [0.01, 0.1, 0.3]:
        new_w = w - rate * error * x
        new_b = b - rate * error
        y = new_w * x + new_b
        print(rate, round(new_w, 3), round(new_b, 3), round(y, 2), round((y - target) ** 2 / 2, 3))
    ''', 'error -3.0 loss 4.5\n0.01 2.09 1.03 7.3 3.645\n0.1 2.9 1.3 10.0 0.0\n0.3 4.7 1.9 16.0 18.0'),
    P('This run repeats the downtime numbers with the half-square loss, so the printed predictions match the earlier chapter: 7.3, then 10.0, then 16.0. The gradient with respect to `(w, b)` is `(error * x, error)`, because the half cancels the 2 from the square, and the bias has feature 1. Rate 0.1 happens to land on the target in one step. Rate 0.3 overshoots to 16. The vector form did not change the lesson. It wrote the two slopes as one gradient and applied one learning rate to both coordinates.'),
    ANAT('One gradient step on two weights', [
        ('`e = w · x − y`', 'Residual for this example. A negative residual means the prediction is too small.'),
        ('`∇L = (2 e x₀, 2 e x₁)`', 'Partials of the squared residual. Use `e x` if the loss is half the square.'),
        ('`w ← w − η ∇L`', 'Subtract the learning rate times the gradient. Average the gradient first if there is a batch.'),
        ('Compare the loss', 'A lower loss says the step helped. A higher loss says the step was too long, even if the direction was right.'),
    ]),
    P('[Linear Models from Scratch](#ml-linear/descent) walks this step many times. The next chapter also adds a threshold and a sigmoid. The update itself is the one written here. When a later page says “the gradient of the loss”, it means the vector of partials, and “a descent step” means subtract `η` times that vector.'),
    H3('Why the minus sign is not optional'),
    P('A gradient ascent step, `w ← w + η ∇L`, climbs. Some methods maximise a reward and want that climb. Training a loss wants the opposite. If a plot of loss against step number rises from the first update, print the gradient and the update line before you blame the data. A missing minus sign produces a perfectly systematic climb. So does a residual defined as `y − prediction` while the rest of the code assumes `prediction − y`. Choose one residual convention and use it in the loss, the partials and the printed error.'),
    P('Take the lab’s starting gradient `(−20, −10)` and `η = 0.1`. The update subtracts `(−2, −1)`, so the weights become `(2, 1)`. The prediction is `2*2 + 1*1 = 5`, the residual is 0, and the loss is 0. One step landed on a perfect fit of this one point. That is a special case, not a promise. Change the start to `(0, 2)` and the first step will not finish the job. Repeat: compute the gradient at the new point, then step again. Descent is a loop around the one step defined here.'),
    RUN('''
    w = [0.0, 0.0]
    x = [2.0, 1.0]
    y = 5.0
    eta = 0.1
    for step in range(4):
        pred = w[0] * x[0] + w[1] * x[1]
        err = pred - y
        loss = err ** 2
        g = [2 * err * x[0], 2 * err * x[1]]
        print(step, [round(v, 3) for v in w], round(loss, 3), [round(v, 3) for v in g])
        w = [w[0] - eta * g[0], w[1] - eta * g[1]]
    ''', '0 [0.0, 0.0] 25.0 [-20.0, -10.0]\n1 [2.0, 1.0] 0.0 [0.0, 0.0]\n2 [2.0, 1.0] 0.0 [0.0, 0.0]\n3 [2.0, 1.0] 0.0 [0.0, 0.0]'),
    P('The first printed line is the start: loss 25, gradient `(−20, −10)`. The second line is already at a zero residual. Further steps do nothing, because the gradient is zero. A one-point problem can be finished this quickly. A two-point problem usually cannot, because one pair of weights has to please both rows. The worked section is that harder case, and it also shows a step that is too long.'),
    P('Learning rate schedules, which change `η` as training proceeds, are a later refinement. They do not change the meaning of one step. If a fixed `η` already lowers the loss, a schedule is optional. If a fixed `η` raises the loss, fix `η` or the feature scales before you add a schedule on top of a step that is already too long.'),
    P('Stopping rules belong with the loop, not with the gradient. Stop when the loss is small, when the gradient is near zero, when a validation loss stops improving, or when a step budget is spent. A gradient near zero on training data is not a guarantee of good predictions on new data. That distinction was the subject of the previous chapter. This chapter only supplies the step.'),
    H2('Putting it together for one example', 'worked'),
    P('Fit a line with an intercept by treating the intercept as a weight on a constant feature 1. The prediction is `w · x` with `x = (1, vibration)` and `w = (bias, slope)`. Two points are enough to show a batch. Let the rows be `(1, 2)` with target 5 and `(1, 4)` with target 7. The true line through those points is `3 + 1 × vibration`, but start from `w = (0, 0)` and take one averaged step. The point of the exercise is the arithmetic, not the finished fit.'),
    RUN('''
    X = [[1.0, 2.0],
         [1.0, 4.0]]
    y = [5.0, 7.0]
    w = [0.0, 0.0]
    pred = [sum(a * b for a, b in zip(row, w)) for row in X]
    resid = [p - t for p, t in zip(pred, y)]
    grad = [2 * sum(resid[i] * X[i][j] for i in range(len(y))) / len(y) for j in range(2)]
    print("pred", pred)
    print("resid", resid)
    print("grad", grad)
    w = [w[j] - 0.1 * grad[j] for j in range(2)]
    print("w", [round(v, 3) for v in w])
    after = [sum(a * b for a, b in zip(row, w)) for row in X]
    print("mse", round(sum((p - t) ** 2 for p, t in zip(after, y)) / len(y), 3))
    ''', 'pred [0.0, 0.0]\nresid [-5.0, -7.0]\ngrad [-12.0, -38.0]\nw [1.2, 3.8]\nmse 51.4'),
    FILE('worked_step.py', '''
    import numpy as np

    X = np.array([[1.0, 2.0],
                  [1.0, 4.0]])
    y = np.array([5.0, 7.0])
    w = np.array([0.0, 0.0])
    pred = X @ w
    resid = pred - y
    grad = 2 * X.T @ resid / len(y)
    print("pred", pred)
    print("resid", resid)
    print("grad", grad)
    w = w - 0.1 * grad
    print("w", w)
    print("mse", round(float(np.mean((X @ w - y) ** 2)), 3))
    '''),
    P('The local NumPy run printed the same gradient `[-12. -38.]`, the same weights `[1.2 3.8]`, and the same mean squared error 51.4. `X.T @ resid` is the batch sum written as a product.'),
    P('Work the same step by hand. Both predictions start at 0, so the residuals are −5 and −7. For the bias, the feature is 1 on every row, so the partial of the mean squared error is the average of `2 e`, which is `2 × (−6) = −12`. For the slope, the features are 2 and 4, so the partial is the average of `2 e x`, which is `(2×(−5)×2 + 2×(−7)×4) / 2 = −38`. The printed gradient `(−12, −38)` matches. A step of 0.1 moves `w` to `(1.2, 3.8)`. Starting mean squared error is `(25 + 49) / 2 = 37`. After the step the printed mean squared error is 51.4, which is higher. The direction was downhill at the start, and `η = 0.1` was still too large for this scaling, because the slope feature is as large as 4 and the squared loss is steep. Repeat the arithmetic with `0.01` if you want a first step that lowers the loss. The formula was right. The step length was not.'),
    P('That failed first step is worth keeping. A reader who only ever sees a successful `η` learns to treat the learning rate as a decoration. Print the loss before and after. If it rose, reduce `η` or rescale the features, then try again from the same start. Do not keep the worse weights and hope the next step repairs them without looking.'),
    P('The matrix form `X.T @ resid` is the batch sum of `e * x` written as a product. Dividing by the number of rows turns the sum into a mean. Once that line is familiar, a training loop is: predict, residual, gradient, step, repeat. The next chapter trains this on many points and adds the threshold and the sigmoid.'),
    TABLE(['Line of the run', 'Shape', 'What it holds'], [
        ['`X`', '`(2, 2)`', 'Two examples, bias feature and vibration'],
        ['`y`', '`(2,)`', 'The two targets'],
        ['`w`', '`(2,)`', 'Bias and slope'],
        ['`X @ w`', '`(2,)`', 'The two predictions'],
        ['`X.T @ resid`', '`(2,)`', 'Sum of residual times feature, one entry per weight'],
    ]),
    H3('A smaller step on the same start'),
    P('Repeat the worked arithmetic with `η = 0.01`. The gradient is still `(−12, −38)`, so the new weights are `(0.12, 0.38)`. Predictions become `0.12 + 0.38*2 = 0.88` and `0.12 + 0.38*4 = 1.64`. Residuals are about `−4.12` and `−5.36`. Mean squared error is about `(16.97 + 28.73) / 2 ≈ 22.85`, below the starting 37. One cautious step did what one bold step failed to do. The gradient at the origin did not change. Only `η` did.'),
    RUN('''
    X = [[1.0, 2.0],
         [1.0, 4.0]]
    y = [5.0, 7.0]
    w = [0.0, 0.0]
    resid = [sum(a * b for a, b in zip(row, w)) - t for row, t in zip(X, y)]
    grad = [2 * sum(resid[i] * X[i][j] for i in range(len(y))) / len(y) for j in range(2)]
    w = [w[j] - 0.01 * grad[j] for j in range(2)]
    pred = [sum(a * b for a, b in zip(row, w)) for row in X]
    print("grad", grad)
    print("w", w)
    print("pred", [round(v, 3) for v in pred])
    print("mse", round(sum((p - t) ** 2 for p, t in zip(pred, y)) / len(y), 3))
    ''', 'grad [-12.0, -38.0]\nw [0.12, 0.38]\npred [0.88, 1.64]\nmse 22.852'),
    P('A local NumPy run of the same cautious step printed weights `[0.12 0.38]`, predictions `[0.88 1.64]`, and mean squared error 22.852.'),
    P('The cautious run confirms the hand arithmetic. Predictions 0.88 and 1.64 are still far from 5 and 7. One step is not a fit. Ten cautious steps would continue to reduce the loss on this tiny table, and the project asks you to write that loop. Stop and print if the loss ever rises. A rising loss is information about `η` or about a sign, not a reason to add a more complicated model.'),
    P('The true line through the two points is intercept 3 and slope 1: for `x = 2`, `3 + 1×2 = 5`, and for `x = 4`, `3 + 1×4 = 7`. The two points determine one line. After enough small steps the weights should approach `(3, 1)`, not because the first step knew that, but because the gradient of the two-point loss points towards that fit. Print the weights after the loop and compare them with `(3, 1)`.'),
    P('If your loop approaches a different pair, print the residuals. A swapped feature order, a forgotten intercept column, or a sum in place of a mean will all converge somewhere, and that somewhere will not be `(3, 1)`. The destination is a check on the whole pipeline.'),
    H2('Common mistakes', 'common-mistakes'),
    P('The derivative is not the function value. A loss of 25 does not mean the slope is 25. Read the partials, or run a numerical check, before you invent a step from the size of the loss alone.'),
    P('A product `W @ x` needs the inner shapes to match. After a successful product, `(3, 2) @ (2,)` is `(3,)`, and `(3, 2) @ (2, 1)` is `(3, 1)`. If a later add expects a flat vector, the column will broadcast into a table. Print shapes.'),
    P('The bias partial uses feature 1, not the residual alone with a forgotten factor, and not the first real measurement. If `x` was built as `(1, vibration)`, the first weight is the bias. Updating it with the vibration feature trains the wrong coordinate.'),
    P('A batch gradient is usually a mean, not a sum. A sum grows when the batch grows. Code that was stable on eight rows can explode on eighty if the learning rate was tuned on the sum by accident, or the reverse if it was tuned on the mean.'),
    P('The residual sign and the minus sign in the update have to agree. Print one step on a tiny example whose downhill direction you already know. If the loss rises and `η` is small, the signs are the first suspects.'),
    P('`(n,)` and `(n, 1)` are different shapes. Reshape on purpose, and print the shape after the reshape. A silent extra axis is a common reason a working notebook fails when it is copied into a function.'),
    P('Each of these mistakes is cheap to catch on a table with two rows. Reproduce the failure on purpose once. A shape refusal that names `(3, 2)` and `(3,)` is a successful check, not a nuisance. A first step that raises the loss is a successful measurement of `η`. The habit is to make the small case fail loudly before the large case fails quietly.'),
    P('A further mistake is to change two things at once. If the loss rises, do not also rewrite the residual, rescale the features and change the learning rate in the same edit. Restore the last run that printed a falling loss, then change one choice. The gradient is local. Your debugging should be local too.'),
    P('Finally, do not skip the hand calculation because a library exists. The library will compute a gradient for a model you did not mean, as cheerfully as for the model you did. One hand-checked step on two rows is the difference between using NumPy and trusting it.'),
    H2('Practice', 'practice'),
    EX('mlmath-ex-dot', 'Dot product by hand', 'py',
       'Write `dot_hand(a, b)`. It takes two sequences of equal length and returns their dot product as a float. Use a loop or a comprehension.',
       '''
       def dot_hand(a, b):
           return float(sum(x * y for x, y in zip(a, b)))
       ''',
       hints=['Walk the two sequences together, one shared position at a time.',
              'A pair that meets at a right angle is a useful check.',
              'The function returns one number, not a new sequence.'],
       starter='def dot_hand(a, b):\n    return 0.0',
       check='assert abs(dot_hand([3, 1], [1, 2]) - 5) < 1e-9\nassert abs(dot_hand([1, 0], [0, 1])) < 1e-9\nassert abs(dot_hand([2, 1], [-1, 2])) < 1e-9\nassert abs(dot_hand([1, 2, 3], [4, -1, 2]) - 8) < 1e-9',
       why='The loop is the definition of the dot product. A pair whose product is zero catches a total that forgot a sign.'),
    EX('mlmath-ex-shape', 'Predict shape after @', 'py',
       'Write `after_matmul(left, right)`. `left` and `right` are shape tuples such as `(3, 2)` or `(2,)`. Return the shape of `left @ right` as a tuple when this chapter’s rules allow the product, otherwise return `None`. Cover a matrix times a flat vector, a matrix times a column, and two flat vectors of equal length. Refuse a mismatch.',
       '''
       def after_matmul(left, right):
           if len(left) == 2 and len(right) == 1 and left[1] == right[0]:
               return (left[0],)
           if len(left) == 2 and len(right) == 2 and left[1] == right[0] and right[1] == 1:
               return (left[0], 1)
           if len(left) == 1 and len(right) == 1 and left[0] == right[0]:
               return ()
           return None
       ''',
       hints=['The inner lengths have to agree: columns of the left, rows or length of the right.',
              'A flat result and a column result are different shapes.',
              'A product of two flat vectors is a different case from a matrix times a vector. Decide that case from the ranks of the two shapes.'],
       starter='def after_matmul(left, right):\n    return left',
       check='assert after_matmul((3, 2), (2,)) == (3,)\nassert after_matmul((3, 2), (2, 1)) == (3, 1)\nassert after_matmul((2,), (2,)) == ()\nassert after_matmul((3, 2), (3,)) is None\nassert after_matmul((3, 2), (3, 2)) is None\nassert after_matmul((4, 1), (1,)) == (4,)',
       why='Shape is decided before any multiply. If the inner sizes differ, there is no result to print. A column on the right keeps a column on the output.'),
    EX('mlmath-ex-partial', 'Partial derivatives of a quadratic', 'py',
       'Write `partials(w0, w1, x0, x1, y)` for the loss `(w0*x0 + w1*x1 − y)²`. Return the pair `(∂L/∂w0, ∂L/∂w1)` as floats. Use the plain square, not the half-square.',
       '''
       def partials(w0, w1, x0, x1, y):
           err = w0 * x0 + w1 * x1 - y
           return 2 * err * x0, 2 * err * x1
       ''',
       hints=['Form the residual first: prediction minus target.',
              'Each partial multiplies the same residual by the feature that belongs to that weight.',
              'The square contributes a factor that the half-square would cancel. This task uses the plain square.'],
       starter='def partials(w0, w1, x0, x1, y):\n    return 0.0, 0.0',
       check='p = partials(0.0, 0.0, 2.0, 3.0, 8.0)\nassert abs(p[0] + 32) < 1e-9 and abs(p[1] + 48) < 1e-9\np = partials(1.0, 1.0, 2.0, 1.0, 5.0)\nassert abs(p[0] + 8) < 1e-9 and abs(p[1] + 4) < 1e-9\np = partials(2.5, 0.0, 2.0, 1.0, 5.0)\nassert abs(p[0]) < 1e-9 and abs(p[1]) < 1e-9\np = partials(0.0, 0.0, 0.0, 4.0, 1.0)\nassert abs(p[0]) < 1e-9 and abs(p[1] + 8) < 1e-9',
       why='The residual is shared. A zero feature silences the matching partial. A perfect prediction silences both.'),
    EX('mlmath-ex-step', 'One gradient descent step on two weights', 'py',
       'Write `step(w, x, y, eta)` for one example. `w` and `x` are length-2 sequences. The prediction is the dot product, the loss is the plain squared residual, and the function returns the new weights after one descent step as a list of two floats. Do not modify the caller’s `w`.',
       '''
       def step(w, x, y, eta):
           err = w[0] * x[0] + w[1] * x[1] - y
           g0 = 2 * err * x[0]
           g1 = 2 * err * x[1]
           return [w[0] - eta * g0, w[1] - eta * g1]
       ''',
       hints=['Build the gradient from the two partials, then move opposite that vector.',
              'Copy or rebuild the weights. The check still has the original list.',
              'A zero residual should leave the weights unchanged.'],
       starter='def step(w, x, y, eta):\n    return [w[0], w[1]]',
       check='w = [0.0, 0.0]\nout = step(w, [2.0, 1.0], 5.0, 0.1)\nassert w == [0.0, 0.0]\nassert abs(out[0] - 2.0) < 1e-9 and abs(out[1] - 1.0) < 1e-9\nout = step([1.0, 1.0], [2.0, 1.0], 3.0, 0.05)\nassert abs(out[0] - 1.0) < 1e-9 and abs(out[1] - 1.0) < 1e-9\nout = step([0.0, 0.0], [1.0, 0.0], 4.0, 0.1)\nassert abs(out[0] - 0.8) < 1e-9 and abs(out[1]) < 1e-9',
       why='One step uses the gradient at the current weights. A zero residual is already a minimum for that example, so the step is zero. A zero feature leaves the matching weight where it was.'),
    CHECK('mlmath-check', 'Norms, shapes and the direction of descent',
          Q('What is the Euclidean length of `(3, 4)`?', [('5', True), ('7', False), ('12', False)], 'The length is the square root of 9 + 16.'),
          Q('Two vectors have dot product 0. What does that say about their directions?', [('They are orthogonal', True), ('They have the same length', False), ('They are equal', False)], 'A vanishing sum of products means a right angle, unless a vector is zero.'),
          Q('What is the shape of `(3, 2) @ (2,)`?', [('`(3,)`', True), ('`(3, 2)`', False), ('`(2,)`', False)], 'The inner lengths match, and the three rows survive as a flat result.'),
          Q('The gradient of a loss is `(4, −1)`. Which step goes downhill for a small learning rate?', [('Subtract a positive multiple of that gradient', True), ('Add a positive multiple of that gradient', False), ('Set both weights to 0', False)], 'The gradient points uphill. Descent walks the other way.'),
          Q('A batch of 40 rows uses a sum of per-row gradients, and a colleague doubles the batch to 80 similar rows. What happens to a step that was stable before?', [('The update roughly doubles, unless the learning rate is reduced', True), ('The update is unchanged, because gradients ignore batch size', False)], 'A sum grows with the number of rows. A mean would not.')),
    PROJECT('mlmath-project', 'Fit a line with manual gradient steps', 'intermediate', 35,
            ['dot product', 'mean squared error', 'gradient descent'],
            H3('Start from two points'),
            P('Use the points `(2, 5)` and `(4, 7)`, or two points of your own with different inputs. Represent each example as `(1, x)` so that the first weight is the intercept. Start both weights at 0.'),
            H3('Write the loss and the gradient'),
            P('Implement mean squared error and the averaged gradient in plain Python or in NumPy. Check one gradient by a numerical nudge before you trust the loop.'),
            H3('Step until the loss is small'),
            P('Choose a learning rate that lowers the loss on the first step. Repeat until the mean squared error is below a threshold you write down in advance, or until a step limit is reached. Print the weights and the loss at the start, after the first step, and at the end.'),
            H3('Optional picture'),
            P('If you want a drawing, [Data Science](#datascience) already plots points and a line. The picture is optional. The printed loss is not. A falling loss with a remaining gap to the two points is a successful first fitter. A rising loss is a step-size problem, not a reason to invent a new formula.')),
    H2('See it for real: one step on a tiny table', 'real'),
    P('Run NumPy locally for this step. The page runner cannot import it. Save the three rows as a tiny CSV, or keep the same table as text. Form `X` with a leading column of ones, form `y`, take one averaged gradient step, and compare the loss before and after. Each prediction below is `np.dot(row, w)`.'),
    FILE('one_step.py', '''
    import numpy as np

    text = "vibration,hours\\n3,10\\n1,4\\n5,14"
    rows = [line.split(",") for line in text.splitlines()]
    X = np.array([[1.0, float(v)] for v, _ in rows[1:]])
    y = np.array([float(h) for _, h in rows[1:]])
    w = np.zeros(2)
    pred = np.array([float(np.dot(row, w)) for row in X])
    resid = pred - y
    before = float(np.mean(resid ** 2))
    grad = 2 * X.T @ resid / len(y)
    w = w - 0.05 * grad
    after = float(np.mean((np.array([float(np.dot(row, w)) for row in X]) - y) ** 2))
    print("X")
    print(X)
    print("y", y)
    print("loss before", round(before, 3), "after", round(after, 3))
    print("weights", np.round(w, 3))
    '''),
    P('That local run printed `loss before 104.0 after 6.714` and `weights [0.933 3.467]`. Change the rate to 0.5 and run the file again. If the loss rises, you have reproduced the lesson of the worked section on a slightly larger table. A page run of the same arithmetic, without NumPy, is only a check of the numbers.'),
    RUN('''
    text = "vibration,hours\\n3,10\\n1,4\\n5,14"
    rows = [line.split(",") for line in text.splitlines()]
    X = [[1.0, float(v)] for v, _ in rows[1:]]
    y = [float(h) for _, h in rows[1:]]
    w = [0.0, 0.0]
    pred = [sum(a * b for a, b in zip(row, w)) for row in X]
    resid = [p - t for p, t in zip(pred, y)]
    before = sum(r * r for r in resid) / len(y)
    grad = [2 * sum(resid[i] * X[i][j] for i in range(len(y))) / len(y) for j in range(2)]
    w = [w[j] - 0.05 * grad[j] for j in range(2)]
    after = sum((sum(a * b for a, b in zip(row, w)) - t) ** 2 for row, t in zip(X, y)) / len(y)
    print("X", X)
    print("y", y)
    print("loss before", round(before, 3), "after", round(after, 3))
    print("weights", [round(v, 3) for v in w])
    ''', 'X [[1.0, 3.0], [1.0, 1.0], [1.0, 5.0]]\ny [10.0, 4.0, 14.0]\nloss before 104.0 after 6.714\nweights [0.933, 3.467]'),
    P('The rows of `X` are `(1, 3)`, `(1, 1)` and `(1, 5)`. The targets are 10, 4 and 14, so a slope near 2.5 and a small intercept would already be close. One step from zero does not finish that fit. It does move both weights in the right direction and drops the loss from 104 to about 6.7. A plot of the three points is optional; [Data Science](#datascience) is the home of that drawing. The numerical comparison is the check that matters here.'),
    P('The same five lines, with a loop around the gradient, are a trainer. Stop when the loss is small, or when a validation split from [Machine Learning Fundamentals](#ml) stops improving. Do not add a test-set row to `X` while you are still choosing the learning rate.'),
    P('Read the three rows as vectors. After the constant feature is added, the examples are `(1, 3)`, `(1, 1)` and `(1, 5)`. Their targets rise with the second coordinate, so a positive slope is plausible before any training. The starting weights `(0, 0)` predict 0 for every row. The residuals are the negated targets, and the starting mean squared error is `(100 + 16 + 196) / 3 = 104`. That matches the printed 104.0. After one step the weights are about `(0.933, 3.467)`, which is already a positive intercept and a large slope, and the loss has fallen to about 6.714. The slope overshot the roughly 2.5 that a visual fit might suggest, and the intercept has not yet settled. Further steps would trade those two weights against each other.'),
    P('Try the same table with the intercept column removed, so that `X` holds only the vibration values. The model can then only draw a line through the origin. On these three points that line cannot fit well, because a vibration of 1 already needs a target of 4. The loss will stall above zero. That stalled loss is a modelling limit, not a gradient bug. Adding the constant feature is what lets the intercept move. The shape of `X` changes from `(3,)` or `(3, 1)` to `(3, 2)`, and the weight vector grows from one number to two. Print those shapes before you compare the two runs.'),
    P('If you copy this pattern to a larger table, keep the split rules from the previous chapter. Fit any scale on the training rows only. Keep a validation set for the learning rate. Keep a test set for the last report. The arithmetic of one step does not change when the table grows. The opportunities to leak information do.'),
    P('A local script can read the same three rows from a CSV file with the `csv` module or with `np.loadtxt`. The listing used a string so the numbers stay visible. Once `X` and `y` exist, the NumPy step does not care where the numbers were stored.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Carry three checks into the next chapter. First, write the shape of every array before you multiply. Second, compute one gradient by hand, or by a secant, on a batch small enough to print. Third, print the loss before and after the first step. If those three checks pass, a perceptron score is a dot product you already trust, and a descent loop is the one-step update repeated. Next: [Linear Models from Scratch](#ml-linear), which uses this notation for a perceptron, a logistic model and repeated descent. Trees come after that, and they ask questions instead of taking dot products.'),
]

CHAPTER = chapter('ml-maths', 'Maths for Machine Learning: Vectors, Matrices and Gradients',
                  'Vectors, matrix products and gradients, with the shapes that NumPy will refuse.', 'ml', 180,
                  ['Treat a feature vector as an ordered list, compute its length, and read a dot product as alignment',
                   'Multiply a matrix by a vector and say which row produced which output',
                   'Compute a derivative and a pair of partial derivatives of a small squared loss',
                   'Assemble a gradient and take one descent step on two weights',
                   'Use NumPy `np.dot`, `@`, `shape` and broadcasting without treating them as a black box'],
                  blocks, [('feature vector', 'an ordered list of numbers that describe one example'),
                           ('dot product', 'the sum of products of matching coordinates, a measure of alignment'),
                           ('matrix', 'a rectangular table of numbers, with a row count and a column count'),
                           ('partial derivative', 'the derivative with respect to one input while the others are held still'),
                           ('gradient', 'the vector of partial derivatives, pointing uphill'),
                           ('learning rate', 'the size of each optimisation step')],
                  part='mlearn', file='0825',
                  needs=['ml', 'stats', 'py-data'],
                  summary=[
                      'A feature vector is an ordered list. Length is the distance from the origin. The dot product is positive, zero or negative according to alignment, and zero means orthogonal directions.',
                      'A matrix–vector product dots each row of weights with the input. Shape `(m, n) @ (n,)` yields `(m,)`. `(n,)` and `(n, 1)` are different objects.',
                      'A derivative is a slope, not a function value. A partial derivative holds the other weights still. The gradient is the vector of those partials and points uphill.',
                      'One descent step subtracts the learning rate times the gradient. A large rate can raise the loss even when the direction is right. A batch gradient is usually a mean.',
                      'NumPy `@` and `+` follow shape rules and refuse a mismatch. Print the shapes. The next chapter trains a linear model with this notation.',
                  ])
