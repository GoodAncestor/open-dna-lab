---
title: Prepare a native genome and methylome run
sub: From our assembled bench to a private DNA-Report
status: Preparation protocol for a two-person run; end-to-end bench validation pending
updated: 2026-12-10
badge: Preparation
---

## First validation

Our first sequencing validation will use our own DNA. We will prepare a native DNA library, retain its raw signal, and test the path into DNA-Report. The same reads can support small-variant calls and measurements of DNA methylation.

The colorimeters, fluorometers, and OpenFlexure microscope are assembled and available for testing. Their assembly does not establish measurement accuracy. DNA quantification, extraction, library preparation, and the complete sequencing workflow still need recorded validation.

Download the blank [readiness checklist](/downloads/nanopore-readiness.md), [run record](/downloads/nanopore-run-record.yaml), and [instrument comparison table](/downloads/fluorometer-comparison.csv). Complete them in private storage. This public repository contains methods and blank forms only.

Start with the [first bench session worksheet](/downloads/first-bench-session.md) for fluorometer standards, colorimeter checks and OpenFlexure image scale. The [shared record guide](/downloads/openlab-record-guide.md), [session record](/downloads/openlab-run-record.yaml) and [measurement table](/downloads/openlab-measurements.csv) link raw measurements, configurations and adaptations to existing sample or collection-event IDs. Kit identity and pipette availability can remain open while instrument checks begin.

The [adaptation register](/adaptations) preserves the practical alternatives: open fluorometry, UV experiments, sequencing pilots, water baths, printed racks, and handling techniques. Choose and record the adaptations for each run. Manufacturer instructions provide the comparison method.

## 1. Fix the method before collecting a sample

1. Assign a private sample code and a separate run code.
2. Record the sample tissue, collection method, and planned analysis.
3. Confirm the exact extraction kit name, catalog number, lot, expiry, and storage history.
4. Download the manufacturer instructions for that kit and sample type.
5. Record each document revision and file checksum in the run record.
6. Check the supplies against those documents and the [inventory](/inventory).

**Stop before collection if the extraction kit variant is unknown.** The inventory currently says “PacBio Nanobind HMW DNA kit.” That description alone cannot select the extraction procedure.

For manual human blood extraction, PacBio lists CBB 102-301-900 and PanDNA 103-260-000 in document **102-573-500 REV04 AUG2024**. The document includes collection handling, reagent storage, extraction, and QC. Confirm that the physical kit matches it. Other kits require their own procedure. [PacBio blood extraction checklist](https://www.pacb.com/wp-content/uploads/Procedure-checklist-Extracting-HMW-DNA-from-human-whole-blood-using-Nanobind-kits.pdf).

The planned sequencing combination is **MinION Mk1D + FLO-MIN114 R10.4.1 + SQK-LSK114**. ONT lists NEBNext Companion Module v2, E7672S or E7672L, for this preparation. The source revision checked is **GDE_9161_v114_revAC_24Sep2025**. Save the exact revision used at the bench. [ONT native DNA ligation protocol](https://nanoporetech.com/document/genomic-dna-by-ligation-sqk-lsk114).

## 2. Check the bench and plan the first run

1. Check pipette accuracy across the volumes planned for the preparation.
2. Verify incubator temperatures with an independent probe and record the measurements.
3. Check the magnetic rack with the actual tubes and bead reagent.
4. Inventory the required mixers, tubes, tips, reagents, and storage locations.
5. Check the acquisition computer, USB connection, storage space, and software versions.
6. Record the first-run plan and any departure from the manufacturer method.

The owned pipettes cover 1–1,000 µL. Check each pipette by weight before first use and record the results:

1. Let the water, pipette, and tips reach room temperature. Record the temperature.
2. Tare a small vessel with a lid on the balance.
3. Pre-wet each new tip three times.
4. Dispense into the vessel and record the mass. Do 10 replicates for each volume.
5. Test the low end, the middle, and the top of the range. Add the exact volumes the kit uses.
6. Convert mass to volume. At about 22 °C, 1 mg of water is about 1.003 µL.
7. Calculate the mean error and the coefficient of variation. Compare them with the manufacturer's limits or ISO 8655.

Use a balance that reads 0.1 mg for the 1–10 µL pipette. A 0.01 g scale cannot resolve these volumes. A 0.1 mg balance finds gross errors at 1 µL. An ISO 8655 check at 1 µL needs a balance that reads 0.001 mg.

A water bath or dry block needs a documented temperature check before substitution for a thermal cycler.

**Borrow a centrifuge that reaches 10,000 × g before you extract.** The cited extraction method recovers DNA from the disk with a 10,000 × g spin. The owned mini centrifuge reaches 2,680 × g. The owned Protein LoBind tubes match that extraction procedure, while ONT lists DNA LoBind for library preparation. These stage-specific gaps and alternatives are in the [adaptation register](/adaptations).

Use the current [Mk1D device and IT requirements](https://nanoporetech.com/document/requirements/minion-mk1d-it-reqs) and [user manual](https://nanoporetech.com/document/minion-mk1d-user-manual/). The Mk1D requires a supported USB-C connection. Record the hardware-check report and flow-cell-check report. Check the current replacement conditions before loading a cell with a failed check.

Seat the configuration test cell flat and fully before a hardware check. Two early checks on this bench failed, and MinKNOW read the test cell's chip ID as 0. After the cell was reseated, the check passed on 2026-12-05.

ONT recommends a Lambda control experiment for new users. This plan skips it. Kit reactions and flow cells limit this project. Sample DNA is plentiful: one blood draw gives many 200 µL aliquots, each with 3–10 µg of DNA. The first sample library is the test run. Watch its first hour while the run continues. The [adaptation register](/adaptations) records this departure.

## 3. Establish usable DNA measurements

Each measurement answers a separate question. Reference measurements on the first extraction and library provide the strongest comparison. Borrowing access or using a measurement service can avoid an instrument purchase.

If reference access is unavailable, use the [adaptation register](/adaptations) to plan a limited pilot. Record which properties remain unresolved and what evidence the pilot can provide. Keep an aliquot for later comparison when storage and available mass permit.

| Measurement | Reference for the first run | OpenLab test |
|---|---|---|
| DNA concentration | dsDNA fluorometric assay with its specified instrument and standards | Compare the assembled fluorometer on the same samples. |
| Purity | UV spectrum including 230, 260, and 280 nm | Record the UV colorimeter's actual wavelengths separately. |
| Fragment size | A sizing method with a suitable range for long DNA | Compare the input distribution with the later read-length distribution. |

ONT's QC guide recommends DNA purity ratios near 1.8 for A260/A280 and 2.0–2.2 for A260/A230. Interpret ratios with concentration, the spectrum, and extraction history. Its long-fragment input recommendation is 1 µg, with 300 ng of prepared library for loading when fragments exceed 10 kb. Other size distributions have different requirements. [ONT QC, IDI_S1006_v1_revD_10Oct2025](https://nanoporetech.com/document/input-dna-rna-qc).

**Keep 255/278 nm measurements labelled with those wavelengths.** They cannot be reported as A260/A280. The current UV setup also lacks a demonstrated A260/A230 measurement. A good sequencing yield cannot establish purity retrospectively.

For the open fluorometer comparison:

1. Record the instrument, firmware, filter, LED, tube type, gain, and integration time.
2. Follow the selected dye manufacturer's assay instructions and incubation times.
3. Read one reagent blank for the series and preserve the raw readings.
4. Measure standards spanning the required range, with independent replicates.
5. Measure separate check samples and representative extraction and library aliquots on both instruments.
6. Calculate bias, repeatability, residuals, dilution recovery, and the useful concentration range.
7. Record the acceptance limits before reviewing the results.
8. Limit claims of measurement accuracy to the range and sample matrices that pass.

Do not blank against each standard. That would remove the signal needed for the calibration curve. A good curve fit alone does not establish accuracy.

The filter and geometry must match the assembled instrument. IO Rodeo documents a 6 × 6 mm filter holder and several optical configurations. Confirm the hardware revision before selecting a filter. [IO Rodeo fluorescence measurements](https://blog.iorodeo.com/open-colorimeter-plus-led-boards/).

A sequencing pilot is optional. Its read-length distribution also reflects library preparation and sequencing selection. Record it separately from input DNA sizing.

**Ask ONT sales whether the Flongle is still available.** The US price list showed no Flongle flow cell and no adapter on 2026-09-07. Without one, load the library on a MinION cell and stop the run after one to two hours. Recover the cell with the Flow Cell Wash Kit. A wash does not restore pores that a contaminated library has blocked. In this plan, the first hour of the first sample run serves as the pilot. See the [adaptation register](/adaptations).

## 4. Collect and extract the sample

**Arrange a venous blood draw with a qualified professional.** Do not draw blood with insulin syringes. A fingerstick microtainer holds 250–500 µL, which is only one or two extractions.

**Never mix extraction waste with bleach.** Two of the extraction buffers contain guanidine salts. Guanidine and bleach together release toxic gas. Collect the buffer waste separately and dispose of it as chemical waste. Have gloves, a sharps container, a spill kit, and an exposure plan ready before collection.

**Get written consent from each donor before the draw.** Record who can see the results, what reuse is allowed, and how to delete the data.

Keep the two donors' samples apart:

1. Label each tube with the private sample code in front of the donor.
2. Open only one donor's tubes at a time.
3. Run one extraction blank with reagents and no blood.
4. After sequencing, confirm that the cells from one person agree on common variants.
5. Use only private sample codes in MinKNOW, file names, and run reports.

1. Record the tissue, tube type, collection time, and preservation conditions under the private sample code.
2. Follow the selected extraction document for transport, storage, and sample input.
3. Record each transfer, storage interval, freeze-thaw event, and extraction deviation.
4. Follow the manufacturer procedure through lysis, binding, washing, elution, and DNA solubilization.
5. Save the extraction QC results before starting the library.

For the cited PacBio blood procedure, follow its vortexing steps during lysis and its Protein LoBind tube requirements. It includes an overnight solubilization period. Store each reagent as specified for that component. Blanket rules such as “never vortex” or “freeze every kit” conflict with this procedure. [PacBio REV04 blood procedure](https://www.pacb.com/wp-content/uploads/Procedure-checklist-Extracting-HMW-DNA-from-human-whole-blood-using-Nanobind-kits.pdf).

**Pause if the eluate fails QC or remains heterogeneous.** Use the extraction document's troubleshooting guidance. Record repeat measurements after any cleanup. Reassess the available mass before continuing.

**Extract the DNA within 2 days of the draw.** The PacBio procedure limits blood storage at 4 °C to 2 days or fewer. It reports no systematic difference in DNA QC or sequencing results between fresh and frozen blood. That comparison does not establish months of storage in a −20 °C chest freezer. Keep extracted DNA as the long-term store, and freeze spare blood aliquots only as a backup.

1. Collect the blood into K2 EDTA tubes.
2. Divide it into 200 µL aliquots in labelled Protein LoBind tubes. One extraction uses 200 µL and gives 3–10 µg of DNA.
3. Keep the aliquots for the extractions at 4 °C. Freeze the spare aliquots immediately as a backup.
4. Thaw each aliquot only once, at 37 °C for 10–15 minutes. Invert it more than 15 times before use.
5. Store extracted DNA in Buffer LTE at 4 °C. PacBio reports stability for several months. For longer storage, freeze it in single-use aliquots. Thaw each aliquot once.

The PacBio sections we read do not state a freezer temperature. Confirm that −20 °C is acceptable before long storage at that temperature.

One draw can supply the first library, later top-up libraries, and a retained aliquot. Methylation changes over time. Use DNA from the same draw for top-ups, or treat a new draw as a separate methylation time point.

Methylation depends on tissue and cell composition. A saliva sample is a separate sample type with a separate extraction method and interpretation context. Keep tissue and collection history with every analysis.

## 5. Plan two genomes on five flow cells

The MinION Mk1D pack includes five FLO-MIN114 flow cells and one SQK-LSK114 kit with six reactions. This plan sequences two people to about 15× each and keeps one cell in reserve.

| Cell | Use | Reactions | Loads |
|---|---|---|---|
| 1 | Person A. The first library is the test run. | 1 | 1 |
| 2 | Person A | 1 | 1 |
| 3 | Person B | 1 | 1 |
| 4 | Person B | 1 | 1 |
| 5 | Reserve. Repeat a failed cell, or add depth for one person. | 1 | 1 |
| — | Spare reaction | 1 | — |

Budget one load per reaction until you measure the first finished library. Two loads need at least 600 ng of finished library. New users often recover 350–500 ng. A wash and reload needs another priming. Section 6 plans the primings.

Give each person their own flow cells. Wash and reload a cell only with the same person's library. A wash removes most of the previous library but can leave some, and stray reads from another person can appear as variants.

A wash clears blocked pores. It does not restore spent pores. Five cells give about five cells of output, however you divide them.

A MinION runs one flow cell at a time. Each cell runs for up to about 72 hours. Four cells take about 12–15 days of sequencing.

Coverage adds up across cells. A person sequenced to about 15× can be topped up to 30× later. Re-basecall all POD5 files with one Dorado model before you merge them. Keep the flow cell and kit chemistry the same.

**Depth.** About 15× supports CpG methylation at gene and region level and calls most common variants. It misses a real share of variants carried on only one chromosome copy. 30× is the clinical standard and supports phasing. For planning, one cell yields about 10–30 Gb. At about 24 Gb per cell, two cells give about 13×, not 15×. This range is an estimate. Measure the yield of the first cell, and report the measured coverage.

**Cost.** A 30× genome on a MinION needs about 4–6 cells at [$840 each](https://store.nanoporetech.com/us/flow-cell-r10-4-1-114.html). Academic cores quote about $1,500–2,000 for a 25–30× nanopore genome with 5mC and 5hmC calls. [JHU CIDR pricing, April 2026](https://cidr.jhmi.edu/xtras/shared/documents/pricing.pdf).

**Batch the bench work.** Each stage can wait in storage:

| Stage | Storage | Limit |
|---|---|---|
| Whole blood | 4 °C | 2 days. Frozen aliquots are a backup only. |
| Extracted DNA | 4 °C in Buffer LTE | Several months |
| Finished library | 4 °C in LoBind tubes | ONT saw no significant loss at 12 weeks |
| Finished library, long term | −80 °C | ONT saw lower output after 12 weeks at −20 °C |
| Partly prepared library | Only at the protocol's pause points | See the saved LSK114 revision |

1. Draw and aliquot blood for both people in one session.
2. Extract both samples in one session. Let the DNA rest overnight.
3. Measure both samples in one session.
4. Prepare person A's first library alone. Load cell 1 and measure the library yield.
5. Prepare the remaining libraries in one session if cell 1 runs well. Store them at 4 °C.
6. Sequence the cells in order. Reload a cell only if library and priming reagents remain.

A shared mistake across four preparations would cost four reactions. The first library alone puts one reaction at risk.

Thaw each kit reagent once per session and keep it on ice. Return it to −20 °C promptly.

## 6. Prepare and load the native library

**Check each flow cell immediately before use.** ONT asks for the check before sequencing, not on receipt. The FLO-MIN114 warranty covers cells with fewer than 800 active pores and runs 12 weeks from receipt. Report a failed check within 2 business days. [ONT warranty FAQ](https://nanoporetech.com/support/flow-cells/general-flow-cell-FAQs/what-is-the-warranty-period-on-my-flow-cells).

1. Open the saved SQK-LSK114 protocol and its manufacturer checklist at the bench.
2. Verify the kit and companion module against that revision.
3. Record the measured input mass, concentration, volume, and fragment-size evidence.
4. Follow the DNA repair, end-preparation, adapter ligation, and cleanup sections in order.
5. Record recovery measurements and any protocol deviations after each checkpoint.
6. Follow the priming and loading section for the exact flow-cell format.
7. Record the loaded library amount and the remaining library's storage conditions.

Use the manufacturer's volumes, mixing methods, temperatures, timing, and pause points as the reference. Record chosen departures in the [adaptation register](/adaptations). The Ligation Adapter is kit-specific. The current MinION procedure includes bovine serum albumin (BSA) in the priming mixture, and ONT names Invitrogen AM2616. This bench uses NEB B9211S, a recombinant human albumin at 20 mg/mL, as an approved substitution. ONT calls the BSA recommended, not required. The priming mix needs about 240 µg, which is about 12 µL of B9211S. Confirm the volume against the saved revision. Record the albumin used for each priming. The [adaptation register](/adaptations) records this departure. Avoid introducing air over the sensor array.

Load the amount the protocol specifies. Store the remaining library at 4 °C for reloads. [ONT library stability](https://nanoporetech.com/document/requirements/library-stability).

After adapter ligation, clean up with the kit's Long Fragment Buffer or Short Fragment Buffer. Never wash the ligated library with ethanol. Ethanol damages the motor protein.

Watch the first hour of each run: pore activity, read count, quality, and read length. Keep a productive run going. Stop and wash the cell only if the run is clearly poor. Find the cause before you load more library.

**Plan the primings before the first load.** Each priming uses 1,170 µL of Flow Cell Flush and 30 µL of Flow Cell Tether, including priming after a wash. One SQK-LSK114 kit has 8,000 µL of Flush and 200 µL of Tether, which is six primings. [ONT kit contents](https://store.nanoporetech.com/us/ligation-sequencing-kit-v14.html) · [ONT SQK-LSK114 bench instructions](https://nanoporetech.com/document/genomic-dna-by-ligation-sqk-lsk114)

1. Prime and load each of the four cells once. This uses four primings.
2. Load the full amount for long DNA: 300 ng of finished library from 1 µg of input. [ONT loading guidance](https://nanoporetech.com/document/requirements/lig-seq-input-load)
3. Keep a productive run going. Use the light shield and MinKNOW's automatic pore selection.
4. If occupancy falls while most pores are still available, pause the run. Add more of the same person's library through the SpotON port, then resume. This top-up uses no priming reagents.
5. If unavailable pores build up, wash the cell and reload it. This uses one priming.
6. Spend the fifth and sixth primings on targeted washes or on the reserve cell.

**Buy the Flow Cell Priming Kit, EXP-FLP004, before you need a seventh priming.** It costs $57 and adds six primings. [ONT store](https://store.nanoporetech.com/us/flow-cell-priming-kit-004.html)

ONT has no public LSK114 MinION procedure for the wash-free top-up in step 4. The [adaptation register](/adaptations) records it as a departure.

Shearing the DNA to about 30 kb is optional. ONT's blood workflow shears to about 30 kb, and longer fragments are harder to unblock. The gain per MinION load is not measured for this bench. Shearing costs long-range phasing and repeat spanning. Skip the Short Fragment Eliminator. It removes fragments below about 25 kb and costs DNA. [ONT chemistry technical document](https://nanoporetech.com/document/chemistry-technical-document)

Preserve native DNA for methylation analysis. PCR amplification and bisulfite conversion are excluded from this preparation. Do not substitute an amplification workflow to rescue a sample intended for native methylation measurement.

## 7. Acquire and preserve the run

Run the MinION from a desktop computer on a UPS. Connect it by USB-C, keep it online, and turn off sleep and automatic updates during runs.

The first personal validation uses whole-genome acquisition with adaptive sampling **off**. Target enrichment would change coverage and complicate assessment of the genome and methylome together.

1. Enter the private sample and run codes in MinKNOW.
2. Confirm SQK-LSK114 and the actual flow-cell identity in the run setup.
3. Enable POD5 retention and record output paths before starting. Write the run to the host's local SSD. Never write a run directly to network storage. A network outage can stop the run.
4. Record the basecalling configuration and complete model identifiers.
5. Save the run settings, run report, software versions, and timestamps.
6. Monitor acquisition, disk space, yield, quality, pore activity, and temperature.
7. Use the manufacturer's troubleshooting and wash instructions when a problem occurs.
8. Record the reason and time for any pause, wash, reload, or stop.
9. Copy the raw data to a second private storage location after the run. Verify the checksums.

Choose sequencing duration from observed performance and the coverage objective. A flow-cell count or elapsed time cannot guarantee coverage. For planning, 30× across a 3.1 Gb reference requires about 93 Gb of aligned bases before accounting for uneven coverage. Measure callable positions and per-site methylation coverage before interpreting a result.

Retain POD5, including when live basecalling succeeds. Reprocessing needs raw signal. Estimate storage from the first cell. Allow about 7 GB of POD5 per Gb sequenced, then add space for alignments, work files, and a second copy.

## 8. Pass the data into DNA-Report

The local integration is being built and tested alongside this protocol. It has not yet been validated on this bench's personal sequencing run. The public upload service can have a different software version.

The intended analysis chain is:

**POD5 → Dorado basecalls with modification tags → reference alignment → small-variant calls and CpG methylation → one DNA-Report.**

Keep the same private sample identity across all files. Preserve the `MM` and `ML` tags through alignment. FASTQ cannot preserve these modification tags. Keep the reference FASTA, checksum, assembly, contig names, and model versions with the analysis.

Use the [analysis handoff](/downloads/nanopore-analysis.md) for the local command and its required inputs. The integration accepts one POD5 file or one BAM. Merge all single-sample run chunks using the documented POD5 preparation step before requesting a complete-run analysis. The initial supported scope is autosomal small germline variants plus measured CpG 5mC. Structural variants, copy-number changes, repeat expansions, and X, Y, and mitochondrial variants require separate analysis. Phased methylation also needs separate validation. Array-trained age clocks remain disabled for Nanopore until platform validation supports their use.

## 9. Review the evidence before publishing a method

1. Confirm the first-run checks, extraction QC, library QC, and run reports are complete.
2. Check sample identity and reference consistency across variant and methylation outputs.
3. Review coverage, low-confidence calls, missing loci, and failed analysis stages.
4. Compare the open fluorometer with the reference measurements across both QC stages.
5. Record what passed, what failed, and what requires another run.
6. Review public figures and tables for personal data before publishing them.

A completed pipeline is evidence that the software ran. Analytical accuracy requires comparison with an appropriate reference dataset or independent measurements. Personal research findings that could affect care require clinical confirmation.

## Costs and related collections

The [equipment register](/inventory) retains item prices and estimates. Obtain current quotes and record the cost of each extraction, library, flow cell, assay, and repeat. Earlier per-run totals are planning history and do not establish the cost of this validation.

For [Seagrass](https://seagrass.goodancestor.com), the assembled instruments add environmental context to existing specimen collections. Link temperature, salinity, collection depth, light or clarity, and validated chemistry measurements to each specimen. Record instrument checks, units, collection times, and missing values. Apply the collection method anywhere. Bay Area access makes local testing convenient.

Human sample records stay private. Generic protocols, blank forms, instrument validation methods, and approved environmental data can be public.
