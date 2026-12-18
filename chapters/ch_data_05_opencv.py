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
    H2('Threshold and mask', 'threshold'),
    P('''A histogram counts pixels in intensity buckets. A global threshold compares every pixel with one cutoff. Otsu’s rule selects a threshold by separating two assumed intensity classes. Adaptive thresholding uses local neighbourhoods when illumination differs across the image. Masks can be combined with bitwise AND, OR and NOT and applied to the colour image.'''),
    H2('Slide a small kernel', 'kernel'),
    P('''Place a kernel over a neighbourhood. Multiply the corresponding cells and add. A box blur averages its neighbours. A Gaussian blur gives closer pixels more weight. A sharpening kernel emphasises local differences. Many image libraries implement the sliding step as cross-correlation without flipping the kernel; convolution in the strict mathematical sense flips it. State how you handle edges of the image.'''),
    P('''Sobel X and Y estimate horizontal and vertical changes. A gradient magnitude can be thresholded to mark strong changes. Canny smooths, estimates gradients, thins the responses and uses two thresholds to keep weaker edges connected to stronger ones.'''),
    WIDGET('cvkernel'),
    RUN('''
    pixels = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    sobel_x = [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]
    print(sum(p * w for row, weights in zip(pixels, sobel_x) for p, w in zip(row, weights)))
    '''),
    H2('Clean regions and measure shapes', 'shapes'),
    P('''Erosion shrinks foreground areas and dilation expands them. Opening erodes then dilates to remove small foreground specks; closing dilates then erodes to fill small gaps. Connected components label discrete regions. Contours describe their boundaries. Bounding boxes make it easier to report size and position, though a box alone does not describe the full outline.'''),
    H2('Change the geometry', 'geometry'),
    P('''Resize with an interpolation appropriate to the data. Nearest-neighbour preserves classes in a label mask; bilinear interpolation blends image values. An affine transform preserves parallel lines. A perspective warp can map a photographed quadrilateral to a flat rectangle. Template matching searches for a patch at a fixed scale and orientation; ORB uses keypoints and binary descriptors for more flexible matching.'''),
    H2('Practice', 'practice'),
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
                  blocks, [('kernel', 'a matrix of weights applied to a neighbourhood'),
                           ('morphology', 'shape changes produced by operations such as erosion and dilation'),
                           ('contour', 'a series of points on a region boundary')],
                  part='data', file='28.05-opencv.gm')
