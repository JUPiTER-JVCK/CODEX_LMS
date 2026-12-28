from lib import *

blocks = [
    P("[Clusters, Components and Links](#ml-unsup) treated a picture as a table of numbers and grouped digits by their 64 pixels. This chapter looks at what stands in such a table. A picture is a grid of numbers. Thresholding asks which pixels satisfy a rule; convolution asks how a pixel relates to its neighbours. Here you choose the numbers in the filter. In the next chapter a network learns them. OpenCV gives these operations names and efficient implementations. A tiny pixel grid makes the same operations visible without a camera."),
    CALLOUT('gotcha', 'Name the colour order at each boundary', 'OpenCV commonly reads images as BGR. Other displays expect RGB. An unlabelled channel swap makes a correct result look wrong.'),
    TABLE(['Representation', 'Shape or fields', 'Use'], [
        ['Greyscale', 'height × width', 'Intensity thresholding and gradients'],
        ['BGR or RGB', 'height × width × three channels', 'Colour images and display'],
        ['HSV', 'hue, saturation, value', 'Select a colour while tolerating some illumination change'],
        ['Mask', 'Binary pixel grid', 'Keep or reject each position'],
    ]),
    H2('Pixels and coordinates: find a pixel without looking at a picture', 'pixels'),
    P('A camera above a packing bench sees pale labels on a dark mat. Your program needs to locate the label and report its width. Before using a camera, build a tiny image whose answer you already know. Its top left pixel is at (0, 0). Moving right increases x. Moving down increases y.'),
    ASCII('''
           x →   0    1    2    3    4
    y = 0       20   20   20   20   20
    y = 1       20  180  200  180   20
    y = 2       20  170  160  170   20
    y = 3       20   20   20   20   20
    '''),
    ANAT('Crop the six label pixels', [
        ('image[', 'OpenCV’s Python bindings expose images as NumPy arrays.'),
        ('1:3,', 'Rows 1 and 2. Stop before row 3.'),
        ('1:4]', 'Columns 1, 2 and 3. The crop is two rows high and three columns wide.'),
    ]),
    P('Coordinates are usually written `(x, y)`, while an array lookup is `image[y, x]`. The brightest point is at (2, 1). Reverse those indices and you read 170 instead of 200. Test with a rectangular image so a swap is easier to spot.'),
    RUN('''
    image = [[20]*5, [20,180,200,180,20], [20,170,160,170,20], [20]*5]
    crop = [row[1:4] for row in image[1:3]]
    print(crop)
    print(image[1][2], image[2][1])
    ''', '[[180, 200, 180], [170, 160, 170]]\n200 170'),
    H2('Light, colour and greyscale: why the same label changes colour', 'light-and-colour'),
    P('Place a white shipping label on the packing bench. Cover half the bench with the shadow of your hand. The paper still looks white to you, yet a photograph might give the lit half a value near 225 and the shaded half a value near 110. A program that calls everything above 160 paper will see a label with a large piece missing.'),
    P('Think about the path from lamp to stored number. Light reaches the paper, the surface reflects part of it, the lens collects some of that reflection and the sensor records a response. Exposure, white balance and the camera’s processing change that response before a file appears on disk. [Digital Images](#images/raw) walks through those steps. Two identical labels under different lamps can be farther apart numerically than paper and cardboard under the same lamp.'),
    H3('What is lost in greyscale?'),
    P('Take a pixel represented by three eight-bit colour channels. OpenCV’s usual colour image from `imread` presents them in blue, green, red order. For its common BGR to grey conversion the approximate weights are 0.114 for blue, 0.587 for green and 0.299 for red. Our visual sensitivity differs across colours, which is one reason a simple average would give a different impression of brightness.'),
    RUN('''
    for b, g, r in [(0, 0, 255), (0, 130, 0), (255, 0, 0)]:
        grey = 0.114*b + 0.587*g + 0.299*r
        print((b, g, r), round(grey))
    ''', '(0, 0, 255) 76\n(0, 130, 0) 76\n(255, 0, 0) 29'),
    P('The red and green samples land on the same rounded value. A red stamp on that particular green background can disappear even in a perfectly focused photograph. Once we keep only the grey image we cannot tell which of the two colours produced 76. If colour identifies the stamp, inspect the individual channels before discarding them. If brightness identifies the paper, first see whether a lamp in a fixed position improves separation.'),
    H2('Thresholds and masks: which pixels satisfy a rule', 'threshold'),
    P('A histogram counts pixels in intensity buckets. A global threshold compares every pixel with one cutoff. **Otsu’s rule** selects a threshold by separating two assumed intensity classes: it looks for a cutoff that leaves one class dark and the other bright. On the grid of the first section, the dark mat sits near 20 and the label sits between 160 and 200, so a cutoff in the empty gap between those two heaps separates them. Adaptive thresholding uses local neighbourhoods when illumination differs across the image. Masks can be combined with bitwise AND, OR and NOT and applied to the colour image.'),
    H3('Put the cutoff on an actual pixel'),
    RUN('''
    rows = [[20,180,200,180,20], [20,170,160,170,20]]
    for threshold in [100, 160, 180]:
        print(threshold)
        for row in rows:
            print("".join("#" if v > threshold else "." for v in row))
    ''', '100\n.###.\n.###.\n160\n.###.\n.#.#.\n180\n..#..\n.....'),
    P('At 160 the bottom middle pixel disappears. OpenCV’s binary threshold uses a strict greater-than comparison. Equality goes to the background. Replace `>` with `>=` in the example and identify every changed pixel. A one-level difference can open a gap in a very thin stroke.'),
    CALLOUT('tip', 'Try a shadow', 'Subtract 90 from each label pixel in the second row. A threshold that worked in uniform light now loses that row. Inspect the distribution in each part of the image before deciding between local thresholding and improving the lighting.'),
    H2('Kernels and edges: slide a small filter', 'kernel'),
    P('''Place a kernel over a neighbourhood. Multiply the corresponding cells and add. A box blur averages its neighbours. A Gaussian blur gives closer pixels more weight. A sharpening kernel emphasises local differences. Many image libraries implement the sliding step as cross-correlation without flipping the kernel; convolution in the strict mathematical sense flips it. State how you handle edges of the image.'''),
    P('''Sobel X and Y estimate horizontal and vertical changes. A gradient magnitude can be thresholded to mark strong changes. The Canny method smooths first, but `cv2.Canny` does not: call `cv2.GaussianBlur` before it, or noise comes out as edges. Canny estimates gradients, thins the responses and uses two thresholds to keep weaker edges connected to stronger ones.'''),
    WIDGET('cvkernel'),
    RUN('''
    pixels = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    sobel_x = [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]
    print(sum(p * w for row, weights in zip(pixels, sobel_x) for p, w in zip(row, weights)))
    '''),
    H3('Separate the sign from the strength'),
    P('Choose Sobel X. Read the three columns as left, centre and right. The middle contributes zero. On a rising edge, the bright right column has a positive weight. On the falling edge the bright left column has a negative weight. An unsigned display clips negative numbers to black. Switch to thresholded edges to compare magnitudes instead.'),
    RUN('''
    for left, right in [(36, 220), (220, 36), (36, 36)]:
        gx = 4 * (right - left)
        print(gx, abs(gx), min(255, max(0, gx)))
    ''', '736 736 255\n-736 736 0\n0 0 0'),
    P('The factor four comes from the column weights 1, 2 and 1 for an edge that is uniform vertically. Use a signed or floating-point derivative before taking magnitudes. The lab fills missing neighbours with zeros. A dark border can therefore appear around an otherwise constant bright image.'),
    H2('Border rules: what a filter does at the edge of a photograph', 'border-rule'),
    P('Lay a strip of graph paper over a row of five grey pixels. Write 90 in every square. A three-pixel moving average at the middle clearly gives 90. Now move the centre of your strip to the first pixel. One square hangs off the photograph. No camera measured a number there, yet the average expects three numbers.'),
    TABLE(['Assumption outside the picture', 'First neighbourhood', 'Average'], [
        ['Black padding', '0, 90, 90', '60'],
        ['Copy the nearest pixel', '90, 90, 90', '90'],
        ['Reflect the next pixel', '90, 90, 90', '90'],
    ]),
    P('With black padding we have manufactured a dark edge in a constant scene. An edge detector run afterwards can report an outline exactly along the frame. This is especially confusing when the program processes many little tiles cut from one large image. Every tile boundary becomes a possible seam.'),
    H3('Separating two plausible rules'),
    P('Replace the first three values with 30, 90 and 150. Copying the nearest value gives the first window 30, 30, 90 and an average of 50. Reflecting across the first pixel without repeating it gives 90, 30, 90 and an average of 70. A constant test image could never have exposed this difference. In OpenCV look for `BORDER_REPLICATE` and `BORDER_REFLECT_101` on functions that accept a border mode.'),
    P('For a centred three-by-three filter on tiles, read an extra row and column from the original image along each internal edge. Filter the enlarged tile and keep only its intended middle region. The neighbouring values now come from the photograph itself. At the true outside boundary a rule is still needed.'),
    P('Draw two successive three-pixel averages. The second output at position five needs first-pass results at positions four through six. Those results reach back to position three and forward to seven in the original. Two passes need two extra pixels on each side for this calculation. Following the dependency backwards gives you the margin without guessing.'),
    H2('Shapes: clean regions and measure them', 'shapes'),
    P('''Erosion shrinks foreground areas and dilation expands them. Opening erodes then dilates to remove small foreground specks; closing dilates then erodes to fill small gaps. Connected components label discrete regions. Contours describe their boundaries. Bounding boxes make it easier to report size and position, though a box alone does not describe the full outline.'''),
    WIDGET('cvmask'),
    P('Untick the pinhole and choose Opening. The input contains a five-by-five square and one isolated pixel. Erosion keeps only centres where the entire three-by-three neighbourhood is foreground. Nine centres survive. Dilation expands those nine back to 25. The isolated pixel stays gone.'),
    P('Now restore the pinhole. Every candidate three-by-three patch in the square touches that hole. Opening can erase the entire square. Choose Closing and watch the hole fill. The speck survives too. The order of operations should follow the smallest real feature you need to keep.'),
    H3('Measure area and extent independently'),
    TABLE(['Measurement', 'Solid square', 'Same square with a pinhole'], [
        ['Foreground pixels in square', '25', '24'],
        ['Bounding box', '5 × 5', '5 × 5'],
        ['Fraction of box filled', '1.00', '0.96'],
    ]),
    P('A bounding box can hide missing material. A component count can change if diagonal contact counts as a connection. Choose four neighbours for edge contact or eight for edge and corner contact, and include the choice with the measurement.'),
    H2('Geometry: resize, warp and match', 'geometry'),
    P('Resize with an interpolation appropriate to the data. Nearest-neighbour copies the nearest source pixel and so preserves classes in a label mask; bilinear interpolation blends neighbouring image values. An affine transform preserves parallel lines: a square can become a parallelogram, but not a general four-sided figure. A perspective warp can map a photographed quadrilateral to a flat rectangle. Template matching searches for a patch at a fixed scale and orientation.'),
    P('**ORB** is a matcher for harder cases. A **keypoint** is a distinctive spot such as a corner. A **binary descriptor** is a short string of bits that describes the neighbourhood of that spot, so two pictures can be matched even after a turn or a change of scale.'),
    H3('Resize a mask without inventing a class'),
    P('Say 0 means background, 1 means label and 2 means tape. You have two adjacent pixels with classes 0 and 2. Linear interpolation at the midpoint would create a label out of thin air. Edit the factor below to enlarge each source pixel three times instead of twice.'),
    TRY('Stretch a scan line by repeating the nearest sample',
        '''
        row = [0, 0, 2, 2]
        factor = 2
        for x in range(len(row) * factor):
            print(row[x // factor])
        ''',
        '''
        const row = [0, 0, 2, 2];
        const factor = 2;
        for (let x = 0; x < row.length * factor; x++) {
            console.log(row[Math.floor(x / factor)]);
        }
        '''),
    P('For a photograph there is a different tradeoff. Nearest-neighbour enlargement creates blocks. Blending smooths transitions and can blur thin strokes. When shrinking an image, average over a source region to reduce aliasing. Test the effect on the smallest barcode line you want to preserve.'),
    H3('Convert a measurement back to the camera frame'),
    P('Crop a region starting at x = 30 and y = 10, then enlarge that crop by two. A box in the enlarged view starts at (8, 6) with size 12 by 10. Undo the scale first, then add the crop offset to the position only. The camera box starts at (34, 13) and measures 6 by 5.'),
    H2('Resampling: where does a rotated pixel land?', 'image-resampling'),
    P('Imagine turning a square photograph five degrees while keeping the monitor still. A point that used to sit exactly on the centre of a screen pixel now usually lands between centres. If we take every source pixel, rotate its position and round the answer, some destination pixels get two visitors and others get none. The resulting holes are an artefact of how we filled the image.'),
    P('A common solution is to visit each destination pixel once and trace backwards through the transformation. Where in the original photograph did this point come from? The answer may be a fractional coordinate. An interpolation rule decides what value to read there.'),
    P('Consider the four source values around a point one quarter of the way from left to right and halfway down. The top two are 20 and 100. The bottom two are 60 and 140. Along the upper edge, a quarter of the difference added to 20 gives 40. Along the lower edge we get 80. Halfway between those two estimates lies 60. This is **bilinear interpolation**, two horizontal blends followed by a vertical one.'),
    P('Numbers that name categories, as in a map of object IDs, must not be blended: read them with nearest-neighbour sampling, as when you [resize a mask without inventing a class](#opencv/resize-a-mask-without-inventing-a-class).'),
    P('Try writing a four-by-four checkerboard of alternating black and white values. Keep every second pixel in both directions starting from the upper left. You get a solid colour. Start one column later and the colour reverses. This is aliasing. ([Why](#sound/aliasing).) Reducing a photograph usually benefits from averaging information over the area represented by each new pixel. A transformation that preserves categories and one that preserves average brightness solve different problems.'),
    H2('Calibration: turning pixels into measurements', 'calibration'),
    P('The packing team needs to reject labels narrower than 48 millimetres. A rectangle fitted to one image measures 240 pixels across. Is the label wide enough? A pixel counts samples in an image. To infer a length on the bench we need something of known size photographed under the same conditions.'),
    P('Place a 100 mm reference strip flat beside the label and parallel to the width being measured. Suppose it spans 500 pixels. Each millimetre spans five pixels in this area. Dividing 240 by five gives 48 mm, exactly at the decision boundary. Before reporting success, move the detected left edge one pixel inward and the right edge one pixel inward. The width drops to 238 pixels, or 47.6 mm.'),
    H3('What makes the scale unreliable?'),
    P('A label on top of a tall box is closer to the camera than a ruler on the bench. In a simple pinhole model the image size is proportional to physical size divided by distance from the camera. Halving the distance doubles the image size. A fixed scale taken from the bench would overestimate the label on the box.'),
    P('An angled camera creates another problem. The far side of a rectangular mat appears narrower than the near side. If the targets lie on the same flat surface, four known corners in general position can define a perspective transformation into a measured rectangle. Use extra marks inside the rectangle to check the result. The four fitted corners alone are a poor test because the mapping was chosen to fit them.'),
    P('Photograph a known label at the centre and at each corner of the working area. Repeat after moving the lamp. Record the spread of measured widths and keep examples near the limit for manual review. If the spread is a millimetre, reporting three decimal places creates an impression the apparatus cannot support. Decide how to handle uncertain readings before connecting the measurement to a reject mechanism.'),
    H2('Practice', 'practice'),
    EX('opencv-ex-bounds', 'Measure a foreground rectangle', 'py',
       'Given a rectangular list of rows containing zeros and ones, return (left, top, width, height) enclosing all ones. Return None for no foreground. A single pixel has width and height one.',
       '''
       def bounds(mask):
           pixels = [(x,y) for y,row in enumerate(mask) for x,v in enumerate(row) if v]
           if not pixels:
               return None
           xs, ys = zip(*pixels)
           return min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1
       ''',
       starter='def bounds(mask):\n    return None',
       hints=['The rightmost foreground coordinate is inclusive. Count both endpoints.', 'Collect all `(x, y)` with a one, then take `min` and `max` of each coordinate.'],
       check='assert bounds([[0,1,0],[0,0,1]]) == (1,0,2,2)\nassert bounds([[0],[1]]) == (0,1,1,1)\nassert bounds([[0,0]]) is None',
       why='From pixel 3 to pixel 7 there are five pixels and not four. This “plus one” is the most frequent mistake in image measurement, and on a label 48 pixels wide it is already two per cent.'),
    EX('opencv-ex-restore', 'Map a box back to its source', 'py',
       'Given (x, y, width, height) in an enlarged crop, an original (left, top) offset and a positive scale, return the original box using continuous coordinates. Keep fractional results.',
       '''
       def original(box, offset, scale):
           x, y, w, h = box
           left, top = offset
           return left + x/scale, top + y/scale, w/scale, h/scale
       ''',
       starter='def original(box, offset, scale):\n    return box',
       check='assert original((8,6,12,10),(30,10),2) == (34,13,6,5)\nassert original((1,3,5,7),(0,1),2) == (0.5,2.5,2.5,3.5)',
       hints=['Undo the steps in reverse order: divide by the scale first, then add the offset.', 'Width and height are lengths. The offset does not concern them.'],
       why='Position and size behave differently: a shift moves the position only, a scale changes both. Keep fractions until the end. Rounding at each step adds up.'),
    EX('opencv-ex-kernel', 'Apply a 3 × 3 kernel at a pixel', 'py',
       'Multiply the centred neighbourhood by the kernel without flipping. Return the raw weighted sum, using zero outside the image.',
       '''
       def at(image, kernel, y, x):
           h, w = len(image), len(image[0])
           total = 0
           for dy in (-1, 0, 1):
               for dx in (-1, 0, 1):
                   iy, ix = y + dy, x + dx
                   if 0 <= iy < h and 0 <= ix < w:
                       total += image[iy][ix] * kernel[dy+1][dx+1]
           return total

       print(at([[1,2,3],[4,5,6],[7,8,9]], [[-1,0,1],[-2,0,2],[-1,0,1]], 1, 1))
       ''',
       starter='def at(image, kernel, y, x):\n    return image[y][x]',
       check='assert at([[1,2,3],[4,5,6],[7,8,9]], [[-1,0,1],[-2,0,2],[-1,0,1]], 1, 1) == 8\nassert at([[2]], [[1,1,1],[1,1,1],[1,1,1]], 0, 0) == 2',
       hints=['The neighbour at `(dy, dx)` belongs to the weight `kernel[dy+1][dx+1]`.', 'Check that the neighbour lies inside the picture before you read it. In Python an index of −1 does not fail. It reads the last row.'],
       why='The check at the border is the important part. Without it, Python would silently take the opposite edge of the picture, and only the outermost pixels would be wrong.'),
    CHECK('opencv-check', 'Check your understanding',
          Q('Which channel order does imread usually produce?', [('RGB', False), ('BGR', True)], 'Convert explicitly before sending to an RGB display.'),
          Q('Which threshold can vary across a picture?', [('Adaptive', True), ('A fixed global cutoff', False)], 'It calculates a cutoff from the local neighbourhood.'),
          Q('What does a box blur do?', [('Average neighbours', True), ('Return every original byte unchanged', False)], 'Its kernel weights are equal.'),
          Q('Which operation closes small gaps in a binary region?', [('Closing', True), ('Erosion alone', False)], 'Dilation bridges the gap before erosion restores the region.'),
          Q('Which interpolation is suitable for categorical masks?', [('Nearest-neighbour', True), ('Bilinear averaging of label IDs', False)], 'A new fractional label has no defined class.')),
    PROJECT('opencv-project', 'Measure rectangles in a synthetic image', 'intermediate', 60, ['thresholds', 'edges', 'measurements'],
            H3('Build a fixture'), P('Create a grid with two bright rectangles and a few stray pixels. Document the expected region count and bounds.'),
            H3('Tune in the lab'), P('Compare a smoothing kernel and Sobel. Try high and low thresholds and notice which pixels change class.'),
            H3('Measure with OpenCV'), P('Threshold your image, remove specks with opening and measure connected components. Report the results for both a clean image and one with uneven lighting.')),
    H2('See it for real: file and camera processing', 'real'),
    P('Install the libraries with `python3 -m pip install numpy opencv-python`. With NumPy and OpenCV installed locally, reproduce the clean square. The mask uses values 0 and 255. Label zero belongs to the background, so the single remaining foreground component is at index one. Expect `1 [3, 3, 5, 5, 25]`.'),
    FILE('square.py', '''
    import cv2 as cv
    import numpy as np

    mask = np.zeros((11, 11), dtype=np.uint8)
    mask[3:8, 3:8] = 255
    mask[1, 1] = 255
    element = np.ones((3, 3), dtype=np.uint8)
    clean = cv.morphologyEx(mask, cv.MORPH_OPEN, element,
                            borderType=cv.BORDER_CONSTANT, borderValue=0)
    n, labels, stats, centres = cv.connectedComponentsWithStats(clean, connectivity=8)
    print(n - 1, stats[1].tolist())
    '''),
    P('Compare the intermediate masks with the [OpenCV morphology tutorial](https://docs.opencv.org/4.x/d9/d61/tutorial_py_morphological_ops.html). Then use the [filtering guide](https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html) to choose between averaging a patch and taking its median when the noise consists of isolated bright pixels.'),
    FILE('edges.py', '''
    import cv2

    image = cv2.imread("fixture.png")
    if image is None:
        raise SystemExit("Could not open fixture.png")
    grey = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    cv2.imwrite("edges.png", cv2.Canny(grey, 40, 100))
    '''),
    FILE('camera.py', '''
    import cv2

    source = cv2.VideoCapture(0)
    try:
        while source.isOpened():
            ok, frame = source.read()
            if not ok:
                break
            cv2.imshow("Greyscale", cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
            if cv2.waitKey(1) & 255 == ord("q"):
                break
    finally:
        source.release()
        cv2.destroyAllWindows()
    '''),
    P('Use opencv-python for a local graphical preview or opencv-python-headless for a noninteractive pipeline. On macOS, grant the calling terminal app camera access only for the camera example. For offline batch processing, open files and write results without imshow.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('In this chapter you chose the masks and the features by hand. Next: [Neural Networks from Scratch](#ml-neural) learns them from examples. Return to [File Formats](#formats) for image bytes and [Machine Learning](#ml) for using image-derived features in a model. The project [Teach a Page to Read Digits](#pr-digits) uses a network from Neural Networks from Scratch and a page from The DOM.'),
]

CHAPTER = chapter('opencv', 'Computer Vision with OpenCV',
                  'Follow an image from pixel values through masks and features.', 'ml-unsup', 80,
                  ['Identify channel and coordinate conventions', 'Explain kernels and thresholds', 'Measure connected regions'],
                  blocks, [('structuring element', 'the footprint of neighbours examined by a morphological operation'),
                           ('opening', 'erosion followed by dilation with the chosen structuring element'),
                           ('bounding box', 'a rectangle enclosing the points or pixels of interest'),
                           ('kernel (image filter)', 'a matrix of weights applied to a neighbourhood'),
                           ('morphology', 'shape changes produced by operations such as erosion and dilation'),
                           ('contour', 'a series of points on a region boundary')],
                  part='data', file='28.05-opencv.gm',
                  needs=['formats', 'py-data', 'ml-unsup'],
                  summary=[
                      'A picture is a grid of numbers. Coordinates are usually `(x, y)`, while an array lookup is `image[y, x]`. OpenCV commonly reads colour as BGR.',
                      'A threshold turns a rule into a mask. Otsu’s rule looks for a cutoff between two assumed intensity classes.',
                      'A kernel slides a small filter over each neighbourhood. State the border rule, because a value outside the photograph was never measured.',
                      'Nearest-neighbour sampling keeps class numbers; blending invents a class between two labels. A known length in the same plane turns pixels into millimetres.',
                      'In this chapter you choose the numbers in the filter. The next chapter lets a network learn them.',
                  ])
