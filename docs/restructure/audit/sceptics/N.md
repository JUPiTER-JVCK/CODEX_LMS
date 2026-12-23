# Sceptic, group N

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** ml, ml-linear, ml-trees, ml-neural, opencv, ai-train, ai-foundations

**Tested:**

- N1 `ml/hidden-layers` and the XOR subsection of `ml/generalisation` to `ml-neural` after `watch`. N2 `ml/point-in-time` takes "Draw the prediction deadline" from `splits`. N3 `gradient-intuition` before `fit`. N4 Overfitting: home `ml-trees/overfit`. N5 Sigmoid, softmax, one gradient step: home `ml-linear/logistic`. N6 Trim in `opencv/image-resampling`.

**Result:**

**N1** KEEP. Home `ml-neural`, directly after `watch`: `ml/hidden-layers` first, then "Wire a network that can separate opposites" as its subsection. Two sentences stay in `ml/generalisation`; one says what backpropagation finds.
Decides: `watch` has "A sum of sums is just another sum", `hidden-layers` "stacking more straight-line transformations alone could never achieve". The XOR ending "We chose the weights by hand. A training algorithm would start with different weights" leads into `backprop`; its engine uses `.relu()`. Times stay in range: `ml` at least 77, `ml-neural` at most 73.
Not listed: ReLU would then be introduced three times; `watch` keeps the definition.

**N2** CHANGE. Home `ml/point-in-time`. The subsection moves in after the opening paragraph, with drawing and table; "Write two times above every measurement" follows. The opening scenario is told once. "Hold out later days…", "To test a new fleet…" and "The right split depends…" stay in `splits`, but "Remove training windows whose labels reach into the evaluation period" goes along: only the drawing introduces "label window".
Decides: "likely to fail by 18:00" and "a failure occurred by six" are the same forecast, with the same repair code.
Not listed: same chapter, same ID, so no redirect. "Fit a baseline" does not need the drawing.

**N3** KEEP. `ml/gradient-intuition` stands between `point-in-time` and `fit`. Nothing merges, no redirect.
Decides: `fit` says "Gradient descent takes steps opposite the gradient of a loss" without saying what a gradient is; `gradient-intuition` measures it by nudging and takes no result from `fit`. Its end, "Averaging gradients across a batch", prepares the lab in `fit`, which "uses several training points".
Not listed: "loss" now appears first in `gradient-intuition` ("decreases the loss") and needs half a sentence. It says "offset" where `fit` says "intercept"; name both once.

**N4** CHANGE. Home `ml/generalisation`, not `ml-trees/overfit`. No text moves. The glossary entry goes from `ai-train` to `ml`. `ai-train/finetune` keeps its sentence and links to `#ml/generalisation`. `ml-trees/overfit` stays whole as the worked case.
Decides between U16 and U17, for U17: `ml` defines it generally ("keeps training loss low while validation performance deteriorates") and `ml-check` asks for it. The text of `ml-trees/overfit` never uses the word and speaks only of trees, while `ai-train` means "a model with enough weights".
Not listed: `ml-linear`'s glossary uses "overfitting" before `ml-trees`.

**N5** CHANGE. Sigmoid, cross-entropy and softmax: home `ml-linear/logistic`. One gradient step: home `ml/gradient-intuition`, because `logistic` only states the result ("turns out to be beautifully simple"). Nothing moves or shrinks in `ai-foundations/predict`; it gets a link back.
Decides: "Train one weight" is not the same regression. It has no input, and its gradient is "predicted probability minus observed frequency". The box "Where did the examples go?" depends on that program ("this training loop").
Not listed: in `sampling`, the replacement for "Softmax appears again" must say that scores become probabilities, since the 66.5% depends on it.

**N6** KEEP. Home `opencv/geometry`, "Resize a mask without inventing a class". In `image-resampling` only "For a photograph, blending often produces…" shrinks to one sentence with a link. Backward mapping, bilinear calculation and chequerboard stay.
Decides: classes 0 and 2 "would create a label out of thin air", then one and three "might mean a label that never occupied that location": the same example, one section apart. The checkpoint on masks is prepared by `geometry`.
Not listed: the sentence must still name categories and nearest-neighbour, because the section ends "A transformation that preserves categories and one that preserves average brightness…". One `merged` ledger line for the paragraph.
