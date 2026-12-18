# Where the safe zone comes from

The numbers live in [`cover_spec.yaml`](../src/hongbao_cover/data/cover_spec.yaml). This note is why they look like that. The Chinese note at [spec.md](spec.md) is the longer one.

This is not WeChat's specification. The bands were measured on a real open-packet screen and checked against a private set of covers in November 2026. If the client changes, the numbers go stale. Platform review is the only approval that counts.

## What covers the picture

The upload file is a 957×1278 JPEG of at most 500,000 bytes.

On the open-packet screen:

- avatar and nickname sit near 24% of the height
- the greeting sits near 33.5%, in a cream close to `#F8E0B4`
- the detail page crops about the top 20%
- the Open button is centered at y=1225 with radius 140, so its top is y=1085, one pixel above the 85% line
- the lid arc is about y=1178 at the sides and y=1240 in the middle

So 0–43% and 85–100% are the wrong place for a subject. 45–78% is the right place, with 12% margins on the sides. The anchor is 61%. The gaps at 43–45% and 78–85% are transitions and are not failures on their own.

## Pattern is not a subject

An early checker treated any edge as a subject. Full-bleed brocade then failed every time.

Two measurements:

- Fine edges. They fire on pattern and on subjects. Reported, never decisive.
- Coarse contrast. A box blur of radius 16, then p90 minus p10 inside a cell. Dense pattern falls to about 5 or below. Strokes and type stay up in the 35–160 range. A seal is around 10.

A forbidden band fails at coarse contrast 8. The subject box is the cells at or above 12. Both cuts are heuristics from that sample set.

The band test only looks inside the 12–88% horizontal span. Something hugging the extreme side is caught by the subject box instead.

## The 43.4% false failure

The subject box used to be reported on a 5% grid. Ink that started at 43.4% was charged to the whole cell above it and printed as 40%, then failed.

Pixel refinement fixed the grid. It did not fix the blur. The blur spreads an edge by about one radius, 16 pixels, roughly 1.25% of the height. High-contrast strokes that start at 43.4% measure at 42.4%. The tolerance is 2 points, down to 43%, so 42.4% still fails.

Before comparing the box to 45–78%, this package pulls each edge in by one blur radius. The 43.4% strokes then pass, within a point of the truth. Strokes that really start at 40% still fail, and the occlusion band fires as well.

`test_blur_halo_does_not_condemn_a_43_percent_edge` locks this.

## Other limits

- Hairline type can sit under the threshold. That is a hint, not a failure.
- A broad soft gradient is called a subject.
- Integer grid division drops the last ~18 rows from the coarse subject grid. The forbidden bands use exact pixel bounds.
- A source more than 3% off 3:4 is center-cropped on export. That is a hint. Check again after export.
- Export converts to RGB and writes a JPEG. It does not manage an ICC profile, so don't call it a strict sRGB pipeline.
- A centroid outside 50–72% is a hint. 61% is an anchor, not a fail line.

## The proof sheet

The right-hand panel is a popup drawn from these pixel values: nickname, greeting, gold button, lid. It is not a screenshot of WeChat, and it is not something to upload. It exists so you can see a collision.
