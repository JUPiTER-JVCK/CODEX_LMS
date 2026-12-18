# Data, SQL, ML, and OpenCV

Follow the six chapters in the [curriculum map](Curriculum-and-Book-Map.md) from CSV through SQL, data science, data mining, OpenCV, and machine learning. Start by recording which columns are missing, invalid, or duplicated. Then compare a query or model against a result you can explain by hand.

Use the book's offline exercises for the introductory examples. For the local examples, create a virtual environment in your own working directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install pandas opencv-python scikit-learn
python -c 'import pandas, cv2, sklearn, sqlite3'
```

Python includes `sqlite3`. OpenCV imports as `cv2`, and scikit-learn imports as `sklearn`. Use the supplied examples and split training and evaluation data before fitting transformations or models.
