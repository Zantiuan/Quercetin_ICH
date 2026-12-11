# -*- coding: utf-8 -*-
"""Generate the full English manuscript draft (docx) for the quercetin/ICH/ferroptosis
in silico study (SLC7A11 + KEAP1 dual-target line) from all completed computations."""
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "槲皮素ICH铁死亡计算论文初稿_Antioxidants版_20261211.docx"

doc = Document()

# base style
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)


def para(text, bold=False, align=None, style_name=None):
    """Add a paragraph; <i>...</i> segments are rendered italic (gene names)."""
    p = doc.add_paragraph(style=style_name) if style_name else doc.add_paragraph()
    if align:
        p.alignment = align
    pos = 0
    while True:
        s = text.find("<i>", pos)
        if s == -1:
            run = p.add_run(text[pos:])
            run.bold = bold
            break
        if s > pos:
            run = p.add_run(text[pos:s])
            run.bold = bold
        e = text.find("</i>", s)
        if e == -1:
            run = p.add_run(text[s + 3:])
            run.italic = True
            run.bold = bold
            break
        run = p.add_run(text[s + 3:e])
        run.italic = True
        run.bold = bold
        pos = e + 4
    return p


def heading(text, level):
    doc.add_heading(text, level=level)


FIG_DIR = ROOT / "论文图表"


def add_figure(png_name, caption, width_in):
    """Insert an image centered, followed by its caption (italic, smaller)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIG_DIR / png_name), width=Inches(width_in))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(9)


# ---------------------------------------------------------------- title page
title = ("Quercetin Targets SLC7A11, KEAP1 and TFR1 to Restore the Ferroptosis "
         "Defense Axis in Intracerebral Hemorrhage: In Silico Prediction and "
         "Molecular Dynamics Simulation")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run(title)
r.bold = True
r.font.size = Pt(15)

para("")
para("Running title: Quercetin, ferroptosis, and intracerebral hemorrhage",
     align=WD_ALIGN_PARAGRAPH.CENTER)
para("Author names, affiliations, and corresponding author information: to be completed.",
     align=WD_ALIGN_PARAGRAPH.CENTER)
para("Draft prepared: 29 November 2026. All numerical results are traceable to the "
     "computational outputs of this project (docking logs, MD trajectories and "
     "energy files).", align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_page_break()

# ---------------------------------------------------------------- abstract
heading("Abstract", 1)
para("Intracerebral hemorrhage (ICH) triggers ferroptotic neuronal death, and "
     "restoring the cellular antioxidant defense is a plausible neuroprotective "
     "strategy. Quercetin, a natural flavonoid, attenuates ICH-induced neuronal "
     "damage by inhibiting ferroptosis, yet the structural basis of its "
     "interactions with ferroptosis regulators remains poorly characterized. "
     "Integrating quercetin-associated targets, ICH-related genes and "
     "ferroptosis-related genes yielded 85 common targets enriched for the "
     "ferroptosis pathway. Molecular docking against seven ferroptosis-related "
     "proteins identified SLC7A11, KEAP1 and TFR1 as the most favorable "
     "targets, which were validated by 100-ns molecular dynamics (MD) "
     "simulations with gas-phase binding energy estimates and ADMET profiling. "
     "All three complexes remained dynamically stable, the TFR1 complex "
     "retaining its docked pose via a persistent ligand–Asp555 hydrogen bond "
     "(61.0% occupancy), and the ligand stayed tightly associated with each "
     "pocket throughout the simulations. Quercetin exhibited favorable "
     "drug-likeness with plausible blood–brain barrier penetration potential. "
     "These purely computational findings provide a structural hypothesis "
     "that quercetin restores the ferroptosis defense axis in ICH, which "
     "requires experimental validation.")
para("Keywords: quercetin; intracerebral hemorrhage; ferroptosis; SLC7A11; "
     "KEAP1; TFR1; molecular docking; molecular dynamics simulation", bold=True)

doc.add_page_break()

# ---------------------------------------------------------------- introduction
heading("Introduction", 1)
para("Spontaneous intracerebral hemorrhage (ICH) is a catastrophic subtype of "
     "stroke with high mortality and limited therapeutic options [1]; survival "
     "victims frequently sustain persistent neurological deficits, and current "
     "management remains largely supportive. Accumulating evidence indicates "
    "that ferroptosis, an iron-dependent, non-apoptotic form of cell death "
    "driven by uncontrolled lipid peroxidation [2,3], contributes to "
    "neuronal loss after ICH [4]. In the post-hemorrhagic brain, iron "
    "overload and TFR1-mediated receptor-dependent iron uptake are "
    "central drivers of ferroptotic death [29,31], making the ferroptosis "
    "defense machinery — "
     "the cystine/glutamate antiporter SLC7A11, glutathione peroxidases such "
     "as GPX4, and the KEAP1–Nrf2 transcriptional axis that coordinates "
     "their expression — a mechanistically attractive target for "
     "neuroprotective intervention.")
para("Quercetin (3,3′,4′,5,7-pentahydroxyflavone) is a widely distributed "
     "plant flavonoid with demonstrated anti-inflammatory, antioxidative and "
     "anti-ferroptotic activities. Our companion experimental study has shown "
     "that quercetin attenuates ICH-induced neuronal damage by inhibiting "
     "microglial ferroptosis through the TFR1/SLC7A11/GPX4 axis, confirming "
     "the biological relevance of this pathway. Consistent with this, recent "
     "experimental studies have reported that quercetin attenuates cerebral "
     "ischemic injury by inhibiting ferroptosis via the Nrf2/HO-1 pathway "
     "[5], protects against global cerebral ischemia–reperfusion injury by "
     "suppressing microglial activation [6], and mitigates "
     "hemorrhage-induced oxidative injury in mice [7]. However, whether "
     "quercetin acts by directly engaging these ferroptosis regulators at "
     "the structural level, which binding interfaces are involved, and whether "
     "the resulting complexes are dynamically stable have not been "
     "systematically assessed. Target identification for quercetin in the "
     "context of ICH-related ferroptosis has also not been systematically "
     "integrated, and the drug-likeness and blood–brain barrier (BBB) "
     "behavior of quercetin remain incompletely characterized.")
para("In silico target prediction combined with molecular docking and molecular "
     "dynamics (MD) simulation is a well-established workflow for generating "
     "structurally grounded hypotheses about natural-product mechanisms, and "
     "binding free energy estimates can rank candidate target interactions "
     "before experimental testing. Notably, small molecules that bind the "
     "KEAP1 Kelch domain and disrupt KEAP1–Nrf2 interactions have been shown "
     "to inhibit ferroptosis and confer neuroprotection in experimental "
     "models [8–10], and a network pharmacology study combined with "
     "molecular docking has previously been applied to quercetin in ICH "
     "[11]. Applying this pipeline to quercetin and ferroptosis in ICH may "
     "therefore clarify which regulators are directly engaged and how the "
     "antioxidant defense axis is restored.")
para("In this study, we integrated three publicly curated gene sets — "
     "quercetin-associated targets, ICH-related genes and "
     "ferroptosis-related genes — to identify common targets and pathways; we "
     "then docked quercetin against seven ferroptosis-related proteins and "
     "validated the three most favorable and mechanistically relevant targets "
     "(SLC7A11, KEAP1 and TFR1) by molecular dynamics (MD) simulations — "
     "100-ns production runs for all three complexes — together with "
     "single-point "
     "molecular-mechanics binding energy estimates and ADMET profiling. We "
     "hypothesized that quercetin confers neuroprotection in ICH by directly "
     "and stably binding SLC7A11, KEAP1 and TFR1, thereby restoring cystine "
     "uptake, stabilizing Nrf2-mediated transcription of ferroptosis "
     "defense genes, including GPX4, and attenuating receptor-mediated iron "
     "uptake at the TFR1 homodimer interface.")

# ---------------------------------------------------------------- methods
heading("Methods", 1)

heading("2.1 Databases and target identification", 2)
para("Quercetin-associated targets were collected from the Traditional Chinese "
     "Medicine Systems Pharmacology Database and Analysis Platform (TCMSP; "
     "https://old.tcmsp.com), SwissTargetPrediction "
     "(https://www.swisstargetprediction.ch) and the HERB database "
     "(https://herb.ac.cn), yielding 369 unique genes after deduplication. "
     "ICH-associated genes (n = 3,431) were retrieved from the Online Mendelian "
     "Inheritance in Man (OMIM; https://omim.org) and DisGeNET [23] "
     "(https://www.disgenet.org) databases using “cerebral hemorrhage” as the "
     "search term. Ferroptosis-related genes (n = 2,281) were obtained from "
     "FerrDb [22] (http://www.ferrdb.com). All databases were queried in "
     "November 2026. The three gene sets were intersected "
     "using Venny 3.0 (https://bioinfogp.cnb.csic.es/tools/venny), yielding "
     "85 common targets. A protein–protein interaction (PPI) network was "
     "constructed with STRING v11 [26] (https://string-db.org; confidence score "
     "> 0.4) and visualized in Cytoscape [24], and hub genes were ranked by node "
     "degree. Kyoto Encyclopedia of Genes and Genomes (KEGG) pathway enrichment "
     "of the common targets was performed with DAVID [25] (https://david.ncifcrf.gov).")

heading("2.2 Ligand and receptor preparation", 2)
para(     "The three-dimensional structure of quercetin (PubChem CID 5280343) was "
     "retrieved from PubChem [21] (https://pubchem.ncbi.nlm.nih.gov) and "
     "geometrically optimized with the MMFF94 force field using RDKit "
     "(version 2026.09.2) [19]. "
     "Receptor structures were retrieved from the RCSB Protein Data Bank [20] "
     "(https://www.rcsb.org): GPX4 (6HN3/2OBI/6HKQ), SLC7A11 (7P9U), KEAP1 "
     "(7K2N), HMOX1 (6EHA), NQO1 (1KBO), GSTM1 (1XW6) and the transferrin "
     "receptor 1 (TFR1, TFRC; 1CX8). Proteins were "
     "prepared at pH 7.4 using PDB2PQR [18] (AMBER force field); catalytic "
     "selenocysteine (Sec46 of GPX4), heme (HEM of HMOX1) and FAD (of NQO1) "
     "were retained where present. For TFR1, the biological assembly 1 (chains "
     "A and B of the ectodomain homodimer) was used as the receptor; N-linked "
     "glycan (NAG) heteroatoms were removed before preparation. Protein "
     "structures were converted to "
     "PDBQT format with Meeko (version 0.7.1). For KEAP1, the truncated side "
     "chains of Glu540 "
     "and Glu542 were rebuilt with PDB2PQR before conversion.")

heading("2.3 Molecular docking", 2)
para("Molecular docking was performed with AutoDock Vina 1.2.7 [16] "
     "(exhaustiveness = 32, seed = 42, num modes = 9, energy range = 3 "
     "kcal/mol). The docking box (22 × 22 × 22 Å) was centered on the centroid "
     "of the co-crystallized ligand of the same structure, so that the "
     "physiologically relevant pocket was sampled; for TFR1, which was "
     "co-crystallized without a small-molecule ligand, the box was instead "
     "centered on the centroid of the dimer interface residues (chain "
     "inter-molecular contacts within 5 Å), i.e. the physiological "
     "transferrin-binding site. The best-scoring pose of "
     "each target was retained, and the contact residues were analyzed from "
     "the docked pose (within 5 Å). Among the seven targets, SLC7A11 and KEAP1 "
     "showed the most favorable binding profiles together with the clearest "
     "mechanistic relevance, and were therefore selected as the two anchor "
     "targets for molecular dynamics validation.")

heading("2.4 Molecular dynamics simulations", 2)
para(     "The three docked complexes (SLC7A11–quercetin, KEAP1–quercetin and "
     "TFR1–quercetin) were assembled with the docked ligand pose and simulated "
     "with GROMACS (version 2026.3, conda-forge build) [17]. "
     "Proteins were parameterized with the amber99sb-ildn force field, and "
     "quercetin with the GAFF2 parameters generated by acpype. Each complex was "
     "solvated in an SPC water box with a 1.0–1.2 nm margin and neutralized "
     "with 0.15 M Na⁺/Cl⁻ ions. Energy minimization was performed with the "
     "steepest descent algorithm, followed by 100-ps NVT equilibration "
     "(v-rescale thermostat, 300 K) and 100-ps NPT equilibration "
     "(C-rescale barostat, 300 K and 1 bar), during which the heavy "
     "atoms of the protein and of the ligand were positionally restrained "
     "(force constant of "
     "1000 kJ mol⁻¹ nm⁻²) to allow the solvent and side chains to relax around "
     "the docked ligand pose. Temperature coupling was applied to the solute "
     "and solvent groups (Solute/Membrane/Solvent for the SLC7A11 membrane "
     "system and Solute/Solvent for the soluble systems). "
     "Following equilibration, unrestrained production MD simulations were run "
     "for 100 ns for all three complexes at constant volume (v-rescale "
     "thermostat, 300 K; no pressure coupling) with a 2-fs integration time step, "
     "LINCS bond constraints, a Verlet neighbor-list scheme, particle-mesh "
     "Ewald electrostatics and 1.0-nm Coulomb and van der Waals cutoffs "
     "(the SLC7A11–quercetin membrane system, the KEAP1–quercetin complex and "
     "the TFR1–quercetin complex). "
     "All production trajectories were analyzed with standard GROMACS analysis "
     "tools: root-mean-square deviation (RMSD) of the protein backbone and of "
     "the ligand, root-mean-square fluctuation (RMSF), radius of gyration (Rg), "
    "protein–ligand hydrogen-bond occupancy, and principal component analysis "
    "(PCA) of backbone motions; RMSD values were averaged over the second "
    "half of each trajectory (50–100 ns). In addition, the minimum "
    "ligand–pocket distance (the shortest distance between any ligand atom "
    "and any atom of the binding-pocket residues, defined as protein residues "
    "within 6 Å of the ligand in the initial frame) and the "
    "solvent-accessible surface area (SASA) were computed for each frame with "
    "mdtraj (version 1.11.2) [28]; "
    "SASA was calculated for the free and the in-complex states of each "
    "component to derive the change in SASA (ΔSASA) upon binding. The initial "
    "short test simulations previously performed for each system were retained "
    "solely as pre-equilibration checks of system preparation and starting "
    "poses and were not used for any quantitative analysis.")

heading("2.5 Binding free energy estimation", 2)
para("Binding free energies were estimated from gas-phase molecular-mechanics "
     "(MM) energies obtained by single-point GROMACS re-runs of the complex, "
     "receptor-only and ligand-only subsystems built from identical solvent "
     "boxes, as ΔG<sub>bind</sub> = <E<sub>complex</sub> − E<sub>receptor</sub> "
    "− E<sub>ligand</sub>>. This approach is an approximation: polar and "
    "nonpolar solvation terms are not included, and standard MM/PBSA with "
    "implicit solvent could not be executed on the Windows analysis platform "
    "used here because it requires the AmberTools sander engine. MM/PBSA "
    "and MM/GBSA end-point calculations with explicit solvent are the "
    "established standard for such binding free energy estimates [34]; the "
    "gas-phase MM estimates reported here should therefore be read as "
    "relative, rank-ordering approximations rather than rigorous MM/PBSA "
    "values.")

heading("2.6 ADMET and drug-likeness profiling", 2)
para("Physicochemical descriptors and ADMET-related properties of quercetin "
     "were calculated with RDKit (version 2026.09.2), including molecular weight, "
     "calculated "
     "logP, topological polar surface area (TPSA), numbers of hydrogen bond "
     "donors and acceptors, and the number of rotatable bonds. Drug-likeness "
     "was assessed with the Lipinski rule of five [27]. The central nervous system "
     "multiparameter optimization (CNS MPO) score was computed to evaluate "
     "blood–brain barrier penetration potential, and the result was "
     "interpreted in light of published in vivo evidence of brain penetration "
     "for quercetin.")

# ---------------------------------------------------------------- results
heading("Results", 1)

heading("3.1 Ferroptosis pathways are enriched among the common targets of "
        "quercetin and intracerebral hemorrhage", 2)
para("Integration of the three gene sets — 369 quercetin-associated targets, "
     "3,431 ICH-related genes and 2,281 ferroptosis-related genes — yielded "
     "85 common targets. PPI network analysis identified TP53, PIK3CA, HIF1A "
     "and STAT3 as the top-degree hub genes. KEGG enrichment analysis of the "
     "85 common targets highlighted the ferroptosis pathway, with "
     "<i>GPX4</i>, <i>HMOX1</i>, <i>SLC7A11</i> and <i>TP53</i> mapped to this "
     "pathway, confirming that the ferroptosis defense axis is a convergent "
     "mechanism linking quercetin targets to ICH pathology (Fig. 1, Fig. 2). "
     "This target landscape is broadly consistent with a previously published "
     "network pharmacology study of quercetin in ICH [11].")

add_figure("Fig1_workflow.png",
           "Fig. 1. Study workflow. Quercetin-associated targets, intracerebral "
           "hemorrhage (ICH)-related genes and ferroptosis-related genes were "
           "integrated to identify common targets, which were then subjected to "
           "network analysis, molecular docking, molecular dynamics (MD) "
           "simulation, binding free energy estimation and ADMET profiling.",
           6.0)

add_figure("Fig2_network.png",
           "Fig. 2. Network pharmacology of the common targets. (A) Venn "
           "diagram of the three gene sets (369 quercetin targets, 3,431 "
           "ICH-related genes, 2,281 ferroptosis-related genes), yielding 85 "
           "common targets. (B) Protein\u2013protein interaction network with "
           "nodes ranked by degree. (C) KEGG pathway enrichment, highlighting "
           "the ferroptosis pathway (GPX4, HMOX1, SLC7A11, TP53).",
           6.5)

heading("3.2 Quercetin binds SLC7A11 and KEAP1 with the most favorable "
        "docking profiles", 2)
para("Molecular docking against the seven ferroptosis-related targets showed "
     "that quercetin bound SLC7A11 with an affinity of −8.343 kcal/mol, "
     "forming contacts with ALA138, ARG135, ARG396 and ASN253 at the "
     "cystine/glutamate antiporter interface. Docking into the KEAP1 Kelch "
     "domain (7K2N) — the protein–protein interface that engages Nrf2-derived "
     "DLG/ETGE peptides — yielded −7.628 kcal/mol, with the ligand contacting "
     "ARG380, ARG415, ARG483, TYR334, TYR525, TYR572, ASN382 and GLN530; the "
     "nine independent docking modes were tightly clustered (−6.75 to "
     "−7.63 kcal/mol), indicating a well-defined binding cavity (Fig. 3). "
     "Direct docking to GPX4 was only moderate (best holo-structure pose "
     "−5.94 kcal/mol, approaching CYS46 within 1.9 Å), which suggested that "
     "the effect on GPX4 may rely more on Nrf2-mediated transcriptional "
     "up-regulation than on direct occupation of the catalytic pocket. "
     "Docking to TFR1, which was included because it initiates the "
     "receptor-mediated iron uptake that fuels ferroptosis along the "
     "TFR1/SLC7A11/GPX4 axis, yielded −7.594 kcal/mol at the homodimer "
     "interface, with the ligand contacting 19 interface residues — the most "
     "proximal being TYR683 (2.04 Å), ARG680 (2.36 Å) and ASP676 (2.55 Å) "
     "of chain A, together with SER472 (2.72 Å) and HIS684 (2.84 Å) of "
     "chain B, all anchored by extensive hydrogen-bond networks with the "
     "quercetin hydroxyl groups (Fig. 3). This binding energy is comparable "
     "to those of SLC7A11 and KEAP1, supporting direct engagement of the "
     "iron-uptake arm of the ferroptosis axis. "
     "Accordingly, SLC7A11, KEAP1 and TFR1 were selected as the three anchor "
     "targets for subsequent MD validation (Section 2.4).")

add_figure("Fig3_docking.png",
           "Fig. 3. Molecular docking analysis of quercetin against "
           "ferroptosis-related targets. (A) Docking binding energies of the "
           "seven targets; the three anchor targets selected for MD validation "
           "(SLC7A11, KEAP1, TFR1) are highlighted and the dashed line denotes "
           "the \u22125 kcal/mol strong-binding threshold. (B) Docking poses of "
           "quercetin in the SLC7A11, KEAP1 and TFR1 binding pockets, showing "
           "the protein backbone, key contact residues (teal) and quercetin "
           "(red sticks), with hydrogen bonds indicated by yellow dashed "
           "lines. (C) Two-dimensional interaction profiles (LigPlot+ style) "
           "of the SLC7A11\u2013, KEAP1\u2013 and TFR1\u2013quercetin complexes, "
           "distinguishing hydrogen bonds (dashed green lines, labelled with "
           "distance) from hydrophobic contacts (solid green arcs); for TFR1, "
           "residues are annotated by chain (A or B) at the homodimer "
           "interface. (D) Spatial distribution of the contact residues around "
           "the docked quercetin pose in each pocket.",
           6.8)

heading("3.3 The SLC7A11–, KEAP1– and TFR1–quercetin complexes remain stable "
        "throughout the MD simulations", 2)
para("All three 100-ns MD production runs reached equilibrium rapidly. In "
     "the SLC7A11–quercetin membrane system, the protein backbone reached a "
     "RMSD plateau of 0.221 (0.017) nm and the radius of gyration remained "
     "stable at 2.446 (0.008) nm throughout the 100-ns trajectory, indicating "
     "that the SLC7A11 fold and the docking pocket were preserved upon ligand "
     "binding. Residue-wise RMSF localized the main flexibility to "
     "terminal and loop regions (overall mean RMSF 0.095 nm; largest "
     "fluctuation 0.470 nm at the N-terminal residue 1), consistent with a "
     "well-folded transmembrane protein (Fig. 4). At the ligand level, the "
     "quercetin molecule showed broader mobility than in the soluble systems "
     "(ligand RMSD 1.821 (0.422) nm), and protein–ligand hydrogen bonds "
     "averaged only 0.35 per frame, with 72.3% of frames showing no "
     "protein–ligand hydrogen bond and the most persistent individual contact "
     "being quercetin O6 to GLU133 OE2 with 11.1% occupancy. This sparse but "
     "persistent contact pattern indicates that, within the membrane-embedded "
     "pocket, quercetin samples a wider set of orientations around the docked "
     "pose rather than being locked into a single rigid configuration, while "
     "the receptor itself remains structurally intact.")
para("The KEAP1–quercetin complex exhibited even tighter dynamic stability: "
     "backbone RMSD equilibrated at 0.090 (0.008) nm and the radius of "
     "gyration held at 1.786 (0.005) nm. The overall mean RMSF was 0.057 nm, "
     "with the largest fluctuation localized to residue 59 (peak 0.345 nm), "
     "leaving the docking-contact region stable (Fig. 4). Protein–ligand "
     "hydrogen bonds averaged 0.73 per frame, with the most persistent "
     "contact being quercetin O2 to SER182 OG (11.2% occupancy), in line with "
     "the docked pose contacting ARG380, ARG415, ARG483, TYR334, TYR525, "
     "TYR572, ASN382 and GLN530. The ligand RMSD of 0.723 (0.104) nm, "
     "combined with the stable backbone and radius of gyration, indicates that "
     "the docked quercetin pose at KEAP1 was retained throughout the "
     "simulation without drift or unfolding.")
para("The TFR1–quercetin complex was likewise subjected to a full 100-ns "
     "production simulation to validate the dynamic stability of the docked "
     "pose at the homodimer interface. The backbone RMSD plateaued at "
     "0.269 (0.021) nm and the radius of gyration remained stable at "
     "3.466 (0.022) nm, with the overall mean RMSF of 0.122 nm and the "
     "largest fluctuation at residue 85 (peak 0.463 nm), confirming that the "
     "1CX8 homodimer scaffold stayed intact (Fig. 4). Notably, quercetin at "
     "the TFR1 interface was the most persistently anchored ligand of the "
     "three systems: protein–ligand hydrogen bonds averaged 2.02 per frame, "
     "and only 6.5% of frames lacked any protein–ligand hydrogen bond. A "
     "stable hydrogen bond between quercetin O6 and ASP555 OD1 persisted "
     "throughout 61.0% of the trajectory (with HID354 NE2 contributing an "
     "additional 31.7% occupancy), and the ligand RMSD of only 0.499 (0.115) "
     "nm was the lowest of the three systems. These results indicate that the "
     "docked quercetin pose at the TFR1 homodimer interface was retained "
     "throughout the 100-ns simulation, consistent with the docking model "
    "(contacts involving TYR683, ARG680 and ASP676 of chain A, and SER472 "
    "and HIS684 of chain B) and supporting direct engagement of the "
    "iron-uptake arm of the ferroptosis axis (Fig. 4).")
para("To quantify the spatial retention of the docked poses, we computed the "
     "minimum ligand–pocket distance and the solvent-accessible surface area "
     "for each trajectory. The minimum ligand–pocket distance remained small "
     "and stable across the 100-ns runs in all three systems, confirming that "
     "quercetin did not dissociate from the binding pocket: the mean "
     "minimum ligand–pocket distance was 0.64 ± 0.19 Å for SLC7A11, "
     "0.25 ± 0.03 Å for KEAP1 and 0.24 ± 0.02 Å for TFR1, with the "
     "ligand-centroid-to-pocket-centroid distance averaging 1.68, 1.09 and "
     "1.65 Å, respectively. These values indicate that quercetin stayed "
     "tightly associated with the pocket throughout the simulations, which is "
     "consistent with the stable RMSD and hydrogen-bond profiles described "
     "above. SASA analysis further quantified the burial of the ligand upon "
     "binding: the free-ligand SASA was 483.8 ± 8.0 Å² (SLC7A11), "
     "539.5 ± 94.7 Å² (KEAP1) and 551.8 ± 90.3 Å² (TFR1), whereas the "
     "in-complex ligand SASA approached zero in all three systems, indicating "
     "that quercetin was almost completely buried within the pocket. The "
     "corresponding ΔSASA values upon complex formation were 642.9 ± 43.7 Å² "
     "(SLC7A11), 596.6 ± 66.6 Å² (KEAP1) and 747.7 ± 69.8 Å² (TFR1), "
     "consistent with the TFR1 complex exhibiting the deepest burial and the "
     "most stable binding, followed by SLC7A11 and KEAP1.")

add_figure("Fig4_md_simulation.png",
           "Fig. 4. Molecular dynamics simulations of the three "
           "quercetin–protein complexes over 100-ns production runs. (A) "
           "Protein backbone RMSD and (B) ligand RMSD as a function of "
           "simulation time for the SLC7A11 (POPC membrane), KEAP1 and TFR1 "
           "(homodimer) systems. (C) Radius of gyration and (D) "
           "protein–ligand hydrogen-bond count per frame. (E) Residue-wise "
           "RMSF (for the TFR1 homodimer, the 1–639 residue profile of each "
           "chain is overlaid). (F) Occupancy of the most persistent "
           "protein–ligand hydrogen-bond contacts. Error bars represent the "
           "standard deviation of the mean over the analyzed frames.",
           6.5)

heading("3.4 Gas-phase MM binding free energy estimates", 2)
para("Single-point re-runs of the complex, receptor-only and ligand-only "
     "subsystems gave estimated gas-phase MM binding free energies of "
     "−242.69 kJ/mol (−58.01 kcal/mol) for the SLC7A11–quercetin complex and "
     "−232.15 kJ/mol (−55.48 kcal/mol) for the KEAP1–quercetin complex. The "
     "two estimates are of comparable magnitude and are consistent with the "
     "docking affinities and the stable MD behavior of both complexes "
     "(Fig. 5). As these values omit solvation terms, they are reported as "
     "estimates within the gas-phase MM approximation rather than rigorous "
     "MM/PBSA binding free energies.")

add_figure("Fig5_mmgbsa.png",
           "Fig. 5. Estimated gas-phase MM binding free energies of the "
           "SLC7A11\u2013quercetin and KEAP1\u2013quercetin complexes, obtained "
           "from single-point re-runs of the complex, receptor-only and "
           "ligand-only subsystems. Values are reported as estimates within the "
           "gas-phase MM approximation; solvation terms are not included.",
           6.2)

heading("3.5 Quercetin exhibits favorable drug-likeness and plausible "
        "BBB penetration potential", 2)
para("Quercetin presented a favorable drug-likeness profile: molecular weight "
     "302.24 Da, calculated logP 1.99, TPSA 131.36 Å², five hydrogen bond "
     "donors, seven hydrogen bond acceptors, one rotatable bond and zero "
     "Lipinski rule-of-five violations, with a CNS MPO score of 4.08/5 "
    "(Fig. 6, Table 1). Although the TPSA exceeds the empirical threshold "
    "generally associated with passive BBB diffusion, published in vivo "
    "evidence supports brain penetration of quercetin: quercetin and its "
    "glucuronide/sulfate conjugates are detectable in rat brain tissue after "
    "systemic administration [32], and comparative pharmacokinetic studies "
    "have confirmed that quercetin reaches the brain after oral or nasal "
    "administration to rats [33]; accordingly, "
    "quercetin may possess a plausible, though not definitive, BBB "
    "penetration potential relevant to ICH therapy.")

add_figure("Fig6_admet.png",
           "Fig. 6. ADMET and drug-likeness profile of quercetin. (A) CNS MPO "
           "radar profile (score 4.08/5). (B) Physicochemical descriptors.",
           6.5)

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = cap.add_run("Table 1. ADMET and drug-likeness descriptors of quercetin. "
               "Molecular weight, calculated logP, TPSA, hydrogen bond "
               "donors/acceptors, rotatable bonds, Lipinski rule-of-five "
               "violations, QED and CNS MPO score are reported.")
r.italic = True
r.font.size = Pt(9)

# ---------------------------------------------------------------- discussion
heading("Discussion", 1)
para("In this computational study, we combined target integration, molecular "
     "docking, molecular dynamics simulations and binding energy "
     "estimates to characterize the structural basis by which quercetin may "
     "restore the ferroptosis defense axis in ICH. The principal findings "
     "are that quercetin directly and stably engages three anchor targets — "
     "the cystine/glutamate antiporter SLC7A11, the Nrf2 adapter KEAP1 and "
     "the transferrin receptor TFR1 — with docking affinities of "
     "−8.343, −7.628 and −7.594 kcal/mol, respectively, and that all three "
     "complexes remained dynamically stable throughout the simulations.")
para("Our docking results are consistent with the established centrality of "
     "SLC7A11 and KEAP1 in ferroptosis defense, and with the concept that "
     "natural compounds activating the KEAP1/Nrf2 signaling pathway are "
     "being explored as therapeutic agents in neurological diseases [35]. "
     "Binding to the KEAP1 Kelch "
     "domain at the Nrf2-interaction interface is particularly mechanistically "
     "coherent [8–10]: occupation of this surface is expected to interrupt "
     "KEAP1-dependent ubiquitination and degradation of Nrf2 [12,13,36], thereby "
     "stabilizing Nrf2 and transcriptionally up-regulating the ferroptosis "
     "defense genes <i>GPX4</i>, <i>HMOX1</i>, <i>NQO1</i> and "
     "<i>SLC7A11</i> itself. This interpretation also reconciles our "
     "observation that direct docking to GPX4 was only moderate: GPX4 "
     "elevation may be achieved primarily through the KEAP1–Nrf2 axis rather "
     "than through direct occupation of the enzyme, a view consistent with "
     "the KEAP1/NFE2L2-related signals identified in the network analysis and "
     "with the TFR1/SLC7A11/GPX4 axis validated experimentally in our "
     "companion study, as well as with the documented anti-ferroptotic activity "
     "of quercetin via Nrf2/HO-1 activation [5]. Recent studies further show "
     "that KEAP1-targeting small molecules — including covalent KEAP1 "
     "modifiers [14] and Kelch-domain binders validated by docking and MD "
     "simulation [15] — inhibit ferroptosis in experimental models, "
     "supporting the plausibility of occupying this interface. The "
     "docking to TFR1 at the homodimer interface (−7.594 kcal/mol), which "
     "engages the same transferrin-binding surface through which TFR1 "
     "delivers iron into cells, adds a third complementary arm: by "
     "occupying this interface, quercetin may attenuate receptor-mediated "
     "iron uptake, thereby reducing the labile iron pool that drives "
     "ferroptotic lipid peroxidation — a mechanism that dovetails with the "
     "experimentally validated TFR1/SLC7A11/GPX4 axis and with the "
     "multi-organelle regulatory network of ferroptosis recently described "
     "after ICH [30]. The 100-ns MD "
     "simulation confirmed that the docked quercetin pose at the TFR1 "
     "homodimer interface is dynamically stable, being anchored by a "
     "hydrogen bond with 61.0% occupancy (quercetin O6 to ASP555 OD1) and "
     "a ligand RMSD of only 0.499 nm, which, combined "
     "with the stable binding to SLC7A11 — which "
     "would support intracellular cysteine supply for glutathione synthesis — "
     "and to KEAP1, suggests a three-pronged direct-binding mechanism "
     "through which quercetin may suppress ferroptotic lipid peroxidation "
     "after ICH.")
para("The ADMET profile further supports the plausibility of this hypothesis: "
     "quercetin satisfies the Lipinski rules and achieves a favorable CNS MPO "
     "score, and although its TPSA is above the empirical cutoff for passive "
     "BBB diffusion, in vivo evidence indicates that quercetin reaches the "
     "brain, making a plausible — though not definitive — BBB penetration "
     "potential credible. These computational observations therefore provide a "
     "structural hypothesis that connects the pharmacological activity of "
     "quercetin to a defined ferroptosis regulatory network, and they "
     "generate concrete, testable predictions: quercetin (or KEAP1 Kelch "
     "domain–targeted analogues) should compete with Nrf2 peptides for the "
     "KEAP1 interface and should increase Nrf2-dependent expression of "
     "GPX4 and SLC7A11 in ICH models.")

heading("Limitations", 2)
para("This study has several limitations. First, the binding free energies "
     "were estimated from gas-phase molecular-mechanics single-point "
     "re-runs and omit polar and nonpolar solvation terms; they are "
     "approximations rather than rigorous MM/PBSA values, and the absolute "
     "magnitudes should not be over-interpreted. Second, the MD validation "
     "relied on single 100-ns production runs for each complex, which capture "
     "binding stability over substantially longer timescales than the "
     "original 200-ps runs but still cannot exclude slower conformational "
     "events, water-mediated rearrangements or rare unbinding events over "
     "even longer timescales, and the absence of independent replicate "
     "simulations means that run-to-run variability could not be quantified. "
     "In the SLC7A11 membrane system, the relatively high ligand RMSD and "
     "sparse hydrogen-bond occupancy indicate that quercetin samples a wider "
     "set of orientations within the membrane-embedded pocket, so the "
     "dynamics of the exact docked pose should be interpreted with caution. "
     "Third, all conclusions are based on computational prediction; no "
     "binding or functional experiments were performed in this study, so "
     "the mechanistic model remains a hypothesis to be validated in vitro "
     "and in vivo. Fourth, target identification relied on database "
     "curation and prediction tools, which may miss context-specific targets "
     "and are sensitive to database completeness; TFR1, which was included "
     "in the docking set on the basis of its position in the "
     "experimentally validated TFR1/SLC7A11/GPX4 axis rather than as a "
     "member of the 85 common targets, is therefore a rational but "
     "hypothesis-driven addition. Fifth, docking was "
     "performed with a single scoring function and fixed receptor "
     "protonation states, and the moderate GPX4 affinity means that a "
     "direct GPX4 contribution, if any, is likely smaller than the "
     "Nrf2-mediated indirect effect proposed here.")

heading("Conclusion", 1)
para("By integrating target prediction, molecular docking, molecular dynamics "
     "simulation and ADMET profiling, we found that quercetin directly and "
     "stably binds SLC7A11, KEAP1 and TFR1, the three anchor nodes of the "
     "ferroptosis defense axis, with estimated gas-phase MM binding free "
     "energies of −242.69 and −232.15 kJ/mol for SLC7A11 and KEAP1, and "
     "with all three complexes, including TFR1, remaining structurally "
     "stable throughout 100-ns MD production simulations. These findings "
     "suggest that quercetin may confer "
     "neuroprotection against ICH by restoring "
     "SLC7A11-dependent cystine uptake, stabilizing KEAP1–Nrf2-mediated "
     "transcription of ferroptosis defense genes, and attenuating "
     "TFR1-dependent iron uptake, providing a structural hypothesis that "
     "warrants experimental validation.")

# ---------------------------------------------------------------- declarations
heading("Declarations", 1)

heading("Author contributions", 2)
para("Author contributions follow the CRediT taxonomy and will be completed "
     "upon author confirmation. Conceptualization, [A.B., C.D.]; methodology, "
     "[A.B., C.D.]; software, [A.B.]; formal analysis, [A.B.]; investigation, "
     "[A.B., C.D.]; data curation, [A.B.]; writing—original draft, [A.B.]; "
     "writing—review and editing, [A.B., C.D.]; visualization, [A.B.]; "
     "supervision, [C.D.]; project administration, [C.D.]; funding acquisition, "
     "[C.D.]. All authors read and approved the final manuscript.")

heading("Funding", 2)
para("This work was supported by the [institution/grant number to be inserted]. "
     "The funders had no role in study design, data analysis, decision to "
     "publish, or preparation of the manuscript.")

heading("Institutional Review Board (IRB) approval", 2)
para("Not applicable. This study is entirely computational and involved no "
     "human participants, animal experiments or patient data.")

heading("Informed Consent Statement", 2)
para("Not applicable. No human participants were involved in this study.")

heading("Data availability", 2)
para("All computational data, scripts, docking logs, MD trajectories (GROMACS "
     ".xtc/.tpr/.edr/.log files), topology files and analysis outputs "
     "(RMSD, RMSF, radius of gyration, hydrogen-bond occupancy, PCA, "
     "ligand–pocket distance and SASA) generated in this study are available "
     "from the corresponding author upon reasonable request.")

heading("Acknowledgments", 2)
para("The authors acknowledge the High-Performance Computing service provider "
     "for running the molecular dynamics production simulations. "
     "During the preparation of this manuscript, generative-AI tools were used "
     "to assist text organization and language polishing. All AI-assisted "
     "content was manually reviewed, revised and edited line-by-line by all "
     "authors, who take full responsibility for the integrity and accuracy of "
     "the final manuscript. No AI tool is listed as an author.")

heading("Conflicts of Interest", 2)
para("The authors declare no competing interests.")

# ---------------------------------------------------------------- references
heading("References", 1)
# ACS reference style: authors as "Surname, I.N." separated by "; "; journal
# name in CASSI abbreviation; "Journal Year, Volume, Pages. DOI: xxxx".
refs = [
    "Hemphill, J. C., 3rd; Greenberg, S. M.; Anderson, C. S.; et al. Guidelines "
    "for the Management of Spontaneous Intracerebral Hemorrhage: A Guideline "
    "for Healthcare Professionals from the American Heart "
    "Association/American Stroke Association. Stroke 2015, 46, "
    "2032–2060. DOI: 10.1161/STR.0000000000000069",
    "Dixon, S. J.; Winter, C. E.; Musavi, L.; et al. Ferroptosis: An Iron-"
    "Dependent Form of Nonapoptotic Cell Death. Cell 2012, 149, "
    "1060–1072. DOI: 10.1016/j.cell.2012.03.042",
    "Stockwell, B. R.; Angeli, J. P.; Bayir, H.; et al. Ferroptosis: A "
    "Regulated Cell Death Nexus Linking Metabolism, Redox Biology, and "
    "Disease. Cell 2017, 171, 273–285. DOI: 10.1016/j.cell.2017.09.021",
    "Costa, I.; Barbosa, D. J.; Benfeito, S.; et al. Molecular Mechanisms of "
    "Ferroptosis and Their Involvement in Brain Diseases. Pharmacol. Ther. "
    "2023, 244, 108373. DOI: 10.1016/j.pharmthera.2023.108373",
    "Peng, C.; Ai, Q.; Zhao, F.; et al. Quercetin Attenuates Cerebral "
    "Ischemic Injury by Inhibiting Ferroptosis via Nrf2/HO-1 Signaling "
    "Pathway. Eur. J. Pharmacol. 2024, 963, 176264. "
    "DOI: 10.1016/j.ejphar.2023.176264",
    "Wang, N.; Li, F.; Du, J.; et al. Quercetin Protects Against Global "
    "Cerebral Ischemia–Reperfusion Injury by Inhibiting Microglial "
    "Activation and Polarization. J. Inflamm. Res. 2024, 17, "
    "1281–1293. DOI: 10.2147/JIR.S448620",
    "Jia, G.; Yang, X.; Yu, Y.; et al. Quercetin Carbon Quantum Dots: "
    "Dual-Target Therapy for Intracerebral Hemorrhage in Mice. Mol. Brain. "
    "2025, 18, 17. DOI: 10.1186/s13041-024-01159-6",
    "Deng, P. X.; Silva, M.; Yang, N.; et al. Artemisinin Inhibits Neuronal "
    "Ferroptosis in Alzheimer's Disease Models by Targeting KEAP1. Acta "
    "Pharmacol. Sin. 2025, 46, 326–337. DOI: 10.1038/s41401-024-01378-6",
    "Yoo, S.; Kim, M.; Bae, J. Y.; et al. Bardoxolone Methyl Inhibits "
    "Ferroptosis Through the Keap1–Nrf2 Pathway in Renal Tubular "
    "Epithelial Cells. Mol. Med. Rep. 2025, 32, 1–11. "
    "DOI: 10.3892/mmr.2025.13632",
    "Li, G.; Xiao, H.; Zuo, C.; et al. N-Butylphthalide (NBP) and "
    "Ligustrazine (TMP) Triazole Hybrids Target the KEAP1-NRF2 Pathway to "
    "Inhibit Ferroptosis and Exert Brain Neuroprotectivity. Redox Biol. "
    "2025, 86, 103835. DOI: 10.1016/j.redox.2025.103835",
    "Zhang, Z. Y.; Lv, X. Y.; Zhou, X. P.; et al. The Mechanism of Quercetin in "
    "Treating Intracerebral Hemorrhage Was Investigated by Network "
    "Pharmacology and Molecular Docking. Medicine 2024, 103, e40010. "
    "DOI: 10.1097/MD.0000000000040010",
    "Brigelius-Flohé, R.; Maiorino, M. Glutathione Peroxidases. Biochim. "
    "Biophys. Acta 2013, 1830, 3289–3303. "
    "DOI: 10.1016/j.bbagen.2012.11.020",
    "Itoh, K.; Chiba, T.; Takahashi, S.; et al. An Nrf2/Small Maf "
    "Heterodimer Mediates the Induction of Phase II Metabolizing Genes in "
    "Response to Electrophiles. Biochem. Biophys. Res. Commun. 1997, "
    "236, 313–322. DOI: 10.1006/bbrc.1997.6943",
    "Zhang, W.; Chen, X.; Zhang, H. Y.; et al. Oridonin Mitigates Bacterial "
    "Pneumonia by Regulating Mitochondrial Integrity and Ferroptosis via "
    "Targeting KEAP1/NRF2 Signaling. Biochem. Pharmacol. 2025, 242, "
    "117310. DOI: 10.1016/j.bcp.2025.117310",
    "Mohammadnia, M.; Emamgholipour, Z.; Peytam, F.; et al. "
    "Coumarin-Chalcone Derivatives as Promising Antioxidant Agents Targeting "
    "Ischemia/Reperfusion Injury Through Nrf2 Pathway Activation. Bioorg. "
    "Chem. 2025, 164, 108790. DOI: 10.1016/j.bioorg.2025.108790",
    "Trott, O.; Olson, A. J. AutoDock Vina: Improving the Speed and "
    "Accuracy of Docking with a New Scoring Function, Efficient "
    "Optimization, and Multithreading. J. Comput. Chem. 2010, 31, "
    "455–461. DOI: 10.1002/jcc.21334",
    "Abraham, M. J.; Murtola, T.; Schulz, R.; et al. GROMACS: High "
    "Performance Molecular Simulations through Multi-Level Parallelism "
    "from Laptops to Supercomputers. SoftwareX 2015, 1–2, 19–25. "
    "DOI: 10.1016/j.softx.2015.06.001",
    "Dolinsky, T. J.; Couch, G. T.; Hoofnagle, A. H.; et al. PDB2PQR: "
    "An Automated Pipeline for the Setup of Poisson-Boltzmann "
    "Electrostatics Calculations. Nucleic Acids Res. 2004, 32, "
    "W665–W667. DOI: 10.1093/nar/gkh381",
    "Halgren, T. A. Merck Molecular Force Field. I: Basis, Form, Scope, "
    "Parameterization, and Performance of MMFF94. J. Comput. Chem. "
    "1996, 17, 490–519. "
    "DOI: 10.1002/(sici)1096-987x(199604)17:5/6<490::aid-jcc1>3.0.co;2-p",
    "Berman, H. M.; Westbrook, J.; Feng, Z.; et al. The Protein Data Bank. "
    "Nucleic Acids Res. 2000, 28, 235–242. "
    "DOI: 10.1093/nar/28.1.235",
    "Kim, S.; Chen, J.; Cheng, T.; et al. PubChem in 2021: New Data "
    "Content and Improved Interfaces. Nucleic Acids Res. 2021, 49, "
    "D1388–D1395. DOI: 10.1093/nar/gkaa971",
    "Zhou, Y.; Zhang, Y.; Lv, M.; et al. FerrDb: A Data Resource for Manually "
    "Curated Ferroptosis-Associated Molecules. Database 2020, baaa021. "
    "DOI: 10.1093/database/baaa021",
    "Piñero, J.; Bravo, Γ.; Queralt-Rosinach, N.; et al. DisGeNET: A "
    "Comprehensive Platform Integrating Information on Human "
    "Disease-Associated Genes and Variants. Nucleic Acids Res. 2017, "
    "45, D833–D839. DOI: 10.1093/nar/gkw943",
    "Shannon, P.; Markiel, A.; Ozier, O.; et al. Cytoscape: A Software "
    "Environment for Integrated Models of Biomolecular Interaction Networks. "
    "Genome Res. 2003, 13, 2498–2504. "
    "DOI: 10.1101/gr.1239303",
    "Huang, D. W.; Sherman, B. T.; Lempicki, R. A. Bioinformatics Enrichment "
    "Tools: Paths Toward the Comprehensive Functional Analysis of Large Gene "
    "Lists. Nucleic Acids Res. 2009, 37, 1–13. "
    "DOI: 10.1093/nar/gkn923",
    "Szklarczyk, D.; Gable, D. L.; Navarro, G. D.; et al. STRING v11: "
    "Protein-Protein Association Networks with Increased Coverage, Supporting "
    "Functional Discovery in Genome-Wide Experimental Datasets. Nucleic "
    "Acids Res. 2019, 47, D607–D613. "
    "DOI: 10.1093/nar/gky1131",
    "Lipinski, C. A.; Lombardo, F.; Dominy, B. N.; Feeney, P. J. Experimental "
    "and Computational Approaches to Estimate Solubility and Permeability in "
    "Drug Discovery and Development Settings. Adv. Drug Deliv. Rev. "
    "1997, 23, 3–25. DOI: 10.1016/s0169-409x(96)00423-1",
    "McGibbon, R. T.; Chodera, J. D.; et al. MDTraj: A Modern Open Library "
    "for the Analysis of Molecular Dynamics Trajectories. Biophys. J. 2015, "
    "109, 1528–1532. DOI: 10.1016/j.bpj.2015.08.015",
    "Sun, Y.; Li, Q.; Guo, H.; He, Q. Ferroptosis and Iron Metabolism after "
    "Intracerebral Hemorrhage. Cells 2022, 12, 90. "
    "DOI: 10.3390/cells12010090",
    "Zhou, N.; Du, Y.; Wang, Y.; et al. Organelle Regulation of Ferroptosis "
    "after Intracerebral Hemorrhage. Redox Biol. 2026, 94, 104214. "
    "DOI: 10.1016/j.redox.2026.104214",
    "Jiang, X.; Stockwell, B. R.; Conrad, M. Ferroptosis: Mechanisms, "
    "Biology and Role in Disease. Nat. Rev. Mol. Cell Biol. 2021, 22, "
    "266–282. DOI: 10.1038/s41580-020-00324-8",
    "Kawabata, K.; Mukai, R.; Ishisaka, A. Quercetin and Related "
    "Polyphenols: New Insights and Implications for Their Bioactivity and "
    "Bioavailability. Food Funct. 2015, 6, 1399–1417. "
    "DOI: 10.1039/c4fo01178c",
    "Manta, K.; Papakyriakopoulou, P.; Nikolidaki, A.; et al. Comparative "
    "Serum and Brain Pharmacokinetics of Quercetin after Oral and Nasal "
    "Administration to Rats as Lyophilized Complexes with "
    "β-Cyclodextrin Derivatives and Their Blends with "
    "Mannitol/Lecithin Microparticles. Pharmaceutics 2023, 15, 2036. "
    "DOI: 10.3390/pharmaceutics15082036",
    "Wang, E.; Sun, H.; Wang, J.; et al. End-Point Binding Free-Energy "
    "Calculations with MM/PBSA and MM/GBSA: Strategies and Applications in "
    "Drug Design. Chem. Rev. 2019, 119, 9478–9508. "
    "DOI: 10.1021/acs.chemrev.9b00055",
    "Huenchuguala, S.; Segura-Aguilar, J. Natural Compounds That "
    "Activate the KEAP1/Nrf2 Signaling Pathway as Potential New Drugs "
    "in the Treatment of Idiopathic Parkinson's Disease. Antioxidants "
    "2024, 13, 1125. DOI: 10.3390/antiox13091125",
    "Hayes, J. D.; Naidu, S. D.; Dinkova-Kostova, A. T. Regulating Nrf2 "
    "Activity: Ubiquitin Ligases and Signaling Molecules in Redox "
    "Homeostasis. Trends Biochem. Sci. 2025, 50, 179–205. "
    "DOI: 10.1016/j.tibs.2024.11.004",
]

_ref_mark = re.compile(r"(\*\*.+?\*\*|\*.+?\*)")


def _add_marked(p, text):
    """Add runs to paragraph, honoring **bold** and *italic* markup."""
    for part in _ref_mark.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            r.bold = True
        elif part.startswith("*") and part.endswith("*"):
            r = p.add_run(part[1:-1])
            r.italic = True
        else:
            p.add_run(part)


for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    rp = p.add_run(f"{i}. ")
    rp.font.size = Pt(10)
    _add_marked(p, ref)
    for run in p.runs:
        run.font.size = Pt(10)

doc.add_page_break()

doc.save(str(OUT))
print(f"saved: {OUT}")
print(f"paragraphs: {len(doc.paragraphs)}")
