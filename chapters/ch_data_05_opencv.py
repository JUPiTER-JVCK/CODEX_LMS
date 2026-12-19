from lib import *

blocks = [
    P("A picture is a grid of numbers. Thresholding asks which pixels satisfy a rule; convolution asks how a pixel relates to its neighbours. OpenCV gives these operations names and efficient implementations. A tiny pixel grid makes the same operations visible without a camera."),
    CALLOUT('gotcha', 'Name the colour order at each boundary', 'OpenCV commonly reads images as BGR. Other displays expect RGB. An unlabelled channel swap makes a correct result look wrong.'),
    TABLE(['Representation', 'Shape or fields', 'Use'], [
        ['Greyscale', 'height × width', 'Intensity thresholding and gradients'],
        ['BGR or RGB', 'height × width × three channels', 'Colour images and display'],
        ['HSV', 'hue, saturation, value', 'Select a colour while tolerating some illumination change'],
        ['Mask', 'Binary pixel grid', 'Keep or reject each position'],
    ]),
    H2('Find a pixel without looking at a picture', 'pixels'),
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
    H2('Threshold and mask', 'threshold'),
    P('''A histogram counts pixels in intensity buckets. A global threshold compares every pixel with one cutoff. Otsu’s rule selects a threshold by separating two assumed intensity classes. Adaptive thresholding uses local neighbourhoods when illumination differs across the image. Masks can be combined with bitwise AND, OR and NOT and applied to the colour image.'''),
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
    H2('Slide a small kernel', 'kernel'),
    P('''Place a kernel over a neighbourhood. Multiply the corresponding cells and add. A box blur averages its neighbours. A Gaussian blur gives closer pixels more weight. A sharpening kernel emphasises local differences. Many image libraries implement the sliding step as cross-correlation without flipping the kernel; convolution in the strict mathematical sense flips it. State how you handle edges of the image.'''),
    P('''Sobel X and Y estimate horizontal and vertical changes. A gradient magnitude can be thresholded to mark strong changes. Canny smooths, estimates gradients, thins the responses and uses two thresholds to keep weaker edges connected to stronger ones.'''),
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
    H2('Clean regions and measure shapes', 'shapes'),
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
    H2('Change the geometry', 'geometry'),
    P('''Resize with an interpolation appropriate to the data. Nearest-neighbour preserves classes in a label mask; bilinear interpolation blends image values. An affine transform preserves parallel lines. A perspective warp can map a photographed quadrilateral to a flat rectangle. Template matching searches for a patch at a fixed scale and orientation; ORB uses keypoints and binary descriptors for more flexible matching.'''),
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
       hints=['The rightmost foreground coordinate is inclusive. Count both endpoints.'],
       check='assert bounds([[0,1,0],[0,0,1]]) == (1,0,2,2)\nassert bounds([[0],[1]]) == (0,1,1,1)\nassert bounds([[0,0]]) is None'),
    EX('opencv-ex-restore', 'Map a box back to its source', 'py',
       'Given (x, y, width, height) in an enlarged crop, an original (left, top) offset and a positive scale, return the original box using continuous coordinates. Keep fractional results.',
       '''
       def original(box, offset, scale):
           x, y, w, h = box
           left, top = offset
           return left + x/scale, top + y/scale, w/scale, h/scale
       ''',
       starter='def original(box, offset, scale):\n    return box',
       check='assert original((8,6,12,10),(30,10),2) == (34,13,6,5)\nassert original((1,3,5,7),(0,1),2) == (0.5,2.5,2.5,3.5)'),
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
       check='assert at([[1,2,3],[4,5,6],[7,8,9]], [[-1,0,1],[-2,0,2],[-1,0,1]], 1, 1) == 8\nassert at([[2]], [[1,1,1],[1,1,1],[1,1,1]], 0, 0) == 2'),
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
    P('With NumPy and OpenCV installed locally, reproduce the clean square. The mask uses values 0 and 255. Label zero belongs to the background, so the single remaining foreground component is at index one. Expect `1 [3, 3, 5, 5, 25]`.'),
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
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Return to [File Formats](#formats) for image bytes and [Machine Learning](#ml) for using image-derived features in a model.'),
]

CHAPTER = chapter('opencv', 'Computer Vision with OpenCV',
                  'Follow an image from pixel values through masks and features.', 'datamining', 85,
                  ['Identify channel and coordinate conventions', 'Explain kernels and thresholds', 'Measure connected regions'],
                  blocks, [('structuring element', 'the footprint of neighbours examined by a morphological operation'),
                           ('opening', 'erosion followed by dilation with the chosen structuring element'),
                           ('bounding box', 'a rectangle enclosing the points or pixels of interest'),
                           ('kernel', 'a matrix of weights applied to a neighbourhood'),
                           ('morphology', 'shape changes produced by operations such as erosion and dilation'),
                           ('contour', 'a series of points on a region boundary')],
                  part='data', file='28.05-opencv.gm')
