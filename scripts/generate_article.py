#!/usr/bin/env python3
"""
Daily NEET Dropper article generator for neetdropper.com
Generates a complete HTML article using Claude API and saves it to the repo.
Run via GitHub Actions on a daily schedule.
"""

import anthropic
import os
import sys
import random
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
import seo_utils as su
import topic_picker
import article_guard

DOMAIN = "neetdropper.com"
SITE_NAME = "NEETDropper"

AUTHORS = ["Ananya Sharma", "Rohan Verma", "Priya Nair", "Arjun Mehta", "Sneha Iyer", "Karan Malhotra", "Divya Reddy", "Aditya Joshi"]

def add_byline(html, today_display):
    author = random.choice(AUTHORS)
    byline = (
        '<div style="max-width:800px;margin:20px auto 0;padding:0 24px;'
        'font-family:-apple-system,sans-serif;font-size:0.88rem;color:#6b7280;">'
        f'By <a href="https://neet.padhle.in" style="color:#E8A020;text-decoration:none;font-weight:600;">{author}</a>'
        f' &middot; \U0001F4C5 {today_display}</div>'
    )
    idx = html.find("<body")
    if idx == -1:
        return byline + html
    end = html.find(">", idx)
    if end == -1:
        return byline + html
    end += 1
    return html[:end] + byline + html[end:]

# 35 dropper-focused topic rotation - cycles through by day of year
TOPICS = [
    {"slug": "dropper-time-management-strategy", "title": "Time Management for NEET Droppers: The 10-Hour Daily Plan That Works", "subject": "Strategy"},
    {"slug": "neet-biology-human-physiology-dropper", "title": "Human Physiology for NEET Droppers: 20 Questions Worth Mastering", "subject": "Biology"},
    {"slug": "dropper-first-month-plan", "title": "Your First Month as a NEET Dropper: What to Do in June and July", "subject": "Strategy"},
    {"slug": "neet-physics-mechanics-dropper", "title": "Mechanics for NEET Droppers: Rebuild the Chapter That Costs You Most", "subject": "Physics"},
    {"slug": "aim720-vs-allen-dropper", "title": "AIM720 vs Allen for NEET Droppers: Honest Comparison 2027", "subject": "Coaching"},
    {"slug": "neet-chemistry-organic-dropper", "title": "Organic Chemistry for NEET Droppers: Named Reactions and GOC First", "subject": "Chemistry"},
    {"slug": "dropper-mock-test-analysis", "title": "How to Analyse NEET Mock Tests as a Dropper to Jump 80 Marks", "subject": "Strategy"},
    {"slug": "neet-biology-genetics-dropper", "title": "Genetics for NEET Droppers: Mendelian Laws, Linkage and Mutation", "subject": "Biology"},
    {"slug": "dropper-family-pressure-guide", "title": "Handling Family Pressure During NEET Drop Year: Practical Guide", "subject": "Mindset"},
    {"slug": "neet-physics-electrostatics-dropper", "title": "Electrostatics for NEET Droppers: From Coulomb to Capacitors in 2 Weeks", "subject": "Physics"},
    {"slug": "neet-chemistry-p-block-dropper", "title": "P-Block Elements for NEET Droppers: 6-8 Free Marks You Cannot Miss", "subject": "Chemistry"},
    {"slug": "dropper-biology-ncert-strategy", "title": "NCERT Biology Reading Strategy for NEET Droppers: Line by Line Guide", "subject": "Biology"},
    {"slug": "dropper-february-slump-fix", "title": "The February Slump: Why NEET Droppers Lose Momentum and How to Fix It", "subject": "Mindset"},
    {"slug": "neet-physics-optics-dropper", "title": "Ray and Wave Optics for NEET Droppers: Quick Revision Strategy", "subject": "Physics"},
    {"slug": "neet-chemistry-electrochemistry-dropper", "title": "Electrochemistry for NEET Droppers: Numericals and Concepts Simplified", "subject": "Chemistry"},
    {"slug": "dropper-biology-reproduction-guide", "title": "Reproduction Chapters for NEET Droppers: Class 12 Chapters 1-4 Covered", "subject": "Biology"},
    {"slug": "dropper-self-study-vs-coaching", "title": "Self Study vs Coaching for NEET Droppers: Which Actually Works?", "subject": "Strategy"},
    {"slug": "neet-physics-modern-physics-dropper", "title": "Modern Physics for NEET Droppers: Photoelectric and Nuclear in 3 Days", "subject": "Physics"},
    {"slug": "neet-chemistry-inorganic-dropper", "title": "Inorganic Chemistry for NEET Droppers: Why Droppers Ignore It and Pay", "subject": "Chemistry"},
    {"slug": "dropper-score-improvement-case", "title": "How NEET Droppers Improve by 120 Marks: What the Data Shows", "subject": "Strategy"},
    {"slug": "neet-biology-ecology-dropper", "title": "Ecology for NEET Droppers: 5-6 Easy Marks from Environmental Science", "subject": "Biology"},
    {"slug": "dropper-mental-health-routine", "title": "Mental Health Routine for NEET Dropper Students: Daily Habits That Help", "subject": "Mindset"},
    {"slug": "neet-physics-thermodynamics-dropper", "title": "Thermodynamics for NEET Droppers: Laws, Processes and Predictable Questions", "subject": "Physics"},
    {"slug": "neet-chemistry-coordination-dropper", "title": "Coordination Compounds for NEET Droppers: IUPAC and Isomerism Guide", "subject": "Chemistry"},
    {"slug": "dropper-biology-biotechnology", "title": "Biotechnology for NEET Droppers: Recombinant DNA and PYQ Analysis", "subject": "Biology"},
    {"slug": "dropper-600-score-roadmap", "title": "Roadmap to NEET 600+ for Droppers: Month-by-Month Score Targets", "subject": "Strategy"},
    {"slug": "neet-physics-current-electricity-dropper", "title": "Current Electricity for NEET Droppers: Circuits, KVL and Kirchhoff", "subject": "Physics"},
    {"slug": "neet-chemistry-physical-dropper", "title": "Physical Chemistry for NEET Droppers: Rate Laws, EMF and Solutions", "subject": "Chemistry"},
    {"slug": "dropper-biology-plant-physiology", "title": "Plant Physiology for NEET Droppers: Photosynthesis and Hormones Guide", "subject": "Biology"},
    {"slug": "padhle-aim720-dropper-batch-details", "title": "Padhle AIM720 Batch for Droppers: What Is Included and Is It Worth It", "subject": "Coaching"},
    {"slug": "neet-dropper-revision-schedule", "title": "NEET Dropper Revision Schedule: Last 3 Months Countdown Plan", "subject": "Strategy"},
    {"slug": "neet-physics-waves-dropper", "title": "Waves and Sound for NEET Droppers: Doppler Effect and Standing Waves", "subject": "Physics"},
    {"slug": "neet-chemistry-biomolecules-dropper", "title": "Biomolecules for NEET Droppers: Proteins, DNA and Carbohydrates Simplified", "subject": "Chemistry"},
    {"slug": "dropper-biology-evolution-guide", "title": "Evolution for NEET Droppers: Darwin, Origin of Life and Exam Pattern", "subject": "Biology"},
    {"slug": "dropper-exam-day-strategy", "title": "Exam Day Strategy for NEET Droppers: Sequence, Timing and Triage", "subject": "Strategy"},
    {"slug": "dropper-molecular-inheritance-strategy", "title": "Molecular Basis of Inheritance for NEET Droppers: The Chapter That Trips Up Repeaters", "subject": "Biology"},
    {"slug": "dropper-body-fluids-circulation", "title": "Body Fluids and Circulation: A Second-Attempt Revision Guide for Droppers", "subject": "Biology"},
    {"slug": "dropper-neural-control-guide", "title": "Neural Control and Coordination for NEET Droppers: Fast Revision Framework", "subject": "Biology"},
    {"slug": "dropper-health-disease-immunity", "title": "Human Health and Disease: What Droppers Repeatedly Get Wrong", "subject": "Biology"},
    {"slug": "dropper-biology-ecosystem-guide", "title": "Ecosystem and Environment for NEET Droppers: High-Yield Quick Revision", "subject": "Biology"},
    {"slug": "dropper-physics-units-measurement", "title": "Units and Measurements: The Easy Marks Droppers Often Still Lose", "subject": "Physics"},
    {"slug": "dropper-physics-laws-of-motion", "title": "Laws of Motion for NEET Droppers: Fixing Numerical Mistakes from Attempt One", "subject": "Physics"},
    {"slug": "dropper-physics-gravitation-guide", "title": "Gravitation for NEET Droppers: A Focused Second-Attempt Revision", "subject": "Physics"},
    {"slug": "dropper-physics-oscillations-guide", "title": "Oscillations for NEET Droppers: SHM Concepts Simplified for Repeaters", "subject": "Physics"},
    {"slug": "dropper-physics-emi-ac-guide", "title": "Electromagnetic Induction and AC for NEET Droppers: Where Marks Are Lost", "subject": "Physics"},
    {"slug": "dropper-chemistry-mole-concept", "title": "Mole Concept for NEET Droppers: Rebuilding the Foundation Before Attempt Two", "subject": "Chemistry"},
    {"slug": "dropper-chemistry-atomic-structure", "title": "Structure of Atom for NEET Droppers: Quantum Numbers Made Simple", "subject": "Chemistry"},
    {"slug": "dropper-chemistry-periodic-trends", "title": "Periodic Classification for NEET Droppers: Memorizing Trends the Right Way", "subject": "Chemistry"},
    {"slug": "dropper-chemistry-bonding-guide", "title": "Chemical Bonding for NEET Droppers: VSEPR and Hybridization Revisited", "subject": "Chemistry"},
    {"slug": "dropper-chemistry-redox-guide", "title": "Redox Reactions for NEET Droppers: A Cleaner Way to Balance Equations", "subject": "Chemistry"},
    {"slug": "dropper-second-attempt-mindset", "title": "The Second-Attempt Mindset: How Successful NEET Droppers Think Differently", "subject": "Strategy"},
    {"slug": "dropper-parent-conversation-guide", "title": "How to Talk to Your Parents About Dropping for NEET: A Practical Script", "subject": "Strategy"},
    {"slug": "dropper-social-media-detox", "title": "Social Media and NEET Droppers: Why the Break Matters More Than You Think", "subject": "Strategy"},
    {"slug": "dropper-diwali-slump-recovery", "title": "The Diwali Slump: Getting Back on Track During NEET Drop Year", "subject": "Strategy"},
    {"slug": "dropper-100-days-plan", "title": "The Final 100 Days: A NEET Dropper's Countdown Study Plan", "subject": "Strategy"},
    {"slug": "dropper-mock-test-score-plateau", "title": "Stuck at the Same Mock Test Score? Why NEET Droppers Plateau and How to Break It", "subject": "Strategy"},
    {"slug": "dropper-sleep-schedule-guide", "title": "Sleep and Study Schedule for NEET Droppers: What Actually Works", "subject": "Strategy"},
    {"slug": "dropper-comparison-with-batchmates", "title": "Why Comparing Yourself to Your NEET Batchmates Is Hurting Your Drop Year", "subject": "Strategy"},
    {"slug": "dropper-aim720-mentorship-experience", "title": "A Day in the Life of an AIM720 Dropper Batch Student", "subject": "Coaching"},
    {"slug": "dropper-exam-day-nerves", "title": "Managing Exam Day Nerves: A NEET Dropper's Guide to Staying Calm", "subject": "Strategy"},
]


def get_today_topic():
    return topic_picker.pick_topic(TOPICS, SITE_NAME, DOMAIN)


def generate_article_html(topic):
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    today = datetime.now().strftime("%B %d, %Y")

    prompt = (
        "Write a complete, standalone HTML article page for neetdropper.com.\n\n"
        "Topic: " + topic['title'] + "\n"
        "Subject tag: " + topic['subject'] + "\n"
        "Filename slug: " + topic['slug'] + "\n"
        "Date: " + today + "\n\n"
        "Requirements:\n"
        "- Facts to keep right: NEET UG is a multiple-choice paper of 180 questions (4 marks for a right answer, minus 1 for a wrong one, 720 total); it has no long-answer or 'X-mark' questions. Subject split: Biology 90 questions (Botany 45, Zoology 45), Physics 45, Chemistry 45. The paper is 180 minutes long, so one minute per question on average, and calculators are not allowed. That is one minute for every subject (never write 4 minutes for a Chemistry question). Use only real NCERT chapter names (for example: enzymes are in Biomolecules, plant tissues are in Anatomy of Flowering Plants, seeds are in Morphology of Flowering Plants). Before you write a worked numerical example, solve it fully in private and pick numbers that come out clean; print only the finished solution, never your own checking or corrections. Right facts: uniform circular motion is in Motion in a Plane and banking of roads is in Laws of Motion; on a banked road friction acts along the slope, so with friction N cos A = mg + f sin A at the maximum speed; in a metal ion concentration cell Q = [dilute, anode] / [concentrated, cathode]; when the volume of a gas equilibrium is halved, every concentration ends up higher than before even though the equilibrium shifts; 2.3 g of ethanol burns to 4.4 g CO2 and 2.7 g H2O. Never state how many questions, marks or what percentage a chapter carries in NEET, and never write that toppers say something. Name NCERT chapters, never number them (the numbers changed). Every question has one correct option only (no multi-select). NRI seats (MCC 2026 bulletin): deemed universities keep 15 percent NRI seats, filled by MCC from Round 1; state authorities fill NRI seats in private colleges; colleges never admit directly or by interview; never estimate course fees; a student who chooses Float keeps the earlier seat if no upgrade comes. Botany and Zoology together have 90 questions (45 each), never 90 for one of them, and every wrong answer costs 1 mark. Ethers with HI or HBr: with primary or secondary groups the smaller group becomes the halide (SN2), a tertiary group becomes the tertiary halide (SN1), and an alkyl aryl ether gives a phenol plus the alkyl halide; Markovnikov is not used here; CH3-O-CH2CH3 is methoxyethane. Phenol is a weaker acid than carbonic acid, so it gives no CO2 with NaHCO3; dilute HNO3 at 298 K gives o- and p-nitrophenol, concentrated HNO3 gives picric acid, bromine water gives 2,4,6-tribromophenol, bromine in CS2 gives monobromophenols. A chiral carbon needs four different groups: check each example (2-bromobutane is chiral, 2-bromopropane and 2-bromo-2-chloropropane are not). A dielectric slab is pulled into a capacitor whether the battery is connected or not. The A-band also contains the overlap with thin filaments. Hormones are in Chemical Coordination and Integration, oogenesis is in Human Reproduction. A state rank lists only candidates eligible and registered in that state, and being a smaller number than the All India Rank does not make a seat easier; an upgrade cancels the earlier seat; MCC Round 1 has free exit, Round 2 exit loses the security deposit, a joined Round 3 seat cannot be resigned; states set their own rules. In 2H2S + SO2, sulfur goes from -2 to 0 and hydrogen stays +1; a species that gains electrons is reduced. A change such as Fe2+ to Fe3+ is redox. A dominant trait is the one seen in the F1 of a pure-breeding cross; never say that the more common trait is dominant. RQ: carbohydrate 1, tripalmitin 0.7, protein about 0.9, malic acid 1.33, oxalic acid 4; an RQ of 0.85 is halfway between fat and carbohydrate. AUG is the start codon; never call UUG a start codon. In ethene each carbon forms three sigma bonds and one pi bond. Never write today's date as the exam date. Compton scattering, Davisson-Germer, radioactive decay and nuclear half-life are not in the NEET UG syllabus: do not teach them. In Chemical Kinetics, NCERT derives only zero-order and first-order integrated equations. The strand complementary to 5'-ATGC-3' is 3'-TACG-5', which is the same as 5'-GCAT-3' (never write 3'-GCAT-5'): when you reverse the order of the bases, swap the 5' and 3' labels too. Ecological succession is not in the NEET UG syllabus. Hydration of an alkyne gives a ketone, except ethyne, which gives ethanal. HBr adds to 3,3-dimethylbut-1-ene with a methyl shift to give 2-bromo-2,3-dimethylbutane. Exam day rules (NTA 2026 bulletin): entry 11:00 AM to 1:30 PM, exam 2:00 PM to 5:00 PM; pens, water bottles, snacks and watches are not allowed; the exact centre is printed on the admit card and is never changed; say that the 2027 rules may differ. Basicity in water (NCERT): methyl amines 2 deg > 1 deg > 3 deg > NH3, ethyl amines 2 deg > 3 deg > 1 deg > NH3; never write that primary amines are the most basic. Thiols and thioethers are not a unit in the syllabus. In a buffer the volume cancels in [A-]/[HA], so the mole ratio works directly. From rest with uniform acceleration, displacements in successive seconds are in the ratio 1:3:5:7. In oogenesis, meiosis I completes before ovulation and meiosis II only when a sperm enters. Meiosis stages are in the NCERT chapter Cell Cycle and Cell Division; immunity is in Human Health and Disease (four innate barriers: physical, physiological, cellular, cytokine). Never write that something appears in '1 in 4 questions' or 'almost every paper'. Describe Padhle AIM720 only as: two-way live classes, weekly mentor call, daily doubt support, weekly tests. Where NCERT gives a figure, use it (e.g. net 38 ATP per glucose) and mention newer estimates only as extra. Equal marks are separated by the NTA tie-break: Biology, then Chemistry, then Physics, then a lower proportion of wrong answers, and finally a random process (2026 bulletin). Do not claim experience or analysis you do not have (no 'after analysing years of papers', 'hundreds of students', 'tested every year'). NEET UG currently has no upper age limit and no cap on attempts; do not state an age limit. Do not invent dates, seat numbers, cutoffs, target scores or student counts, never promise guaranteed marks, guaranteed success or a 720/720 score, do not say what share of questions comes from a topic, and never claim that students cracked ranks or got results through Padhle or any coaching: if a number changes every year, say so and point students to the official NTA, MCC or NMC notices. Do not give a fixed number of questions per chapter or topic (no '8 to 12 questions from X'); say it usually carries a few questions and that it varies each year. More facts to keep right (29 Dec 2026): a cyanohydrin has both OH and C≡N on the same carbon; an enamine has C=C-N, not C=N; an imine from a primary amine is C=N-R with no H on N; aldehydes react faster than ketones for steric AND electronic reasons. A negative ΔH alone does not make a reaction spontaneous (ΔG does); for gases ΔH = ΔU + ΔngRT is in NCERT and can be asked. Compare solubility from Ksp directly only for salts of the same type; the power in Ksp is the number of ions, not the charge. The PCT reabsorbs 70 to 80 per cent of electrolytes and water (NCERT), and urea is partly reabsorbed. Fat never solidifies inside blood vessels. For unlike charges the zero-force point lies outside the pair, near the smaller charge; check that distances in a numerical fit the geometry. Write less-than and greater-than signs as &lt; and &gt; in HTML. Never say a method will answer 80 or 90 per cent of questions. The NEET UG 2027 bulletin, date and mode are not announced as of 29 Dec 2026: call any pattern the 2026 pattern. Statement-based, assertion-reason and match questions do appear, each with one correct option. More facts to keep right (30 Dec 2026): E2 is fastest for tertiary halides (3 deg > 2 deg > 1 deg) and a strong base with a tertiary halide gives mainly the alkene; a methyl carbon is not a primary carbon. [Fe(CN)6]4- is pale yellow, not colorless; d0 and d10 ions have no d-d color. Coordination isomers swap ligands between a complex cation and a complex anion ([Co(NH3)6][Cr(CN)6]); ionisation isomers are [Co(NH3)5(SO4)]Br and [Co(NH3)5Br]SO4. Chelates are more stable because replacing monodentate ligands by a chelating one raises the number of free particles. Pt2+ and Pd2+ are square planar even with Cl-. A nucleoside is base + sugar only; a nucleotide also has phosphate; replication is in Molecular Basis of Inheritance. In a concentration cell the net change is ion (concentrated) to ion (dilute), and it is a type of galvanic cell. Check every theoretical yield from moles (5.6 g Fe gives 16.25 g FeCl3). The Doppler effect is not in the NEET UG 2026 syllabus: do not teach it. A wrong answer is 1 mark below a blank and 5 marks below a right answer. Objections to the answer key are settled before the result. Never give example ranks for a mark (such as '600 marks = rank 5,000'). More facts to keep right (1 Jan 2027): variable oxidation states come from ns and (n-1)d electrons of similar energy; oxygen and fluorine stabilise high oxidation states, CO stabilises low ones; [Fe(CN)6]3- is not colorless. For a salt of a weak acid and a weak base, the solution is acidic if Ka > Kb and basic if Kb > Ka. Crystal structures (NaCl, CsCl, CaF2) are not in the syllabus. Ca3(PO4)2 is an A3B2 salt (Ksp = 108 s^5). Denaturation destroys secondary and tertiary structure and keeps the primary structure; it is often not reversible (boiled egg white). The Krebs cycle is in the matrix and the electron transport chain is on the inner mitochondrial membrane; a centriole is nine triplets with nothing in the centre (9+0); cellulose is not made in the Golgi; the nucleus has no working ribosomes; never write that lysosomes are absent from plants. One myosin cycle uses one ATP. NCERT breathing values: alveolar pO2 104, arterial 95, tissues 40 mmHg; vital capacity = TV + IRV + ERV, about 4000 to 4600 mL. Secondary amines give enamines directly; a base turns a cyanohydrin back into the ketone. Nitration of phenol is never at the meta position. HBr and 3,3-dimethylbut-1-ene: a secondary carbocation forms first, then a methyl shift. Gravitation is its own chapter; Earth loses hydrogen and helium but keeps nitrogen and oxygen.\n"
        "- Full valid HTML5 document with DOCTYPE, head, body\n"
        "- Title tag: " + topic['title'] + " | NeetDropper\n"
        "- Meta description 140-155 chars for NEET dropper students\n"
        "- Navy/gold color scheme (#0C1B33 navy, #E8A020 gold)\n"
        "- Navigation bar with links to /, /neet-dropper-complete-guide.html, /best-coaching-for-droppers.html, https://neet.padhle.in\n"
        "- Article hero section with navy gradient background\n"
        "- 900-1200 words of genuine, dropper-specific body content\n"
        "- 3-4 H2 sections with specific chapter references and dropper-focused strategies\n"
        "- End the article body with an H2 'Frequently Asked Questions' section: 4-5 real student questions as H3 headings ending in '?', each followed by one <p> answer of 2-3 sentences\n"
        "- Include exactly one summary table in the body (an HTML <table> with a <thead> header row and 3-6 rows), e.g. key terms vs meaning, formula vs use, or common mistake vs fix; style it inline: border-collapse:collapse; width:100%; cells with padding:8px and border:1px solid #ddd. Only facts you are sure of. If you add any <img>, give it a descriptive alt text\n"
        "- At least one highlight-box div (background #FFF6E0, border-left 4px #E8A020)\n"
        "- One cta-box div about the Padhle AIM720 batch, linking to https://neet.padhle.in. Padhle runs this website, so call it 'our own course'. Never call it #1, best, top or recommended, never call the site independent, and do not state a fee, a refund promise or student results\n"
        "- Footer with copyright and links\n"
        "- No filler - every sentence must be useful to a NEET dropper student\n"
        "- Return ONLY the complete HTML, no markdown fences, no explanation"
    )

    message = article_guard.create(client, 
        model="claude-haiku-4-5-20251001",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    )

    html = message.content[0].text.strip()

    if html.startswith("```html"):
        html = html[7:]
    elif html.startswith("```"):
        html = html[3:]
    if html.endswith("```"):
        html = html[:-3]

    return html.strip()


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set.")
        sys.exit(1)

    topic = get_today_topic()
    filename = topic['slug'] + ".html"
    today_str = datetime.now().strftime("%Y-%m-%d")

    print("Topic: " + topic['title'])
    print("Output: " + filename)

    if os.path.exists(filename):
        print(filename + " already exists - skipping to avoid overwrite.")
        sys.exit(0)

    print("Calling Claude API...")
    html = generate_article_html(topic)
    html = add_byline(html, datetime.now().strftime("%B %d, %Y"))

    url = f"https://{DOMAIN}/{filename}"
    title = topic["title"]
    description = su.extract_description(html, title)

    tagged_html = su.publish_article(
        article_html=html, site_name=SITE_NAME, domain=DOMAIN,
        canonical_url=url, title=title, description=description,
        date_iso=today_str, category=topic["subject"],
    )

    with open(filename, "w", encoding="utf-8") as f:
        f.write(tagged_html)

    print("Saved " + filename + " (" + str(len(tagged_html)) + " bytes)")
    print("SEO tags injected, manifest/sitemap/homepage/archive rebuilt")
    print("Done!")


if __name__ == "__main__":
    main()
