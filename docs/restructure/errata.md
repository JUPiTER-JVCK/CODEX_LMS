# Suspected factual errors

Rule 7: a suspected error is written down here and not corrected inside a move or a merge. Gotti answers each line before the release (Task 6.1).

| Chapter and section | What the text says | What looks wrong, with a source | Answer |
| --- | --- | --- | --- |
| `formats/jpeg` | "an encoder makes six moves, and only one of them throws anything away" | Reducing the colour to 4:2:0 is one of the six and discards data too. The chapter's own checkpoint says so: "Shrinking the colour planes to 4:2:0 also discards data, but it is optional". | |
| `codes/lossy` | JPEG "stores the coarse ones exactly and the fine ones roughly" | The coarse patterns are divided and rounded too, only by smaller numbers. `formats/jpeg` says it right: "Rounding after division is where detail goes, most of all for the fine patterns". | |
| `codes/huffman` | ANS sits "in modern video, and in the [compressed models](#ai-inference) of the AI part" | `ai-inference` never mentions ANS; it makes models smaller by rounding the weights. Video is doubtful: H.264 and H.265 use CABAC, an arithmetic coder. ANS is in Zstandard, Apple's LZFSE and JPEG XL ([Wikipedia](https://en.wikipedia.org/wiki/Asymmetric_numeral_systems)). | |
| `codes/lz` | "packed data look random. So never compress twice" | The run directly above packs the packed log again, from 3,970 to 3,538 bytes, 11% smaller (recalculated). The advice is right, but the example contradicts it and the text does not say why. | |
| `os-internals/glossary-and-next-steps` | containers "consist of nothing but the parts from this chapter" | `containers` is built on namespaces and cgroups, and this chapter mentions neither. | |
| `algorithms`, opening | the ideas were "found between 1930 and 1980" | Borůvka's method for the minimum spanning tree is from 1926 ([Wikipedia](https://en.wikipedia.org/wiki/Bor%C5%AFvka%27s_algorithm)). Minor. | |
| `formats/polyglots` and `hack-web/uploads` against `sec-files/defence` | two tips: decide the type of an upload "from its bytes"; `sec-files`: "Do not guess the type. The upload form says what it wants" | Not a clear error, but three chapters give two different rules. One of them has to win when C18 is done. The sceptic prefers the rule in `sec-files`. | |
