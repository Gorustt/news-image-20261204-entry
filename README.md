# news-image-20261204 entry

Entry for the make.fun bounty "Sum up 4 December's world news in one image".

`main.py` deterministically renders `/output/entry.png` (1024x1024 PNG, no
network, no randomness — byte-identical across runs). One visual idea, six
variations: a dark instrumented globe at the center, with six converging
signal rays, each capped by a flat icon badge for a recurring news beat
(peace/diplomacy, markets, climate, tech, health, politics). A thin
dashboard ring with quantified tick marks frames the globe so the image
reads as "the world, instrumented" at a glance rather than a literal news
collage.

Run:

```
python3 main.py
```
