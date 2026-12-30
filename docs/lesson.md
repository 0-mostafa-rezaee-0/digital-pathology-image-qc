# Is this image good enough to score? Image quality control in digital pathology

A lesson in plain English. It stands alone: you do not need the code or the pictures. Every number about
"this project" was measured in this project, and every other number names its source.

## 1. The problem in one story

A patient has a lump removed. A lab technician cuts the tissue into slices thinner than a hair, puts a slice on a
glass slide, and stains it so that cells become visible. A machine called a **slide scanner** photographs the glass
at high magnification. A computer then counts cells in that photograph and reports a number. That number is a
**digital score**, and it can influence which treatment the patient gets.

Now suppose the slice folded over on itself, like a crease in a bed sheet. The computer does not know what a crease is.
It sees dark shapes and counts them. It still returns a number, and the number looks just as trustworthy as any other.

That is the problem this lesson is about. A score has no built-in warning light. Researchers who tested a prostate cancer
model on damaged images put it this way: the model "fails silently" (Schömig-Markiefka and colleagues, 2021).

**Quality control**, or QC, is the warning light. It is a separate check that looks at the image first and says one of
three things: pass, review, or reject.

If you come from voice science, you already know this idea. You would not measure jitter on a recording that is clipped,
or full of background noise. You check the signal first. Pathology images need the same habit.

## 2. The words you need

- **Tissue section**: the thin slice on the glass, usually about 4 micrometres thick.
- **Stain**: a dye that makes parts of cells visible.
- **H&E**: haematoxylin and eosin, the everyday stain. Nuclei turn blue-purple and the rest turns pink.
- **IHC**: immunohistochemistry. An antibody sticks to one protein, and a brown dye called **DAB** marks where it is. A
  blue dye shows all the other nuclei.
- **Ki-67**: a protein found in cells that are getting ready to divide. In Ki-67 IHC, dividing cells have brown nuclei.
- **Ki-67 index**: the percentage of nuclei that are brown. If 20 of 100 nuclei are brown, the index is 20%.
- **Tile**: a small square cut from the huge slide image. Here a tile is 512 by 512 pixels, about an eighth of a millimetre wide.
- **Artefact**: anything in the image that comes from handling or scanning and not from the patient's biology.
- **Optical density**: a measure of how much light the stain swallowed. Zero means clear glass. Twice as much dye gives twice
  the optical density, which is why software prefers it to raw brightness.

## 3. What can go wrong with an image

Think of the journey from patient to number. Each step can leave a mark.

1. **Cutting and mounting.** The slice can fold, tear, or trap an air bubble under the cover glass. A fold puts two or three
   layers on top of each other, so it looks dark.
2. **Staining.** The lab can stain for too long or too short a time. The image looks normal, only darker or paler.
3. **Handling.** Pathologists mark interesting areas with a felt pen. The scanner records the ink.
4. **Scanning.** Tissue is not perfectly flat, so part of the slide can be out of focus. Different scanner models also record
   colours differently.
5. **Saving.** Files are compressed to save space. Strong JPEG compression throws away detail and colour.

How common is this? In a study of 1,814 kidney biopsy slides, about 9% were unsuitable for computation (Chen and colleagues). In
two groups of prostate slides, software predicted that 10 to 11% were unusable (Haghighat and colleagues, 2022). So
roughly one slide in ten is a fair number to remember.

## 4. How a computer can see quality

The tool in this project uses simple measurements and no trained neural network, so each decision can be explained. It cuts
the image into cells of 128 by 128 pixels and asks five questions about every cell.

**Is there tissue here?** If less than a fifth of the cell is tissue, the cell counts as empty and is ignored.

**Is it sharp?** Blur removes fine detail and leaves coarse shapes. The tool measures how much fine detail a cell holds, then divides
by how much contrast the cell has overall. The division matters. Without it, a pale image looks blurred even when it
is sharp. In this project the same tissue was photographed by five scanners. The energy of the raw detail differed by a factor of about
5.5 between the scanners, only because some record paler colours. After the division, the scanners differed by a factor
of only 1.1. A threshold set on raw detail for one scanner would fail on the next.

**Is it pen ink?** The dyes used on tissue and the inks in felt pens absorb different colours of light. Blue ink swallows red and
green light and almost no blue light. Green ink lets green light through, which no tissue dye does. The tool looks for those
patterns in patches larger than one nucleus, so that a dark blue nucleus is not mistaken for ink.

**Is it too thick?** In normal tissue there are light gaps between the nuclei. In a fold, several layers overlap and even the gaps turn
dark. So the tool asks how dark the lightest quarter of the cell is.

**Is anything wrong with the whole image?** This covers strong compression, too few nuclei to count, and nuclei that are much
paler or darker than usual.

Cells with a problem are marked. If more than a tenth of the tissue is marked, the call is **review**. If more than half is
marked, the call is **reject**. The call always comes with a reason, such as "31% of the tissue is out of focus". A person can
check a reason. Nobody can check a bare "0.43".

## 5. A worked example by hand

### The score

A tile has 100 nuclei, 15 brown and 85 blue. The index is 15 divided by 100, or **15%**.

Now a fold covers part of the tile. Several layers lie on top of each other, so some blue nuclei look darker and 8 of them
cross the line and are called brown. Overlap also creates 5 extra dark shapes that are counted as brown nuclei.

- Brown: 15 + 8 + 5 = 28
- All nuclei: 100 + 5 = 105
- Index: 28 / 105 = **26.7%**

The tumour did not change, but the index almost doubled. The International Ki67 Working Group advises using Ki-67 for treatment decisions in
early breast cancer only when it is 5% or less, or 30% or more. A fold can push a middle value close to that upper line.

### The blur surprise

Blur the same tile. Pale nuclei fade into the background and are lost. Suppose one in five nuclei disappears, brown and blue
alike.

- Brown: 15 x 0.8 = 12
- All: 100 x 0.8 = 80
- Index: 12 / 80 = **15%**

The index did not move, because blur took the same share from the top and the bottom of the fraction. But a score that uses the
*number* of nuclei, such as cells per square millimetre, just fell by 20%. So the damage depends on the score as well as on
the defect.

### Luck

With few nuclei, chance alone moves the index. A rough guide is the standard error: the square root of p times (1 - p)
divided by n. For p = 0.15:

- n = 100 nuclei: square root of (0.15 x 0.85 / 100) = 0.036, so about 3.6 points
- n = 25 nuclei: square root of (0.15 x 0.85 / 25) = 0.071, so about 7 points

That is why the tool asks for review when fewer than 50 usable nuclei are left.

## 6. The experiment

The plan was simple. Take real Ki-67 tiles, damage them by known amounts, and ask two questions each time. How far did the
index move? And did the QC tool notice?

The tiles come from DeepLIIF, a public dataset in which the nuclei were annotated with the help of extra fluorescent stains on the same tissue. The rules were set on one group of tissue regions
and tested on 94 tiles from 47 other regions, with ten kinds of damage. **This damage was simulated by software.** Section 8 uses real damage.

### What moved the score

Here is the average change of the Ki-67 index, in percentage points, at one strong level of each defect:

- Tissue fold over half of the tile: 12.8 points
- 90% of the tissue missing: 8.4 points
- Tissue fold over a quarter of the tile: 7.5 points
- Stain 60% weaker: 6.6 points
- JPEG quality 5, extremely strong compression: 6.2 points
- Pen ink over half of the tile: 5.0 points
- Stain 80% stronger: 4.9 points
- Air bubble over half of the tile: 4.8 points
- Very strong blur, 6 pixels: 2.6 points
- JPEG quality 20, strong compression: 1.1 points
- Colour cast of 20%, red up and blue down: 0.8 points
- Scan 40% darker: 0.2 points

Three lessons stand out.

**Ugly is not the same as harmful.** A strong colour cast makes an image look terrible, and the index moved by only 0.8 points. The
score divides by the colour of clear glass before it starts, and that cancels the cast.

**Harmless-looking can be harmful.** A tissue fold over a quarter of the tile moved the index by 7.5 points, almost always upwards. Weak
staining looks like a perfectly normal image and moved it by 6.6 points, almost always downwards.

**Blur hurts counts more than ratios.** At the strongest blur the index moved by 2.6 points on average, but 28% of the nuclei were gone.

### The first version was wrong

The first set of rules followed common sense: warn about anything that looks bad. It was tested, and it failed. It flagged every image with a
colour cast, although the score did not care. It let more than half of the harmful folds through. Of the images whose index moved by more than 5
points it held back 60%. Of the images whose index hardly moved it held back 49%. A warning light that is on
half of the time, whatever happens, is not much of a warning light.

The second version was built around harm. Colour cast and a dark scan became notes that do not change the call. The rule about dark gaps
between nuclei was added for folds, and a check on how darkly the nuclei are stained was added for the staining problem. Then the rules were
frozen and tested on new tiles.

Version 2 held back 81% of the harmful images and 42% of the others. Of untouched tiles it held back 9%. It is better, and it is
still not good. It still let 40 of 164 harmful folds through, mostly small ones, as well as 27 of 103 harmful stain changes and 19 of 57 harmful bubbles. It also rejected every tile that was 40% darker, although the index had moved by only 0.2 points: the darkness fooled the rule for folds. These percentages also depend on which defects and amounts were put into the test.

The general lesson: do not judge a QC rule by whether the flagged images look bad. Judge it by whether the flagged images give wrong scores.

### Does it help to cut out the bad parts?

It sounds obvious that you should ignore the marked cells and score the rest. In small tiles that was only sometimes true.

For folds, leaving out the marked cells brought the index closer to its true undamaged value in 76% of the images: the average distance fell from 9.0 to 4.9 points. For pen ink it helped in only 38% of the images, and the average distance rose from 3.3 to 4.6. For partly blurred tiles it helped in 17%, and the distance rose from 1.6 to 4.0.

The reason is luck again. Cutting out half of a small tile removes half of the nuclei, and that adds random error. On a whole slide, with thousands
of nuclei left, the balance should shift towards cutting. This project did not test whole slides.

## 7. The colour trap: stain normalization

Labs and scanners give the same tissue different colours. A popular fix is **stain normalization**: change the colours of every image so
that they match one chosen **reference image**. Two classic methods are named after their authors. **Reinhard** matches the average and the spread
of the colours. **Macenko** finds the two stain colours in the image and scales each stain to the same maximum.

For H&E this can be reasonable. H&E is there to show shape, and nobody measures how pink a cell is.

For Ki-67 it is a trap. In Ki-67 the amount of brown *is* the measurement. Forcing every image to have the same amount of brown erases the very thing you
want to know. It is like setting every voice recording to the same loudness and then trying to measure loudness.

The project measured this on 94 untouched tiles:

- Without normalization, the index was off by 6.3 points on average compared with the annotation that comes with the dataset.
- With Reinhard, the error was 11.2 points, averaged over three different reference images.
- With Macenko, it was 14.0 points, again averaged over three.

The choice of reference decided the answer. With Macenko, the average index of the *same* tiles was 12% with one reference tile and
34% with another. Nothing about the patients had changed.

A gentler step, dividing by the colour of clear glass, did no harm: the error stayed at 6.3 points. It corrects the lamp and the scanner and does not touch the
stain.

Does normalization help where it is meant to, on H&E? The project counted nuclei in the same H&E tissue scanned on **five real scanners**. Without
normalization the five counts differed by 8% (coefficient of variation, the standard deviation divided by the mean). With Reinhard the figure was 2%, and with Macenko
4%. So here normalization did what it promises. These images have no annotation, so this shows whether the scanners agree, not whether they are right.

## 8. Real defects

Simulated damage is convenient but too tidy. So the tool was also run on images with real defects, in H&E.

The first test used patches of bladder cancer from one Dutch hospital, labelled by a trained researcher (the HistoArtifacts dataset). Share flagged:

- blur: 97% of 300
- folds: 91% of 128
- blood: 79% of 300
- damaged tissue: 46% of 300
- air bubbles: 0% of 300
- patches with no defect, where the right answer is zero: 5% of 300

The tool has no rule for bubbles, and it missed every one. That is a real gap, and it is worth saying out loud.

The second test used images from many hospitals (the TCGA@Focus dataset), and it was harder, because the blur there is often mild and covers only part
of the patch. At least one blurred cell was found in 79% of 142 out-of-focus patches and in 13% of 147 sharp ones. In 77% of 99 patches with **real pen
marks**, the tool found ink. Red ink is a known miss, because it looks like the pink of H&E.

One more surprise: almost a third of the files sampled from that dataset were completely black. Quality control starts with your own data.

### Would a neural network do better?

Partly. A network called DINOv2, trained on ordinary photographs, was used without changes, and a simple classifier was fitted on top. On test patches from the same
hospital it recognised 69% of the bubbles and 77% of the damaged tissue, which the simple rules mostly miss. But on images from other laboratories with no known defect it raised
false alarms on 36% of Ki-67 crops and 14% of H&E crops. It had learned one hospital well. The usual lesson applies: test on data from somewhere
else before you believe a number.

## 9. Limits

- The score itself is far from perfect. On 598 untouched tiles it is off by 6.2 points on average. That is larger than the effect of most defects in this
  study. A good image does not make a score right.
- The damage in section 6 was simulated and applied one kind at a time.
- Everything was tested on small tiles and not on whole slides.
- The Ki-67 tiles come from one dataset, with lung and bladder tissue. The file names suggest that the 47 regions are places on very few slides, so the results may say little about
  other patients. The limits for "too pale" and "too dark" belong to that dataset and must be set again for another
  lab.
- Nothing here was checked by a pathologist, and it is not a medical device.

## 10. Where this sits in the real world

Regulators already ask for this. The FDA class for pathology AI requires labels to say when a device may fail, for example with poor image quality. In
the review of one prostate cancer product, the pathologist must confirm that the image is not blurry and has no defects. The FDA has also cleared a tool whose
only job is QC: Aperio iQC DX, which flags artefacts in H&E and IHC slides and found out-of-focus areas with 93.67% sensitivity on 924 slides. For
research, HistoQC and GrandQC are the best-known open tools. HistoQC agreed with two experts on 94% and 97% of slides, about as well as the experts agreed with each
other (96%).

## 11. Check yourself

**1. Why does blur hardly change the Ki-67 index but strongly change the number of nuclei found?**
The index is a fraction. Blur removes brown and blue nuclei at a similar rate, so the top and the bottom shrink together. A count has nothing to cancel the loss.

**2. An image has an ugly yellow tint. Should QC reject it?**
Not because of the tint alone. First ask whether the score corrects for it. Here the score divides by the colour of clear glass, and the index barely moved.

**3. Why is stain normalization risky for Ki-67 but often acceptable for H&E?**
In Ki-67 the amount of brown is the measurement, and normalization forces it to match a reference image. In H&E the colour mainly helps you see shapes.

**4. A QC tool flags 95% of bad images. What else do you need to know?**
How many good images it flags. What "bad" means: bad-looking, or giving a wrong score. And whether it was tested on data from other laboratories.

**5. Why can cutting out a damaged area make the score worse?**
Fewer nuclei are left, so chance has more influence. If the damage was mild, the added luck can cost more than the damage did.

## 13. Words to remember

Artefact, quality control, optical density, focus measure, fold, stain normalization, reference image, simulated against real defects, false
alarm, external test.
