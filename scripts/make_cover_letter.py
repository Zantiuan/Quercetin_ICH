# -*- coding: utf-8 -*-
"""Generate the Cover Letter (docx) for submission to Antioxidants (MDPI)."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Antioxidants_投稿CoverLetter.docx"

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)


def para(text, bold=False, align=None):
    p = doc.add_paragraph()
    if align:
        p.alignment = align
    run = p.add_run(text)
    run.bold = bold
    return p


# ---------------------------------------------------------------- letterhead
para("Cover Letter", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
para("")

para("To the Editor-in-Chief,", bold=True)
para("Antioxidants (MDPI)", bold=True)
para("")

para("Date: 10 December 2026")
para("")

para("Re: Submission of manuscript entitled "
     "“Quercetin Targets SLC7A11, KEAP1 and TFR1 to Restore the Ferroptosis "
     "Defense Axis in Intracerebral Hemorrhage: In Silico Prediction and "
     "Molecular Dynamics Simulation”", bold=True)
para("")

para("Dear Editor,")
para("")

para("We are pleased to submit our manuscript entitled “Quercetin Targets "
     "SLC7A11, KEAP1 and TFR1 to Restore the Ferroptosis Defense Axis in "
     "Intracerebral Hemorrhage: In Silico Prediction and Molecular Dynamics "
     "Simulation” for consideration for publication in Antioxidants.")
para("")

para("Intracerebral hemorrhage (ICH) triggers ferroptotic neuronal death, and "
     "the ferroptosis defense axis — centered on SLC7A11, the KEAP1–Nrf2 "
     "transcriptional axis and the transferrin receptor TFR1 — represents a "
     "mechanistically attractive target for neuroprotective intervention. "
     "Although the natural flavonoid quercetin has demonstrated "
     "anti-ferroptotic activity after ICH, the structural basis of its "
     "interactions with these regulators has not been systematically "
     "characterized. In this study, we integrated three gene sets to identify "
     "85 common targets enriched for the ferroptosis pathway, performed "
     "molecular docking of quercetin against seven ferroptosis-related "
     "proteins, and validated the three anchor targets (SLC7A11, KEAP1 and "
     "TFR1) by 100-ns molecular dynamics simulations, gas-phase binding "
     "energy estimates and ADMET profiling. Quercetin bound all three anchor "
     "targets with favorable affinities and the complexes remained dynamically "
     "stable throughout the simulations, supporting a three-pronged "
     "direct-binding hypothesis for the restoration of the ferroptosis "
     "defense axis.")
para("")

para("We believe this work is well suited to Antioxidants because it addresses "
     "the antioxidant defense mechanisms relevant to oxidative cell death, "
     "and it falls squarely within the journal’s scope in accepting in silico "
     "computational simulation, network pharmacology and molecular "
     "docking–MD studies. The findings provide a structurally grounded, "
     "testable hypothesis that connects the pharmacological activity of "
     "quercetin to a defined ferroptosis regulatory network.")
para("")

# ---------------------------------------------------------------- mandatory declarations
para("We would like to make the following declarations:", bold=True)
para("")
para("1. This manuscript has not been published previously and is not under "
     "consideration by any other journal. All authors have approved the "
     "manuscript and agree with its submission to Antioxidants.")
para("")
para("2. This study is entirely computational. No human participants, animal "
     "experiments or patient data were involved; accordingly, institutional "
     "review board approval and informed consent statements are not "
     "applicable. All limitations of the purely computational approach are "
     "explicitly stated in the Limitations section of the manuscript.")
para("")

# ---------------------------------------------------------------- computational-specific note
para("In accordance with Antioxidants’ requirements for purely computational "
     "studies, we wish to emphasize that the findings presented in this "
     "manuscript are in silico predictions and computational hypotheses. The "
     "molecular docking and molecular dynamics results provide structural "
     "evidence supporting the proposed binding interactions, but they do not "
     "constitute experimental proof. The estimated binding free energies are "
     "gas-phase molecular-mechanics approximations and are not rigorous "
     "MM/PBSA values; we have refrained from over-interpreting their absolute "
     "magnitudes. All conclusions should be understood as a hypothesis that "
     "requires dedicated in vitro and in vivo experimental validation, which "
     "we have clearly stated throughout the manuscript, including the "
     "Limitations section.")
para("")

para("During the preparation of this manuscript, generative-AI tools were used "
     "to assist text organization and language polishing. All AI-assisted "
     "content was manually reviewed, revised and edited line-by-line by all "
     "authors, who take full responsibility for the integrity and accuracy of "
     "the final manuscript. No AI tool is listed as an author.")
para("")

para("We declare no competing interests. All data supporting the findings of "
     "this study are available from the corresponding author upon reasonable "
     "request.")
para("")

para("We thank you for your consideration of our manuscript and look forward "
     "to your response.")
para("")

para("Sincerely,", bold=True)
para("")
para("[Corresponding author name]")
para("[Title, Affiliation]")
para("[Email address]")
para("[ORCID]")

doc.save(str(OUT))
print(f"saved: {OUT}")
print(f"paragraphs: {len(doc.paragraphs)}")
