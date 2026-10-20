---
name: research-grants
description: "Supports research proposal preparation and review for NSF, NIH, DOE, DARPA, and Taiwan NSTC, including opportunity-specific requirements, aims, review criteria, budgets, broader impacts, forms, and resubmissions. Use for investigator-authored grant development, compliance matrices, and proposal critiques."
relations: "research-experimental-design, specialized-grant-writer"
metadata:
  category: "research"
  display-name: "Research Grant Writing"
  source-file: "research/research-grants.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Supports research proposal preparation and review for NSF, NIH, DOE, DARPA, and Taiwan NSTC, including opportunity-specific requirements, aims, review criteria, budgets, broader impacts, forms, and resubmissions."
---

# Research Grant Writing

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize research-grants --output /tmp/research-grants-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Research grant writing is the process of developing competitive funding proposals for federal agencies and foundations. Master agency-specific requirements, review criteria, narrative structure, budget preparation, and compliance for NSF (National Science Foundation), NIH (National Institutes of Health), DOE (Department of Energy), DARPA (Defense Advanced Research Projects Agency), and Taiwan's NSTC (National Science and Technology Council) submissions.

**Critical Principle: Grants are persuasive documents that must simultaneously demonstrate scientific rigor, innovation, feasibility, and broader impact.** Each agency has distinct priorities, review criteria, formatting requirements, and strategic goals that must be addressed.

## When to Use This Skill

This skill should be used when:
- Writing research proposals for NSF, NIH, DOE, DARPA, or NSTC programs
- Preparing project descriptions, specific aims, or technical narratives
- Developing broader impacts or significance statements
- Creating research timelines and milestone plans
- Preparing budget justifications and personnel allocation plans
- Responding to program solicitations or funding announcements
- Addressing reviewer comments in resubmissions
- Planning multi-institutional collaborative proposals
- Writing preliminary data or feasibility sections
- Preparing biosketches, CVs, or facilities descriptions

## Establish the governing opportunity first

For each task, record agency, opportunity identifier and amendment, activity/project
type, due date/time zone, eligibility, submission stage, application form version,
limits, required attachments, review criteria and source URL/retrieval date. Check
current notices as well as the original solicitation. An archived call, funded award,
or budget announcement does not establish live funding availability. If the official
package is unavailable, provide a bounded drafting review and list unresolved rules.

Build a requirement -> source section -> draft location -> gap matrix before judging
compliance. Templates in `assets/` are illustrative worksheets, not official forms.
Never invent data, citations, investigator records, partner commitments or approvals.
Inspect the final exported files; Markdown text does not establish page compliance.

For NIH, use this skill for requirements, critique, consistency checks and limited
editing of investigator-authored material. [NIH policy](https://grants.nih.gov/grants/policy/nihgps/HTML5/section_2/2.3.7_policies_affecting_applications.htm)
excludes applications or sections substantially developed by AI. Preserve applicant
ownership of substantive science and writing; review or disclosure alone does not
make substantial AI authorship compliant. Apply other agencies' current rules too.

## Visual Enhancement (Optional)

Strong proposals often include 1–3 figures (timelines, workflow diagrams, preliminary data). Figures support review but are not a substitute for clear aims and methods.

**When figures help:**
- Research methodology and workflow diagrams
- Project timeline or Gantt charts
- Conceptual framework or system architecture (technical proposals)
- Experimental design flowcharts
- Broader impacts activity diagrams
- NSTC CM03 research architecture diagrams when they clarify the proposed methods

**How to create figures:**
- **Preferred:** Use the **scientific-schematics** skill (`--doc-type grant`) for AI-generated diagrams from a natural-language description
- **Alternative:** Build figures in your usual tools (matplotlib, Illustrator, PowerPoint, etc.)

Illustrative optional integration (CLI options checked; no paid generation tested in this refresh). Run from the repository root, with `OPENROUTER_API_KEY` set:

```bash
python ${SCIENCE_COMMUNICATION_SCIENTIFIC_SCHEMATICS_DIR}/scripts/generate_schematic.py "project timeline with Year 1-3 milestones" -o figures/timeline.png --doc-type grant
```

**Disclosure:** AI schematic generation sends your prompt to [OpenRouter](https://openrouter.ai/) (a third-party API). Do not include unpublished sensitive details unless that transmission is appropriate for your project.

---

## Agency-Specific Overview

### NSF (National Science Foundation)
**Mission**: Promote the progress of science and advance national health, prosperity, and welfare

**Key Features**:
- Use the [current PAPPG index](https://www.nsf.gov/policies/pappg), effective supplements and solicitation; as reviewed, NSF 24-1 is supplemented by NSF 26-200 and 26-202
- Intellectual Merit + Broader Impacts both receive full consideration; no universal numerical weighting
- 15-page project description limit (most programs; includes Results from Prior NSF Support, max 5 pages)
- Education and societal benefit, with activities aligned to current NSF priorities and the solicitation
- Collaborative research encouraged
- Current SciENcv Common Forms, graduate/postdoc mentoring, and Research.gov DMSP tool requirements
- Merit review process with panel + ad hoc reviewers

### NIH (National Institutes of Health)
**Mission**: Enhance health, lengthen life, and reduce illness and disability

**Key Features**:
- Standard R01: Specific Aims up to 1 page and Research Strategy up to 12; verify the NOFO
- Most RPGs use Importance, Rigor/Feasibility, and Expertise/Resources review factors; required narrative headings remain Significance, Innovation, Approach
- Preliminary evidence normally supports R01 feasibility; follow the mechanism-specific instructions
- Rigor and reproducibility; SciENcv Common Forms and NIH Supplement required under the 2026 implementation
- For eligible applications, modular budgets use **$25,000 increments**, up to **$250,000 in direct costs per budget period**, excluding consortium F&A; verify the NOFO and organization eligibility. See [NIH budget guidance](https://grants.nih.gov/grants/developing_budget.htm).
- NIH permits **one resubmission (A1)** of an unfunded application, within 37 months of the initial application due date when the NOFO permits resubmissions; see [resubmission policy](https://grants.nih.gov/grants-process/submit/submission-policies/resubmission-applications).

### DOE (Department of Energy)
**Mission**: Ensure America's security and prosperity through energy, environmental, and nuclear challenges

**Key Features**:
- Focus on energy, climate, computational science, basic energy sciences
- Cost sharing and partnerships depend on the specific office, NOFO, and award instrument
- Emphasis on national laboratory collaboration
- Strong computational and experimental integration
- Energy innovation and commercialization pathways
- Distinguish SC, ARPA-E and current applied-energy offices; legacy EERE Exchange now identifies CMEI eXCHANGE

### DARPA (Defense Advanced Research Projects Agency)
**Mission**: Make pivotal investments in breakthrough technologies for national security

**Key Features**:
- High-risk, high-reward transformative research
- Focus on "DARPA-hard" problems (what if true, who cares)
- Emphasis on prototypes, demonstrations, and transition paths
- Often requires multiple phases (feasibility, development, demonstration)
- Strong project management and milestone tracking
- Teaming and collaboration often required
- Varies dramatically by program manager and BAA (Broad Agency Announcement)

### NSTC (National Science and Technology Council - Taiwan)
**Mission**: Advance scientific breakthrough, industrial application, and societal impact in Taiwan.

**Key Features**:
- **CM03 Form**: The core technical proposal format.
- **Forms**: Use the current call and division forms for Chinese/English abstracts and CM03.
- **Innovation & Feasibility**: Primary review focus.
- **Preliminary Data**: Highly critical for credibility.
- **Research Architecture Diagram**: Useful where appropriate; not a verified universal requirement.

## Core Components of Research Proposals

Section-by-section guidance for every standard proposal component — specific aims,
significance, innovation, approach, preliminary data, timeline, budget and justification,
biosketch, facilities, data management and sharing, and broader impacts — with structure,
length targets, and worked language, is in
[references/core_components.md](#resource-503968d3b62dee2c).

## Review Criteria, Writing Principles, and Proposal Types

- [references/review_criteria.md](#resource-63278007c26045f2): how NIH, NSF, DOE, and
  DARPA score proposals, and what each criterion actually rewards.
- [references/writing_principles.md](#resource-375cf2e89bf3e0d1): what separates
  funded proposals from competent ones — framing, specificity, reviewer psychology, and
  readability.
- [references/proposal_types_and_resubmission.md](#resource-a8948a08470a93cf):
  the common proposal types and how to handle a resubmission, including responding to
  a summary statement.

## Common Mistakes to Avoid

### Conceptual Mistakes

1. **Failing to Address Review Criteria**: Not explicitly discussing significance, innovation, approach, etc.
2. **Mismatch with Agency Mission**: Proposing research that doesn't align with agency goals
3. **Unclear Significance**: Failing to articulate why the research matters
4. **Insufficient Innovation**: Incremental work presented as transformative
5. **Vague Objectives**: Goals that are not specific or measurable

### Writing Mistakes

1. **Poor Organization**: Lack of clear structure and flow
2. **Excessive Jargon**: Inaccessible to broader review panel
3. **Verbosity**: Unnecessarily complex or wordy writing
4. **Missing Context**: Assuming reviewers know your field deeply
5. **Inconsistent Terminology**: Using different terms for same concept

### Technical Mistakes

1. **Inadequate Methods**: Insufficient detail to judge feasibility
2. **Overly Ambitious**: Too much proposed for timeline/budget
3. **No Preliminary Data**: For mechanisms requiring demonstrated feasibility
4. **Poor Timeline**: Unrealistic or poorly justified schedule
5. **Misaligned Budget**: Budget doesn't support proposed activities

### Formatting Mistakes

1. **Exceeding Page Limits**: Can cause validation failure or return without review
2. **Wrong Font or Margins**: Non-compliant formatting
3. **Missing Required Sections**: Incomplete application
4. **Poor Figure Quality**: Illegible or unprofessional figures
5. **Inconsistent Citations**: Formatting errors in references

### Strategic Mistakes

1. **Wrong Program or Mechanism**: Proposing to inappropriate opportunity
2. **Weak Team**: Insufficient expertise or missing key collaborators
3. **No Broader Impacts**: For NSF, failing to adequately address
4. **Ignoring Program Priorities**: Not aligning with current emphasis areas
5. **Late Submission**: Technical issues or rushed preparation

## Workflow for Grant Development

The following periods are planning suggestions, not agency deadlines. Work backward
from the verified sponsor and earlier institutional deadlines.

### Phase 1: Planning and Preparation (2-6 months before deadline)

**Activities**:
- Identify appropriate funding opportunities
- Review program announcements and requirements
- Consult with program officers (if appropriate)
- Assemble team and confirm collaborations
- Develop preliminary data (if needed)
- Outline research plan and specific aims
- Review successful proposals (if available)

**Outputs**:
- Selected funding opportunity
- Assembled team with defined roles
- Preliminary outline of specific aims
- Gap analysis of needed preliminary data

### Phase 2: Drafting (2-3 months before deadline)

**Activities**:
- Write specific aims or objectives (start here!)
- Develop project description/research strategy
- Create figures and data visualizations
- Draft timeline and milestones
- Prepare preliminary budget
- Write broader impacts or significance sections
- Request letters of support/collaboration

**Outputs**:
- Complete first draft of narrative sections
- Preliminary budget with justification
- Timeline and management plan
- Requested letters from collaborators

### Phase 3: Internal Review (1-2 months before deadline)

**Activities**:
- Circulate draft to co-investigators
- Seek feedback from colleagues and mentors
- Request institutional review (if required)
- Mock review session (if possible)
- Revise based on feedback
- Refine budget and budget justification

**Outputs**:
- Revised draft incorporating feedback
- Refined budget aligned with revised plan
- Identified weaknesses and mitigation strategies

### Phase 4: Finalization (2-4 weeks before deadline)

**Activities**:
- Final revisions to narrative
- Prepare all required forms and documents
- Finalize budget and budget justification
- Compile biosketches, CVs, and current & pending
- Collect letters of support
- Prepare data management plan (if required)
- Write project summary/abstract
- Proofread all materials

**Outputs**:
- Complete, polished proposal
- All required supplementary documents
- Formatted according to agency requirements

### Phase 5: Submission (1 week before deadline)

**Activities**:
- Institutional review and approval
- Have an authorized institutional submitter upload through the opportunity-specific route
- Verify all documents and formatting
- Submit 24-48 hours before deadline
- Confirm agency receipt, validation status and the assembled application
- Receive confirmation and proposal number

**Outputs**:
- Submitted proposal
- Submission confirmation
- Archived copy of all materials

**Planning tip**: Leave time for institutional approvals, validations and corrections. A 48-hour buffer is a target, not an agency grace period or proof that registrations will finish. Public portal access does not verify authenticated submission.

## Integration with Other Skills

This skill works effectively with:
- **Scientific Schematics**: Optional AI-generated grant figures (`--doc-type grant`)
- **Scientific Writing**: For clear, compelling prose
- **Literature Review**: For comprehensive background sections
- **Peer Review**: For self-assessment before submission
- **Research Lookup**: For finding relevant citations and prior work
- **Data Visualization**: For creating effective figures

## Resources

This skill includes comprehensive reference files covering specific aspects of grant writing:

- `references/nsf_guidelines.md`: NSF-specific requirements, formatting, and strategies
- `references/nih_guidelines.md`: NIH mechanisms, review criteria, and submission requirements
- `references/doe_guidelines.md`: DOE programs, emphasis areas, and application procedures
- `references/darpa_guidelines.md`: DARPA BAAs, program offices, and proposal strategies
- `references/broader_impacts.md`: Strategies for compelling broader impacts statements
- `references/specific_aims_guide.md`: Writing effective specific aims pages
- `references/nstc_guidelines.md`: NSTC-specific guidelines and review criteria

Load these references as needed when working on specific aspects of grant writing.

## Templates and Assets

- `assets/nsf_project_summary_template.md`: NSF project summary structure
- `assets/nih_specific_aims_template.md`: NIH specific aims page template
- `assets/budget_justification_template.md`: Budget justification structure

---

**Final Note**: Grant writing is both an art and a science. Success requires not only excellent research ideas but also clear communication, strategic positioning, and meticulous attention to detail. Start early, seek feedback, and remember that even the best researchers face rejection—persistence and revision are key to funding success.


## Runtime notes

### Environment and dependencies

Requires network access to verify current opportunities and agency instructions, or supplied dated official documents for a bounded review. Optional figures via scientific-schematics require OPENROUTER_API_KEY and outbound API access.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Optional cross-skill helpers

Materialize each selected helper separately and set the corresponding variable to its reviewed scratch directory. A relation does not automatically load or execute another skill.

- `SCIENCE_COMMUNICATION_SCIENTIFIC_SCHEMATICS_DIR`: `science-communication-scientific-schematics`.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/budget_justification_template.md`](#resource-cb3922304800e6b5)
- [`assets/nih_specific_aims_template.md`](#resource-991b63a07ec78349)
- [`assets/nsf_project_summary_template.md`](#resource-e9984e88612410e9)
- [`references/README.md`](#resource-21f1a859500dad32)
- [`references/broader_impacts.md`](#resource-bc1d0849a1336ccf)
- [`references/core_components.md`](#resource-503968d3b62dee2c)
- [`references/darpa_guidelines.md`](#resource-a7b31b4bd8a295d3)
- [`references/doe_guidelines.md`](#resource-041f373a1eb0b0fd)
- [`references/nih_guidelines.md`](#resource-8a804212ed42f0d2)
- [`references/nsf_guidelines.md`](#resource-b4ca4f14b0c87a7c)
- [`references/nstc_guidelines.md`](#resource-ac8c6de84d2ff994)
- [`references/proposal_types_and_resubmission.md`](#resource-a8948a08470a93cf)
- [`references/review_criteria.md`](#resource-63278007c26045f2)
- [`references/specific_aims_guide.md`](#resource-b5d1ca1aecc4808c)
- [`references/writing_principles.md`](#resource-375cf2e89bf3e0d1)

<a id="resource-cb3922304800e6b5"></a>

### `assets/budget_justification_template.md`

<!-- embedded-resource: {"path":"assets/budget_justification_template.md","encoding":"utf-8","bytes":7414,"sha256":"a65ce61ac86ff3971f64d735854f8b9b53af93d3c0614e7c391d908c8b28ff45"} -->
````markdown
# Budget justification worksheet

Illustrative worksheet, reviewed 2026-10-01. Replace placeholders with documented
institutional rates, quotes and applicant-approved activities. The examples below are
synthetic arithmetic, not current salaries, market prices, agency caps, commitments,
or an agency-approved form. Use the solicitation's categories and attachment limits.

## Basis and applicable rules

- Agency, opportunity, amendment and form package: [identifier/version]
- Budget periods and currency: [dates/currency]
- Organization and award instrument: [type]
- Direct-cost cap and whether consortium F&A is excluded: [rule/source]
- Salary cap, date and covered personnel: [rule/source]
- Capitalization threshold/useful life: [institution/agency rule]
- F&A rate, base, location, agreement and effective dates: [agreement]
- Subaward amount included in that base: [rule]
- Cost-share fraction and denominator, if required: [rule/source]

NIH modular submissions have separate personnel, consortium and additional narrative
justifications: keep salary/fringe rates in the internal worksheet, not the submitted
modular personnel narrative. See [NIH budget guidance](https://grants.nih.gov/grants/developing_budget.htm).

## Personnel

| Person/role | Task and responsibility | Appointment basis | Person-months | Salary basis | Requested salary |
| --- | --- | --- | --- | --- | --- |
| [PI] | [Aim/task] | [calendar/academic/summer] | [months] | [documented rate] | [amount] |
| [Researcher] | [Aim/task] | [basis] | [months] | [rate] | [amount] |

Explain why the effort is necessary and reconcile it with other commitments. For a
12-month appointment, calendar effort fraction = calendar months / 12. Do not use that
denominator for a nine-month academic salary without the correct appointment conversion.

Synthetic example: $120,000 annual salary × (2.5 / 12) = $25,000 requested salary.
If the applicable annual cap is lower than institutional salary, apply the cap to the
chargeable salary basis while retaining actual effort. Apply allowable fringe using
the approved rate/basis. The salary cap is not a cap on total compensation.

An employee postdoc uses institutional salary and fringe; an NRSA stipend table is
not automatically an employee salary schedule. Graduate salary/stipend, tuition and
fringe must be categorized under the applicable instructions, not hidden in F&A.

## Equipment, supplies, services and travel

For each item document:

- **Need:** [task requiring it; why available facilities are insufficient]
- **Calculation:** [quantity × unit cost, quote/date and currency]
- **Classification:** [equipment, supply, service or other category and rationale]
- **Allocation:** [project share, other users, budget period]

Equipment classification depends on the applicable agency rules and institution's
capitalization policy. Do not assume a universal $5,000 threshold. Separate maintenance
and service contracts when required rather than capitalizing every associated payment.

For travel, specify purpose, travelers, trip/year, destination if known, and the basis
for airfare, lodging, subsistence, registration and local transport. Confirm conference
dates separately. Synthetic annual schedule:

| Item | Calculation | Year 1 | Year 2 | Year 3 |
| --- | --- | --- | --- | --- |
| Research meeting | 3 travelers × $2,500 each, annually | $7,500 | $7,500 | $7,500 |
| Specialist meeting | 1 × $2,200, Years 1 and 3 | $2,200 | $0 | $2,200 |
| Collaboration visit | 1 × $1,800, Year 3 | $0 | $0 | $1,800 |
| Total | | $9,700 | $7,500 | $11,500 |

## Participant support

Describe the training/conference activity, eligible participants, support type and
unit calculation. Do not classify an employee or project worker as a participant just
because the person is a student. Separate research-subject incentives from training
participant support. Apply the agency's approval and F&A treatment to the actual category.
Use selection procedures consistent with the opportunity and current agency policy;
do not copy demographic quotas from a sample justification.

## Data sharing and publication

Estimate repository, curation, preservation, access and dissemination costs separately.
Synthetic example: 2 planned articles × $3,000 estimated fee = $6,000, not $12,000.
Replace the fee with a dated quote if needed. NIH public-access compliance does not
require purchasing gold open access: [NIH's policy](https://grants.nih.gov/policy-and-compliance/policy-topics/public-access)
uses PubMed Central deposit. Do not invent journal acceptance or assume subscription
publishing has no possible charges.

## Subawards and consultants

State the collaborator's approved scope, deliverables, effort, periods and total costs.
Obtain the required independent budget/justification and actual commitment evidence.
Identify consultants' role, days/hours, documented rate and deliverables. Distinguish a
subrecipient performing programmatic work from a vendor selling goods or services.

NIH has no blanket 8% domestic-subaward F&A limit. Foreign collaborations require
checking the [current NIH structure](https://www.grants.nih.gov/policy-and-compliance/policy-topics/subawards)
instead of assuming a nested foreign subaward is permitted. NSF normally prohibits
voluntary committed cost sharing. DOE cost share and lab-funding arrangements depend
on the NOFO and instrument.

## Indirect costs

List each excluded category and why it is excluded under the **applicable agreement**.
MTDC is not simply total direct cost minus equipment or consortium F&A. NIH's 2026
[exception to revised MTDC rules](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-072.html)
means a generic federal $50,000 subaward threshold must not be copied to NIH.

Synthetic example **assuming an agreement using only the first $25,000 of each
subaward in MTDC**, one $100,000 subaward, and a 57% rate:

| Item | Amount |
| --- | ---: |
| Total direct costs (including the full subaward) | $300,000 |
| Equipment excluded | -$50,000 |
| Eligible participant support excluded | -$20,000 |
| Tuition excluded | -$10,000 |
| Subaward portion above $25,000 excluded | -$75,000 |
| MTDC base | $145,000 |
| F&A at 57% | $82,650 |
| Total requested | $382,650 |

If an otherwise identical agreement includes the first $50,000, the base is $170,000,
F&A $96,900 and total $396,900. These are alternative assumptions, not a choice to
maximize recovery. The subaward cap is cumulative for the agreement's specified period,
not automatically reset every year.

## Cost sharing, if required

If the nonfederal share `r` is a fraction of total project cost, calculate:
`nonfederal = federal_request * r / (1 - r)`.
For $800,000 federal and 20% of total, share is $200,000 and total is $1,000,000.
Record sources, dates, valuation, authority and allowable cash/in-kind contributions.
Do not include unapproved commitments or count the same cost in multiple awards.

## Final reconciliation

Check salary effort and appointment units; fringe and F&A bases; line, category, year
and project totals; subaward thresholds across years; caps; and documented rate dates.
Reconcile narrative tasks, personnel, budget tables, partner documents and portal totals.
Delete worksheet instructions and hypothetical examples before preparing the final
agency-specific attachment. Unresolved rates or eligibility remain explicit gaps.

````

<a id="resource-991b63a07ec78349"></a>

### `assets/nih_specific_aims_template.md`

<!-- embedded-resource: {"path":"assets/nih_specific_aims_template.md","encoding":"utf-8","bytes":3118,"sha256":"f960b6410bf6c4a8ebfcb23d069ccdaae5692c38b61d55662ce21a06eaa49696"} -->
````markdown
# NIH Specific Aims worksheet

Reviewed 2026-10-01. The standard NIH Specific Aims attachment is **up to one page**;
verify the [NOFO and page-limit table](https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/page-limits).
This is a planning worksheet for investigator-authored content, not a complete
application or a required paragraph/aim count. NIH permits limited AI assistance,
but applications or sections substantially developed by AI are not eligible under
[its application policy](https://grants.nih.gov/grants/policy/nihgps/HTML5/section_2/2.3.7_policies_affecting_applications.htm).

## Problem, gap and importance

[What consequential scientific problem does the applicant seek to resolve?]
[What do cited studies establish, and what important question remains?]
[Why will resolving that question advance knowledge or health?]

Use verified current statistics only when they help the argument. Do not insert
canned disease-burden numbers or assert that a therapy does not exist without checking.

## Objective, rationale and organizing idea

[Long-term goal, if useful.]
[Specific objective achievable in this application.]
[Investigator's central hypothesis, research question, or development objective.]
[Actual preliminary evidence or published rationale, with limitations and provenance.]

Use placeholders for missing results. Do not turn hypothetical observations into
"our preliminary data" or imply that a named cohort or facility is available.

## Aim [number]: [Action and knowledge/result sought]

[Rationale for the aim.]
[Applicant's proposed design, principal comparison and analysis.]
[What different outcomes would establish.]
[Important dependency and feasible alternative if that dependency fails.]

Repeat only as the scientific scope requires. NIH does not mandate two, three or four
aims. A development or discovery project need not be forced into a causal-hypothesis
format. An aim is more informative when it states what will be learned than when it
merely lists a technique.

## Expected contribution

[Summarize the knowledge or capability the work could deliver.]
[Explain the next scientific step without promising clinical adoption, efficacy or a
future trial that the proposed evidence cannot establish.]

## Review and formatting

Check whether an informed reader can identify the gap, importance, objective, approach
and feasibility. For applicable RPGs, those support NIH's Importance and Rigor/Feasibility
factors; expertise/resources must also be adequate. Keep the substantive science the
applicant's own and verify all citations, data, resources and commitments.

Follow [NIH attachment formatting](https://www.grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/format-attachments):
at least half-inch margins, ordinarily at least 11-point body text, at most six lines
per vertical inch and 15 characters per horizontal inch. Graphic text may be smaller
if legible at actual size. Export and inspect the PDF; this worksheet itself is longer
than a finished aims page and is not evidence of page compliance.

````

<a id="resource-e9984e88612410e9"></a>

### `assets/nsf_project_summary_template.md`

<!-- embedded-resource: {"path":"assets/nsf_project_summary_template.md","encoding":"utf-8","bytes":2571,"sha256":"a8c5c638df67fa54f8bb8ab8c4d92bc9a10c471afcbf73e15b6e173c33d8c788"} -->
````markdown
# NSF Project Summary worksheet

Reviewed 2026-10-01. Use this structure for a standard research proposal under the
[current supplemented PAPPG](https://www.nsf.gov/policies/pappg) unless the solicitation
specifies otherwise. The finished summary is at most one page. This worksheet is not
a completed proposal or an official form.

## Overview

[Applicant supplies the question, specific gap, proposed activities and methods,
main objectives and anticipated contribution. Write for a broad scientific audience;
define technical terms and distinguish predictions from established findings.]

## Intellectual Merit

[What knowledge will this project add? Explain the scientific significance,
new approach, evidence for feasibility, and why the design and team can answer the
question. Replace claims such as "the first" with an evidence-backed comparison.]

## Broader Impacts

[Which concrete societal benefit is plausible, through the research or related
activities? State activities, intended beneficiaries, responsible people/partners,
resources, timing and assessment. Verify partner commitments before describing them.]

Illustrative planning fragment, not a real commitment:
"In Year 1 the team will pilot two data-analysis teaching modules with one partner
course. In Year 2 it will revise them using student feedback and release accessible
materials with a maintenance plan. Reach and learning outcomes will be assessed
against a documented baseline."

Select activities based on the research and actual capacity; there is no mandatory
"five-pillar" formula. Follow [current NSF priorities](https://www.nsf.gov/updates-on-priorities)
and the solicitation when defining participant eligibility. Do not copy protected-
characteristic quotas or preferential-selection language from an older sample.

## Final checks

- Keep Overview, Intellectual Merit and Broader Impacts identifiable and substantive.
- Remove all placeholders, advice and sample text not grounded in the applicant's plan.
- Use at least one-inch margins and at most six lines per vertical inch. PAPPG allows
  Arial (not Narrow), Courier New or Palatino Linotype at 10 points or larger, or
  Times New Roman/Computer Modern at 11 points or larger. Choose legibility over density.
- Export and inspect the actual PDF at 100%; count pages after export, not in Markdown.
- Verify the summary agrees with the description, budget and confirmed partnerships.
- A summary's Broader Impacts section does not replace the separately headed
  Broader Impacts section required within the Project Description.

````

<a id="resource-21f1a859500dad32"></a>

### `references/README.md`

<!-- embedded-resource: {"path":"references/README.md","encoding":"utf-8","bytes":2493,"sha256":"c1dc961d3ea576cd4d06e76a47d1a4236b7e9d77bf90a612302125938db9bc5c"} -->
````markdown
# Research-grants reference map

Reviewed 2026-10-01. This skill supports proposal preparation and review for NSF, NIH,
DOE, DARPA and Taiwan NSTC. It is not a live opportunity database, submission service,
or source of guaranteed eligibility, deadlines or funding odds.

Start with the specific call and effective instructions, then load only the material
needed for the requested component. Preserve applicant authorship and real evidence;
NIH specifically limits substantial AI development of applications and sections.

| Need | Reference |
| --- | --- |
| NSF structure, SciENcv, mentoring, DMSP and CAREER | [nsf_guidelines.md](nsf_guidelines.md) |
| NIH review, forms, dates, budgets and A1 | [nih_guidelines.md](nih_guidelines.md) |
| DOE office/portal, stages, cost share and Common Forms | [doe_guidelines.md](doe_guidelines.md) |
| DARPA solicitation, metrics, volumes and instruments | [darpa_guidelines.md](darpa_guidelines.md) |
| NSTC CM03, division forms and institutional routing | [nstc_guidelines.md](nstc_guidelines.md) |
| Section-by-section scientific narrative | [core_components.md](core_components.md) |
| Review-factor comparison | [review_criteria.md](review_criteria.md) |
| Aims-page writing patterns | [specific_aims_guide.md](specific_aims_guide.md) |
| Broader-impact design and assessment | [broader_impacts.md](broader_impacts.md) |
| Style, evidence, coherence and alternatives | [writing_principles.md](writing_principles.md) |
| Mechanism selection and resubmission | [proposal_types_and_resubmission.md](proposal_types_and_resubmission.md) |

Templates under `assets/` are **illustrative worksheets**, not agency-approved forms:
NSF Project Summary, NIH Specific Aims, and budget justification. Delete instructions
and unverified examples before creating a deliverable. Render the final artifact to
check page limits; Markdown line count cannot establish PDF compliance.

Useful requests include: "extract the requirements from this NOFO," "critique my R01
aims against the review factors," "check effort and F&A calculations," or "map these
reviewer concerns to revisions." Each should produce a traceable requirement matrix,
critique, corrected calculation, or investigator-reviewed edits with unresolved gaps.

The skill's examples, agency names and review date do not establish that any named
program is currently accepting applications. Recheck current calls and notices for
each task, particularly NIH form transitions and NSF's supplemented PAPPG.

````

<a id="resource-bc1d0849a1336ccf"></a>

### `references/broader_impacts.md`

<!-- embedded-resource: {"path":"references/broader_impacts.md","encoding":"utf-8","bytes":24394,"sha256":"de888b798004a3c0174d8dfd99626c8654a9ca53f78e2dcd4d2e242bed9873e1"} -->
````markdown
# Broader Impacts: Strategies and Best Practices

Reviewed 2026-10-01. All sample partnerships, results, numbers and budgets are
hypothetical teaching examples, not commitments or current program availability.
Replace them with verified applicant plans. Follow [current NSF priorities](https://www.nsf.gov/updates-on-priorities)
and the solicitation for participation rules; do not copy preferential-selection
rules or demographic quotas from historical proposals. The separate Broader Impacts
heading remains required in the Project Description even when activities are integrated.

## Overview

**Broader Impacts** are one of two review criteria for NSF proposals, receiving full consideration alongside Intellectual Merit, without a fixed numerical weighting. Despite this, broader impacts are often treated as an afterthought—a critical mistake that costs otherwise strong proposals their funding.

**NSF Definition**: "The potential to benefit society and contribute to the achievement of specific, desired societal outcomes"

**Key Principle**: Broader impacts must be **specific, measurable, and integrated** with your research plan—not vague aspirations tacked onto the end.

## Illustrative broader-impact activity types

These five groupings are drafting aids, not a mandatory NSF taxonomy. Choose a credible benefit, through the research itself or associated activities, and explain resources, timelines and assessment. See [NSF broader-impact guidance](https://www.nsf.gov/funding/learn/broader-impacts).

### 1. Advance Discovery While Promoting Teaching, Training, and Learning

**What This Means**: Integrate research and education to inspire the next generation of scientists and enhance scientific literacy.

**Effective Strategies**:

**Curriculum Development**:
- Create new courses incorporating research findings
- Develop course modules or laboratory exercises
- Design online learning materials (MOOCs, videos, interactive tools)
- Contribute to textbooks or educational resources

*Example*: "We will develop a 10-week computational biology module for undergraduate education, incorporating real datasets from this project. The module will include Jupyter notebooks with guided analysis, video tutorials, and assessment tools. Materials will be piloted at our institution (reaching 50 students annually) and made freely available through CourseSource for national adoption."

**Student Training**:
- Undergraduate research experiences
- Graduate student mentoring
- Postdoctoral training
- High school intern programs
- Research experiences for teachers (RET)

*Example*: "The project will support 3 PhD students and 6 undergraduate researchers over 5 years. Undergraduates will participate through our existing summer research program (10 weeks, $5,000 stipends) and will present findings at the annual undergraduate research symposium and regional conferences."

**Pedagogical Innovation**:
- Problem-based learning modules
- Active learning strategies
- Research-intensive courses
- Service learning projects
- Maker spaces or hands-on workshops

*Example*: "We will transform our introductory physics course (250 students/year) by implementing studio-style physics instruction based on results from this research. The new curriculum will include 3D visualization tools for electromagnetic fields, inquiry-based problem sets, and peer instruction protocols."

**Professional Development**:
- Workshops for faculty or teachers
- Training programs for early-career researchers
- Mentoring programs
- Career development resources

*Example*: "We will host annual 3-day workshops for 25 community college faculty, providing training in genome editing techniques. Participants will receive hands-on experience with CRISPR methods developed in this project, complete teaching modules for their courses, and ongoing support through a virtual learning community."

### 2. Expand Access to Research and Education

**What This Means**: Identify barriers to participation and provide accessible opportunities consistent with the current solicitation. Broad outreach and institutional partnerships do not justify excluding otherwise eligible participants by protected characteristics.

**Effective Strategies**:

**Partnerships with Minority-Serving Institutions**:
- Collaborate with HBCUs (Historically Black Colleges and Universities)
- Partner with HSIs (Hispanic-Serving Institutions)
- Work with TCUs (Tribal Colleges and Universities)
- Engage with community colleges

*Example*: "We will establish formal research partnerships with 4 regional HBCUs (North Carolina A&T, Howard University, Morehouse College, and Spelman College). Each summer, 2 students from partner institutions will participate in 10-week research internships, including stipends ($6,000), housing, travel to field sites, and participation in our weekly research seminar series. A faculty liaison from each partner institution will co-mentor students and facilitate year-round engagement."

**Recruitment and Retention**:
- Targeted recruitment at conferences (SACNAS, ABRCMS, NSBE, SWE)
- Financial support under published, opportunity-compliant eligibility criteria
- Bridge programs for community college transfers
- Retention support (mentoring, peer networks, professional development)

*Example*: "We will advertise summer research opportunities through a broad network of institutions and professional societies, with transparent selection criteria open to all eligible applicants. Participants will receive mentoring from graduate students with similar backgrounds, attend professional development workshops, and join our diversity-in-computing learning community that provides year-round support and networking."

**Culturally Relevant Engagement**:
- Research addressing community-identified needs
- Community-based participatory research
- Engagement with indigenous communities
- Bilingual materials and outreach

*Example*: "In partnership with the Navajo Nation, we will conduct participatory research on water quality in reservation communities. Community members will co-design the research questions, participate in data collection, and contribute indigenous knowledge about local hydrology. Results will be shared through community presentations in both English and Navajo, and will inform tribal water management policies."

**Addressing Systemic Barriers**:
- Flexible schedules for non-traditional students
- Childcare support for participants
- Accessible facilities and materials
- Financial support (stipends, travel, equipment)
- Mentoring networks and affinity groups

*Example*: "To support participation of students from low-income backgrounds, we will provide laptop computers, software licenses, and internet hotspots to all research participants. We will also offer flexible work schedules, remote participation options, and supplemental funding for students with childcare or eldercare responsibilities."

### 3. Enhance Infrastructure for Research and Education

**What This Means**: Build facilities, tools, databases, or networks that enable future research and education across the broader community.

**Effective Strategies**:

**Shared Research Infrastructure**:
- Multi-user instrumentation
- Core facilities
- Field stations or observatories
- Computational resources
- Cyberinfrastructure

*Example*: "We will establish a regional Cryo-Electron Microscopy facility serving 15 institutions in the Southwest. The facility will provide training and access to state-of-the-art imaging capabilities currently unavailable in the region. We will operate a user program with subsidized rates for academic users and offer annual training workshops for 50 researchers."

**Data and Software Resources**:
- Open-access databases
- Software tools and platforms
- Analysis pipelines
- Standardized protocols
- Data repositories

*Example*: "We will develop and maintain EcoDataHub, an open-source platform for ecological time-series analysis. The platform will include automated data cleaning, standardized analysis workflows, interactive visualization tools, and cloud computing integration. Software will be documented, version-controlled on GitHub, and supported through user forums and quarterly webinars. We expect 1,000+ users within 3 years based on community surveys."

**Biological or Physical Resources**:
- Living stock centers (model organisms, cell lines)
- Specimen collections
- Reagent repositories
- Seed banks or tissue collections

*Example*: "We will establish a publicly accessible repository of 500 sequenced bacterial strains isolated from extreme environments. Each strain will include full genome sequence, phenotypic characterization, and growth protocols. Materials will be available through the ATCC with metadata deposited in NCBI BioProject."

**Standards and Protocols**:
- Community standards
- Best practices guides
- Benchmarking datasets
- Quality control metrics
- Interoperability frameworks

*Example*: "Working with 20 international laboratories, we will develop and validate standardized protocols for single-cell RNA sequencing analysis. The resulting guidelines will address batch effects, quality control, normalization methods, and statistical best practices. Protocols will be published in peer-reviewed literature and deposited in protocols.io."

### 4. Broadly Disseminate to Enhance Scientific and Technological Understanding

**What This Means**: Communicate research to broader audiences including the public, K-12 students, policymakers, and stakeholders to enhance scientific literacy and informed decision-making.

**Effective Strategies**:

**K-12 Education Outreach**:
- School visits and science demonstrations
- After-school programs
- Science fairs and competitions
- Teacher professional development
- Classroom resources and lesson plans

*Example*: "We will partner with 10 local middle schools (serving 75% students from low-income families) to deliver hands-on robotics workshops. Each school will receive robot kits, and we will train teachers to lead a 12-week after-school robotics club. Students will apply concepts from this research (sensor fusion, autonomous navigation) to design robots for real-world challenges. The program will reach 200 students annually."

**Public Engagement**:
- Museum partnerships and exhibits
- Science cafés and public lectures
- Science festivals
- Citizen science projects
- Community workshops

*Example*: "We will collaborate with the Museum of Science and Industry to create a permanent interactive exhibit on climate modeling. The exhibit will allow visitors to manipulate climate variables and observe predicted outcomes using simplified versions of our models. We anticipate 500,000 annual visitors. We will also host quarterly 'Climate Science Saturday' public lectures reaching 2,000 community members annually."

**Media and Communications**:
- Blog posts and articles
- Podcasts or videos
- Social media engagement
- Press releases for major findings
- Popular science writing

*Example*: "We will produce a 6-episode podcast series exploring the intersection of artificial intelligence and creativity, featuring interviews with artists, musicians, and computer scientists. Episodes will be freely available on major platforms, with transcripts and educational materials on our website. Based on our existing podcast (15,000 downloads/episode), we expect to reach 100,000+ listeners."

**Policy Engagement**:
- Science policy fellowships
- Congressional briefings
- White papers for decision-makers
- Stakeholder workshops
- Regulatory science contributions

*Example*: "We will organize annual workshops bringing together researchers, water utilities, environmental regulators, and community advocates to discuss implications of our research for drinking water policy. Findings will be synthesized into policy briefs distributed to state and federal agencies. PI will participate in the AAAS Science and Technology Policy Fellowship to engage directly with EPA rulemaking."

**Citizen Science**:
- Community-based data collection
- Participatory research design
- Volunteer monitoring programs
- Crowdsourcing platforms

*Example*: "We will launch a citizen science program enlisting 500 volunteers across the Midwest to monitor pollinator populations using our smartphone app. Participants will receive training materials, identification guides, and regular feedback on their observations. Data will contribute directly to our research while building public understanding of pollinator ecology. Results will be visualized on an interactive public dashboard."

### 5. Benefit Society

**What This Means**: Apply research to address societal needs, improve quality of life, strengthen national security, or enhance economic competitiveness.

**Effective Strategies**:

**Health and Well-Being**:
- Clinical applications
- Public health improvements
- Healthcare accessibility
- Mental health resources
- Environmental health

*Example*: "Our diagnostic tool will reduce costs of malaria diagnosis from $10 to $0.50 per test, enabling deployment in resource-limited settings. We will partner with PATH and Médecins Sans Frontières to conduct field trials in 3 African countries and develop manufacturing partnerships for at-scale production. We project this technology could reach 10 million patients annually within 5 years."

**Economic Development**:
- Technology commercialization
- Job creation
- Industry partnerships
- Workforce development
- Startup formation

*Example*: "We will establish an industry partnership program with 5 regional manufacturing companies to transfer our advanced materials synthesis methods. Through quarterly technical workshops and on-site consultations, we will help companies integrate these processes into production lines, potentially creating 50-100 high-skill jobs over 5 years. Two graduate students will complete internships at partner companies."

**Environmental Sustainability**:
- Climate change mitigation or adaptation
- Conservation and biodiversity
- Pollution reduction
- Sustainable agriculture
- Renewable energy

*Example*: "Our soil carbon sequestration practices will be implemented on 1,000 acres of working farmland in partnership with 15 Iowa farmers. We will provide training, monitoring support, and carbon credit market access. If successful, practices could sequester 100,000 tons of CO2 equivalent annually if adopted across 10% of Midwest cropland, while increasing farmer income by $50-100/acre through carbon credits."

**National and Homeland Security**:
- Defense applications
- Cybersecurity
- Critical infrastructure protection
- Emergency response
- Intelligence capabilities

*Example*: "We will work with the Department of Homeland Security to adapt our threat detection algorithms for transportation security screening. Technology will be piloted at 3 major airports, with the goal of reducing false-positive rates by 40% while maintaining security effectiveness, decreasing passenger wait times and improving screening efficiency."

**Social and Cultural Benefits**:
- Preservation of cultural heritage
- Accessibility and inclusion
- Social justice
- Arts and humanities
- Quality of life improvements

*Example*: "Our 3D scanning and virtual reality platform will be used to digitally preserve 20 culturally significant sites threatened by climate change and development. Virtual reconstructions will be made freely available to descendant communities, schools, and the public through a web-based interface and VR experiences. We will partner with indigenous groups to ensure culturally appropriate representation."

## Best Practices for Broader Impacts

### Be Specific and Concrete

**Vague** ❌:
"This research will train the next generation of scientists."

**Specific** ✅:
"This project will support 3 PhD students, 2 postdocs, and 12 undergraduate researchers over 5 years. Undergraduates will be recruited through our partnership with the Louis Stokes Alliance for Minority Participation, with transparent recruitment and selection procedures consistent with the current opportunity. Students will receive training in advanced microscopy, data analysis, and scientific communication, and will present their research at the annual Emerging Researchers National Conference."

### Include Timelines and Milestones

**Vague** ❌:
"We will develop educational materials."

**Specific** ✅:
"Year 1: Develop draft curriculum modules and pilot with 50 students
Year 2: Revise based on assessment data and expand to 150 students across 3 institutions
Years 3-5: National dissemination through CourseSource, workshops at 2 professional conferences, and online repository. Target: Adoption by 20 institutions reaching 1,000 students annually by Year 5."

### Measure and Assess Impact

**Include**:
- Quantitative metrics (number of participants, downloads, users)
- Qualitative assessment (surveys, interviews, focus groups)
- Learning outcomes or behavioral changes
- Longitudinal tracking
- Comparison to baseline or control groups

**Example**:
"We will assess program effectiveness through: (1) Pre/post surveys measuring science self-efficacy using validated instruments, (2) Tracking participant persistence in STEM majors through institutional records, (3) Focus groups with participants and teachers, (4) Analysis of student work products. We expect to see a 30% increase in science self-efficacy scores and 90% retention in STEM majors among participants compared to 65% institutional baseline."

### Leverage Existing Infrastructure

**Don't reinvent the wheel**—build on existing programs and partnerships:
- Institutional programs (REU sites, AGEP, LSAMP, etc.)
- Community partnerships already established
- Shared facilities or resources
- Professional societies and organizations

**Example**:
"We will integrate with our institution's existing NSF REU site in Materials Science, adding 2 additional positions focused on our research area. This leverages established recruitment pipelines with 15 partner institutions, professional development programming, and assessment infrastructure while expanding opportunities for undergraduate researchers."

### Demonstrate Institutional Commitment

**Show that broader impacts will continue beyond grant period**:
- Available institutional resources, described without voluntary committed cost sharing
- Integration into ongoing programs
- Sustainability plan
- Letters of commitment from partners

**Example**:
"The proposed outreach activities will use the university’s established STEM education facilities and the access arrangements documented in the permitted collaboration letters. The proposal budget covers the stated activities." Do not quantify voluntary committed cost sharing or add endorsement letters where NSF prohibits them.

### Align with Research Plan

**Integration examples**:
- Students work on research questions from the proposal
- Educational materials use data generated by the research
- Outreach communicates research findings
- Community needs inform research questions

**Poor Integration** ❌:
Research on quantum computing + Unrelated marine biology outreach for middle schoolers

**Good Integration** ✅:
Research on quantum computing + Develop quantum computing curriculum modules + Summer program where students program quantum simulators + Public lectures on quantum technologies

## Common Broader Impacts Mistakes

### Mistake 1: Generic and Vague Statements

❌ "This project will train graduate students and postdocs."
❌ "Results will be broadly disseminated through publications and conferences."
❌ "We will engage in outreach activities."

These statements need enough detail to show the intended benefit and feasibility; training and dissemination can contribute to broader impacts.

### Mistake 2: No Plan or Timeline

❌ "We hope to develop educational materials that could be used nationally."

✅ "Year 1: Develop and pilot 5 teaching modules. Year 2: Assess effectiveness and refine. Year 3: Publish in Journal of Chemical Education. Years 4-5: Disseminate through workshops at 3 national conferences and online repository. Target: Adoption by 30 institutions by Year 5."

### Mistake 3: No Assessment

❌ "We will run a summer camp for underrepresented students."

✅ "We will run a 4-week summer camp for 30 eligible students selected using published criteria. We will assess impact through pre/post content knowledge tests, science identity surveys, and tracking of STEM course enrollment. We expect 80% of participants to enroll in advanced science courses the following year."

### Mistake 4: Unrealistic Scope

❌ "We will establish a national network of 100 schools, develop a comprehensive K-12 curriculum, create a museum exhibit, launch a nationwide citizen science program, and commercialize our technology" (with no budget or personnel allocated).

Be realistic about what you can accomplish with the resources and time available.

### Mistake 5: Poor Integration

❌ Research on plant genomics + Unrelated robotics outreach

✅ Research on plant genomics + Develop plant biology curriculum + Engage community gardens in phenotyping citizen science

### Mistake 6: Treating as Afterthought

❌ Half-page generic statement at end of proposal with no budget allocation

✅ Integrated throughout proposal, dedicated personnel (0.5 month PI time, 10% grad student, summer coordinator), allocated budget ($15K/year), detailed plan, and assessment strategy

### Mistake 7: No Track Record

If proposing extensive broader impacts activities but have no history of such work, reviewers will be skeptical.

✅ Show preliminary efforts, leverage existing programs, include collaborators with relevant expertise, cite successful prior broader impacts work

## Budgeting for Broader Impacts

**NSF expects resources allocated to broader impacts activities.**

**Typical Budget Items**:
- **Personnel**: Program coordinator, graduate students, undergraduate assistants
- **Participant support**: Eligible participant stipends, travel and housing; employees and students performing the research are not participants merely because they receive support
- **Materials and supplies**: Educational materials, outreach equipment, workshop supplies
- **Travel**: Conference presentations of broader impacts work, site visits to partners
- **Subawards**: Payments to partnering institutions or organizations
- **Evaluation**: External evaluator for assessment

**Example Budget**:
- Summer program coordinator (2 months/year): $15,000/year
- Undergraduate stipends (10 students × $5,000): $50,000/year
- Materials and supplies for workshops: $5,000/year
- Travel for recruitment and partner meetings: $3,000/year
- External evaluator: $8,000/year
- **Direct-cost subtotal: $81,000/year (16.2% of a $500K direct-cost budget)**; add applicable fringe/F&A, and classify student roles before choosing budget categories

## Resources for Broader Impacts

### NSF Resources
- **NSF Broader Impacts Website**: https://www.nsf.gov/funding/learn/broader-impacts
- **Applicable requirements**: https://www.nsf.gov/policies/pappg
- **Broader Impacts Toolkit**: Many universities provide institutional resources

### Assessment Tools
- **Assessment instruments**: Select validated instruments suited to the population and intended outcome; check permissions and current documentation
- **STELAR Network**: Resources for informal STEM education
- **Evaluation frameworks**: Logic models, theory of change

### Partner Organizations
- **SACNAS**: Society for Advancement of Chicanos/Hispanics and Native Americans in Science
- **ABRCMS**: Annual Biomedical Research Conference for Minority Students
- **NSBE, SWE, AISES**: Professional societies for underrepresented groups
- **Science museums and centers**: Partner for public engagement
- **School districts and community organizations**: For K-12 outreach

---

**Key Takeaway**: Effective broader impacts are specific, measurable, assessed, integrated with the research plan, and demonstrate institutional commitment. They should be planned with the same rigor as the research itself, with dedicated resources, timelines, milestones, and evaluation strategies. Generic statements about "training students" or "disseminating results" are insufficient—NSF expects concrete plans that demonstrably benefit society.

````

<a id="resource-503968d3b62dee2c"></a>

### `references/core_components.md`

<!-- embedded-resource: {"path":"references/core_components.md","encoding":"utf-8","bytes":16469,"sha256":"73b5915fa8fb905949233d3e2cdc118525ac9b448cb0fb05407ee3d7ecf44cdb"} -->
````markdown
# Core Components of Research Proposals

Every standard proposal section in detail: purpose, expected structure, length, and
worked language. Agency-specific variations are noted inline; see the per-agency guides
for dated official sources and opportunity-specific formatting rules.

Reviewed 2026-10-01. All example language and suggested allocations are illustrative,
not agency requirements or evidence of actual results, access, or commitments. Use the
active call and its effective instructions; preserve investigator authorship, especially
NIH restrictions on substantial AI development. For NIH and NSF, consult the agency
references for current Common Forms, data-sharing and form-transition rules.

## Core Components of Research Proposals

### 1. Executive Summary / Project Summary / Abstract

Every proposal needs a concise overview that communicates the essential elements of the research to both technical reviewers and program officers.

**Purpose**: Provide a standalone summary that captures the research vision, significance, and approach

**Length**: 
- NSF: Up to 1 page (Project Summary with separate Overview, Intellectual Merit, Broader Impacts)
- NIH: Normally up to 30 lines (Project Summary/Abstract)
- DOE and DARPA: Use the solicitation's component-specific limit

**Essential Elements**:
- Clear statement of the problem or research question
- Why this problem matters (significance, urgency, impact)
- Novel approach or innovation
- Expected outcomes and deliverables
- Qualifications of the team
- Broader impacts or translational pathway

**Writing Strategy**:
- Open with a compelling hook that establishes importance
- Use accessible language (avoid jargon in opening sentences)
- State specific, measurable objectives
- Convey enthusiasm and confidence
- Ensure every sentence adds value (no filler)
- End with transformative vision or impact statement

**Common Mistakes to Avoid**:
- Being too technical or detailed (save for project description)
- Failing to articulate "why now" or "why this team"
- Vague objectives or outcomes
- Neglecting broader impacts or significance
- Generic statements that could apply to any proposal

### 2. Project Description / Research Strategy

The core technical narrative that presents the research plan in detail.

**Structure Varies by Agency:**

**NSF Project Description** (normally up to 15 pages):
- Introduction and background
- Research objectives and questions
- Preliminary results (if applicable)
- Research plan and methodology
- Timeline and milestones
- Broader impacts under its own required heading; may also be integrated elsewhere
- Prior NSF support (if applicable)

**NIH Research Strategy** (normally up to 12 pages for R01):
- Significance (why the problem matters)
- Innovation (what's novel and transformative)
- Approach (detailed research plan)
  - Preliminary data
  - Research design and methods
  - Expected outcomes
  - Potential problems and alternative approaches

**DOE Project Narrative** (varies):
- Background and significance
- Technical approach and innovation
- Qualifications and experience
- Facilities and resources
- Project management and timeline

**DARPA Technical Volume** (varies):
- Technical challenge and innovation
- Approach and methodology
- Schedule and milestones
- Deliverables and metrics
- Team qualifications
- Risk assessment and mitigation

For detailed agency-specific guidance, refer to:
- `references/nsf_guidelines.md`
- `references/nih_guidelines.md`
- `references/doe_guidelines.md`
- `references/darpa_guidelines.md`
- `references/nstc_guidelines.md`

### 3. Specific Aims (NIH) or Objectives (NSF/DOE/DARPA)

Clear, testable goals that structure the research plan.

**NIH Specific Aims Page** (normally up to 1 page):
- Opening paragraph: Gap in knowledge and significance
- Long-term goal and immediate objectives
- Central hypothesis or research question
- A small set of feasible aims; no universal required aim count or sub-aim structure
- Expected outcomes and impact
- Payoff paragraph: Why this matters

**Structure for Each Aim:**
- Aim statement (1-2 sentences, starts with action verb)
- Rationale (why this aim, preliminary data support)
- Working hypothesis (testable prediction)
- Approach summary (brief methods overview)
- Expected outcomes and interpretation

**Writing Strategy**:
- Make aims independent but complementary
- Ensure each aim is achievable within timeline and budget
- Provide enough detail to judge feasibility
- Include contingency plans or alternative approaches
- Use parallel structure across aims
- Clearly state what will be learned from each aim

For detailed guidance, refer to `references/specific_aims_guide.md`.

### 4. Broader Impacts (NSF) / Significance (NIH)

Articulate the societal, educational, or translational value of the research.

**NSF Broader Impacts** (both criteria receive full consideration; no fixed numerical weighting):

NSF explicitly evaluates broader impacts. These are illustrative activity groupings,
not an official five-category checklist. Follow current NSF priorities and opportunity
requirements, including participant eligibility. Possible approaches include:
1. **Advancing discovery and understanding while promoting teaching, training, and learning**
   - Integration of research and education
   - Training of students and postdocs
   - Curriculum development
   - Educational materials and resources

2. **Expanding access to research and education**
   - Recruitment and retention strategies
   - Partnerships with minority-serving institutions
   - Outreach to underrepresented communities
   - Mentoring programs

3. **Enhancing infrastructure for research and education**
   - Shared facilities or instrumentation
   - Cyberinfrastructure and data resources
   - Community-wide tools or databases
   - Open-source software or methods

4. **Broad dissemination to enhance scientific and technological understanding**
   - Public outreach and science communication
   - K-12 educational programs
   - Museum exhibits or media engagement
   - Policy briefs or stakeholder engagement

5. **Benefits to society**
   - Economic impact or commercialization
   - Health, environment, or national security benefits
   - Informed decision-making
   - Workforce development

**Writing Strategy for NSF Broader Impacts**:
- Be specific with concrete activities, not vague statements
- Provide timeline and milestones for broader impacts activities
- Explain how impacts will be measured and assessed
- Connect to institutional resources and existing programs
- Show commitment through preliminary efforts or partnerships
- Integrate with research plan (not tacked on)

**NIH Significance**:
- Addresses important problem or critical barrier to progress
- Improves scientific knowledge, technical capability, or clinical practice
- Potential to lead to better outcomes, interventions, or understanding
- Rigor of prior research in the field
- Alignment with NIH mission and institute priorities

For detailed guidance, refer to `references/broader_impacts.md`.

### 5. Innovation and Transformative Potential

Articulate what is novel, creative, and paradigm-shifting about the research.

**Innovation Elements to Highlight**:
- **Conceptual Innovation**: New frameworks, models, or theories
- **Methodological Innovation**: Novel techniques, approaches, or technologies
- **Integrative Innovation**: Combining disciplines or approaches in new ways
- **Translational Innovation**: New pathways from discovery to application
- **Scale Innovation**: Unprecedented scope or resolution

**Writing Strategy**:
- Clearly state what is innovative (don't assume it's obvious)
- Explain why current approaches are insufficient
- Describe how your innovation overcomes limitations
- Provide evidence that innovation is feasible (preliminary data, proof-of-concept)
- Distinguish incremental from transformative advances
- Balance innovation with feasibility (not too risky)

**Common Mistakes**:
- Claiming novelty without demonstrating knowledge of prior work
- Confusing "new to me" with "new to the field"
- Over-promising without supporting evidence
- Being too incremental (minor variation on existing work)
- Being too speculative (no path to success)

### 6. Research Approach and Methods

Detailed description of how the research will be conducted.

**Essential Components**:
- Overall research design and framework
- Detailed methods for each aim/objective
- Sample sizes, statistical power, and analysis plans
- Timeline and sequence of activities
- Data collection, management, and analysis
- Quality control and validation approaches
- Potential problems and alternative strategies
- Rigor and reproducibility measures

**Writing Strategy**:
- Provide enough detail for reproducibility and feasibility assessment
- Use subheadings and figures to improve organization
- Justify choice of methods and approaches
- Address potential limitations proactively
- Include preliminary data demonstrating feasibility
- Show that you've thought through the research process
- Balance detail with readability; use supplementary material only where expressly permitted, never to evade page limits

**For Experimental Research**:
- Describe experimental design (controls, replicates, blinding)
- Specify materials, reagents, and equipment
- Detail data collection protocols
- Explain statistical analysis plans
- Address rigor and reproducibility

**For Computational Research**:
- Describe algorithms, models, and software
- Specify datasets and validation approaches
- Explain computational resources required
- Address code availability and documentation
- Describe benchmarking and performance metrics

**For Clinical or Translational Research**:
- Describe study population and recruitment
- Detail intervention or treatment protocols
- Explain outcome measures and assessments
- Address regulatory approvals (IRB, IND, IDE)
- Describe clinical trial design and monitoring


### 7. Preliminary Data and Feasibility

Demonstrate that the research is achievable and the team is capable.

**Purpose**:
- Prove that the proposed approach can work
- Show that the team has necessary expertise
- Demonstrate access to required resources
- Reduce perceived risk for reviewers
- Provide foundation for proposed work

**What to Include**:
- Pilot studies or proof-of-concept results
- Method development or optimization
- Access to unique resources (samples, data, collaborators)
- Relevant publications from your team
- Preliminary models or simulations
- Feasibility assessments or power calculations

**NIH Requirements**:
- Preliminary studies normally support R01 feasibility; follow the current instructions and NOFO
- Standard R21 guidance does not require preliminary data; verify the chosen NOFO
- New investigators may have less preliminary data
- Preliminary data should directly support proposed aims

**NSF Approach**:
- Preliminary data less commonly required than NIH
- May be important for high-risk or novel approaches
- Can strengthen proposal for competitive programs

**Writing Strategy**:
- Present most compelling data that supports your approach
- Clearly connect preliminary data to proposed aims
- Acknowledge limitations and how proposed work will address them
- Use figures and data visualizations effectively
- Avoid over-interpreting or overstating preliminary findings
- Show trajectory of your research program

### 8. Timeline, Milestones, and Management Plan

Demonstrate that the project is well-planned and achievable within the proposed timeframe.

**Essential Elements**:
- Phased timeline with clear milestones
- Logical sequence and dependencies
- Realistic timeframes for each activity
- Decision points and go/no-go criteria
- Risk mitigation strategies
- Resource allocation across time
- Coordination plan for multi-institutional teams

**Presentation Formats**:
- Gantt charts showing overlapping activities
- Year-by-year breakdown of activities
- Quarterly milestones and deliverables
- Table of aims/tasks with timeline and personnel

**Writing Strategy**:
- Be realistic about what can be accomplished
- Build in time for unexpected delays or setbacks
- Show that timeline aligns with budget and personnel
- Demonstrate understanding of regulatory timelines (IRB, IACUC)
- Include time for dissemination and broader impacts
- Address how progress will be monitored and assessed

**DARPA Emphasis**:
- Particularly important for DARPA proposals
- Clear technical milestones with measurable metrics
- Deliverables and reporting at the intervals specified in the solicitation
- Phase-based structure with exit criteria
- Demonstration and transition planning


### 9. Team Qualifications and Collaboration

Demonstrate that the team has the expertise, experience, and resources to succeed.

**Essential Elements**:
- PI qualifications and relevant expertise
- Co-I and collaborator roles and contributions
- Track record in the research area
- Complementary expertise across team
- Institutional support and resources
- Prior collaboration history (if applicable)
- Mentoring and training plan (for students/postdocs)

**Writing Strategy**:
- Highlight most relevant publications and accomplishments
- Clearly define roles and responsibilities
- Show that team composition is necessary (not just convenient)
- Demonstrate successful prior collaborations
- Address how team will be managed and coordinated
- Explain institutional commitment and support

**Biosketches / CVs**:
- Follow agency-specific formats (NSF, NIH, DOE, DARPA differ)
- Highlight most relevant publications and accomplishments
- Put synergistic activities and collaboration disclosures in the required separate form/section, not automatically inside a biosketch
- Show trajectory and productivity
- Address any career gaps or interruptions

**Letters of Collaboration**:
- Specific commitments and contributions
- Demonstrates genuine partnership
- Includes resource sharing or access agreements
- Use the required agency wording, scope and signature rules; NSF collaboration letters do not endorse the project, and NIH has an announced FORMS-J transition


### 10. Budget and Budget Justification

Develop realistic budgets that align with the proposed work and agency guidelines.

**Budget Categories** (typical):
- **Personnel**: Salary and fringe for PI, co-Is, postdocs, students, staff
- **Equipment**: Apply the effective agency definition and institutional capitalization threshold
- **Travel**: Conferences, collaborations, fieldwork
- **Materials and Supplies**: Consumables, reagents, software
- **Other Direct Costs**: Publication costs, participant incentives, consulting
- **Indirect Costs (F&A)**: Institutional overhead (rates vary)
- **Subawards**: Costs for collaborating institutions

**Agency-Specific Considerations**:

**NSF**:
- Full budget justification required
- Voluntary committed cost sharing is prohibited; include mandatory sharing only when required
- Normal two-month salary policy across all NSF grants for each senior/key person; anticipated excess needs justification/approval
- Graduate student support encouraged

**NIH**:
- Modular budgets for eligible applications requesting at most $250K direct costs per budget period, excluding consortium F&A
- Detailed budgets when above that threshold or required by the NOFO, applicant type or mechanism
- Salary cap and current fiscal policy: see the dated source trail in `nih_guidelines.md`; use the institutional salary basis and allowable effort
- No universal one-month PI effort cap; reconcile effort, appointment and other commitments

**DOE**:
- Cost sharing and exceptions depend on the NOFO and award instrument
- Budget periods and task breakdown as required by the NOFO
- Institutional commitment letters when required by the NOFO
- National laboratory funding route and budget as permitted by the NOFO and lab

**DARPA**:
- Budgets by phase and task when requested
- Supporting cost data as required by the solicitation and instrument
- Award instrument determines applicable cost and supporting-document requirements
- Travel budget for program meetings

**Budget Justification Writing**:
- Justify each line item in terms of the research plan
- Explain effort percentages for personnel
- Describe specific equipment and why necessary
- Justify travel (conferences, collaborations)
- Explain consultant roles and rates
- Show how budget aligns with timeline

````

<a id="resource-a7b31b4bd8a295d3"></a>

### `references/darpa_guidelines.md`

<!-- embedded-resource: {"path":"references/darpa_guidelines.md","encoding":"utf-8","bytes":7145,"sha256":"f7bc5c2d0b461275599a157a074a90b71169415ebdeea3417549952b09598fc6"} -->
````markdown
# DARPA proposal guidance

Reviewed 2026-10-01. DARPA funds high-risk research with national-security value,
including **basic and applied research**. Do not exclude fundamental work simply
because it is basic science: the [BAA guidance](https://www.darpa.mil/research/opportunities/baa)
explicitly covers both. The solicitation's technical scope and award instrument decide fit.

## Find and identify the opportunity

Start from [DARPA research opportunities](https://www.darpa.mil/work-with-us/opportunities)
and the official [SAM.gov](https://sam.gov/) record. Retrieve the solicitation,
amendments, attachments, Q&A and any proposer-day material. Record identifier,
revision, status, submission stages, deadline/time zone, authorized contact,
eligibility, award instrument, and submission channel. A program webpage or RFI is
not an open solicitation; a special notice requesting information is not an award offer.

The technical offices include BTO, DSO, IPTO, MXO, STO and TTO.
[In May 2026](https://www.darpa.mil/news/2026/what-is-in-name-darpa-reflecting-enduring-mission-future-focus),
I2O became **Information Processing Techniques Office (IPTO)** and MTO became
**Multi X Office (MXO)**. Older active records may retain earlier labels. Follow the
opportunity identifier and current amendments rather than rejecting them by name.

Program-specific BAAs define objectives; office-wide opportunities can solicit ideas
outside named programs. Some current opportunities use an Innovative Solutions
Opening or another mechanism, so do not force every application into an old BAA template.

## Establish fit before building the proposal

Use the [Heilmeier Catechism](https://www.darpa.mil/about/heilmeier-catechism) to organize
the investigator's reasoning. In your own words, answer:

1. What concrete result is sought?
2. What is the present baseline and limiting barrier?
3. What new idea makes progress plausible?
4. Who needs the result and what would it enable?
5. What are the main uncertainties and risks?
6. What resources and cost are needed?
7. What schedule is realistic?
8. What interim and final evidence will establish success?

Set demanding, justified metrics. Neither a 10x improvement nor a 50% failure
probability is a universal DARPA eligibility rule. Distinguish goals from preliminary
measurements; give baselines, test conditions and evaluation methods.

Program-manager discussion and proposer days can clarify fit when the solicitation
allows them. They are not universal mandatory prerequisites. Observe the designated
Q&A/contact channel and deadlines; do not contact evaluators outside that process.
Draft outreach for the user when asked, but do not send it without authorization.

## Map the required volumes

Use the actual attachment templates and volume/page limits. The following is an
outline to adapt, not a claim that every DARPA proposal has 20-40 pages or three phases.

| Element | Required substance |
| --- | --- |
| Summary/goals | Problem, measurable result, novelty, relevance and proposed effort. |
| Technical approach | Tasks, scientific rationale, preliminary evidence, assumptions, validation and alternatives. |
| Work statement | Deliverable work, task boundaries, responsible organizations and dependencies. |
| Milestones | Testable acceptance measures, dates, go/no-go decisions and resource consequences. |
| Team/resources | Relevant expertise and documented availability of facilities/data/materials. |
| Management | Coordination, risk tracking, reporting, decision authority and interfaces. |
| Transition | Intended user, operational constraints, remaining development and credible partner engagement. |
| Cost volume | Costs by required period/task/phase, basis of estimate, rates, subrecipient support and justifications. |

If phases are prescribed, show technical entry/exit criteria and avoid assuming later
options are guaranteed. If a government test team will evaluate outcomes, budget and
schedule the interfaces, test articles, documentation, and data handoffs. Do not claim
a transition commitment without evidence from the proposed partner.

## Budget and award instrument

DARPA can use procurement contracts, grants, cooperative agreements, and other
transactions. Select the allowed instrument and follow its cost, eligibility,
certification, data-rights and reporting provisions. Do not assume university status
guarantees a grant or that an other transaction automatically removes all conditions.

For each cost: connect the item to work, state quantity/rate/effort, identify the source
of the estimate, and reconcile totals across volumes. Separate fee/profit where
permitted; do not add it to assistance awards by analogy to contracts. Use authorized
institutional rates and properly obtained subcontract/subaward estimates. Cost realism
is not simply choosing the lowest request.

For SBIR/STTR, use the current topic and program instructions for small-business
eligibility, principal investigator employment, phase budgets, duration, and available
submission rounds. No historical Phase I/II amounts in this skill establish a current
cap. Young Faculty Award eligibility, award amounts and Director's Fellowship options
are solicitation-specific; a Director's Fellowship is not a generic independent call.

## Review and submission

Copy evaluation factors and their order/weight from the solicitation. Technical merit,
mission relevance and cost realism commonly matter, but there is no agency-wide
five-factor equal-weight rubric. Separate evaluation factors from selection/portfolio
considerations and availability of funds.

Use the exact submission portal or other channel authorized in the solicitation.
SAM.gov hosts notices; its listing alone does not mean uploading a proposal there is
the required route. Check registrations, institutional authority, file type/size,
volume separation, markings, signatures and deadline time zone. Public browsing does
not verify authenticated upload, receipt or acceptance. No submission API contract is
provided here.

Keep proprietary data and any controlled information in the authorized handling path.
For unclassified academic work, verify publication, intellectual-property and data
rights against the actual instrument and terms with the institution. Never place
restricted proposal content into an external image or language-model service merely
because a diagram would help.

## Final scientific checks

- The proposed advance is distinguished from existing results and competitors.
- Every quantitative metric has a baseline, measurement method and success criterion.
- A technically unsuccessful result still has a defined interpretation or fallback.
- Tasks, milestones, costs and team roles agree across volumes.
- Transition claims identify evidence, assumptions, and work remaining after the award.
- Reporting frequency, reviews and deliverables follow the solicitation/award rather
  than invented universal monthly or quarterly requirements.
- The institution has approved the assembled package and an authorized person
  confirms successful receipt; a draft or upload alone is not submission.

````

<a id="resource-041f373a1eb0b0fd"></a>

### `references/doe_guidelines.md`

<!-- embedded-resource: {"path":"references/doe_guidelines.md","encoding":"utf-8","bytes":7713,"sha256":"79e4afebf7fb71dabfc661144913d0d6af9583072e52b8405a67f2932b5ac5d7"} -->
````markdown
# DOE proposal guidance

Reviewed 2026-10-01. DOE does not have one proposal format, review weighting, cost-share
rate, deadline, or submission portal. Start from the current office's NOFO and all
amendments. Distinguish a funding opportunity from an award announcement, RFI, user
facility allocation, procurement, or internal national-laboratory competition.

## Select the program and route

| Route | What to establish before drafting |
| --- | --- |
| Office of Science (SC) | Scientific topic fit, program contact, pre-application/LOI requirements, full-application route, and review criteria. |
| ARPA-E | Transformative energy objective, concept-paper/full-application stages, measurable targets, cost share and technology-to-market plan. |
| Applied-energy office | Current sponsoring office, topical scope, project stage, deployment/industry requirements and the exact Exchange portal. |
| National lab/user facility | Whether this is a financial-assistance application, lab work authorization, or separate facility-access proposal. |

Use [SC funding listings](https://science.osti.gov/grants/FOAs/Open) and the
[closed-call archive](https://science.osti.gov/grants/FOAs/Closed) to distinguish status.
The FY2026 Early Career Research Program is a dated competition, not a permanently
open $750,000 award. Copy eligibility and budget from the relevant year's notice.

DOE announced [CMEI program realignment in January 2026](https://www.energy.gov/cmei/articles/energy-department-announces-realignment-critical-minerals-and-energy-innovation).
Old EERE/FECM office lists should not determine current application routing. The legacy
`eere-exchange.energy.gov` domain currently identifies **CMEI eXCHANGE**. Use the
sponsoring office and portal in the actual NOFO; historical EERE names may still occur
in authorizing documents and opportunity records.

### Portal contracts

- [Grants.gov](https://www.grants.gov/) hosts federal opportunities and application
  packages. Match the exact opportunity and package; check amendments and status.
- [PAMS](https://pamspublic.science.energy.gov/) is SC's management system. Do not send
  an ordinary SC full application there merely because pre-applications use PAMS.
- A verified **historical example**, [DE-FOA-0003600 Amendment 000001](https://science.osti.gov/bes/-/media/grants/pdf/foas/2026/DE-FOA-0003600-000001.pdf),
  sends pre-applications/LOIs to PAMS and full applications to Grants.gov, not FedConnect.
  This illustrates the distinction; it does not establish current availability.
- [ARPA-E eXCHANGE](https://arpa-e-foa.energy.gov/) is the application portal;
  **OPEN is a program**, not the name of a submission system.
- [CMEI eXCHANGE](https://eere-exchange.energy.gov/) carries opportunity-specific
  application instructions. Do not assume its stage or deadline matches ARPA-E.

These are authenticated user workflows, not documented REST endpoints in this skill.
Public listing checks do not validate account access, institutional roles, uploads,
or successful submission. Establish SAM/UEI, Grants.gov and any agency account/role
requirements early; do not promise immediate registration or transmit credentials.

## Build a compliance matrix

Record each requirement with its NOFO section: eligibility, topic, LOI/concept paper,
encouragement versus invitation, application components, page limits, fonts, file
formats, budget ceiling, period, cost share, review factors, contacts, and deadline
with time zone. Concept-paper feedback is not universally an invitation prerequisite;
the NOFO determines whether an applicant may proceed after discouragement.

For a narrative outline, allocate space only after checking the actual limit:

1. **Problem and objectives:** quantify the scientific or technical barrier and why
   the selected program should support the work.
2. **Innovation and evidence:** compare to defensible baselines; separate observed
   results from proposed targets and explain key uncertainties.
3. **Technical plan:** map tasks to methods, resources, dependencies, risks,
   alternatives, outputs and measurable success criteria.
4. **Impact:** for basic science, state the knowledge gain; for technology programs,
   state the performance/cost basis and credible path to users or markets.
5. **Team and execution:** name roles, facilities, access agreements, milestones and
   management responsibilities; a national-lab affiliation is not evidence of access.

Use a work breakdown structure when requested. Match task identifiers across the
narrative, schedule and budget. A TRL starting/target level is appropriate when the
NOFO uses TRLs; do not impose fixed TRL ranges on every SC or ARPA-E proposal.

## Personnel forms and sharing

For opportunities published on/after January 1, 2026, covered individuals generate
DOE Common Forms through SciENcv under [DOE's Common Forms guidance](https://www.energy.gov/ia/common-forms-sciencv).
Use the agency's current biosketch and Current and Pending (Other) Support instructions,
certifications and disclosures. An old NSF-style CV is not a safe substitute. Older
opportunities and specific programs can have transitional/additional instructions.

Follow the NOFO's data-management/public-access requirements. Plan for repositories,
formats, metadata, preservation, access restrictions, and costs; do not treat a data
plan as optional merely because an old example omitted it. Check human/animal research,
research security, foreign participation, and other applicable requirements using the
opportunity and [SC policy guidance](https://science.osti.gov/grants/Policy-and-Guidance).

## Budget and cost share

- Justify personnel effort/rates, equipment, supplies, travel, subcontract/subaward
  roles, and the applicable indirect-cost rate/base. Match the award instrument.
- Copy the required share and exceptions from the NOFO. There is no general
  "20% university/50% industry" ARPA-E rule. Team composition, work allocation,
  recipient type and award instrument may change the required share. A dated
  [MAGNITO FAQ](https://arpa-e.energy.gov/sites/default/files/2025-11/DE-FOA-0003590%20MAGNITO%20FOA%20FAQ%20-%204f.pdf)
  illustrates why reductions must be evaluated for the whole project team.
- If share is `r` of **total project cost**, nonfederal share is
  `federal_request * r / (1 - r)`, not `federal_request * r`. Synthetic example:
  $800,000 federal at 20% total-project share needs $200,000 nonfederal support.
- Identify the source, valuation, authority, timing and evidence for each permitted
  contribution. Do not count the same expense twice or assume another federal award
  qualifies. For basic SC research, cost share is often not required; confirm the call.
- Lab participation may use separate work authorizations or other arrangements.
  Confirm the allowable funding route with the lab and NOFO rather than assuming a
  university-to-lab subcontract. Facility time normally has its own access process.

## Review and submission

SC reviews scientific/technical merit, method, personnel/facilities and budget under
its governing guidance; mission/program relevance and other selection factors also
matter. Copy the actual order or weights from the NOFO. Do not invent percentages
or transplant one ARPA-E program's rubric to another.

Before submission, reconcile all versions and cost-share letters, complete required
institutional review, inspect the generated application, and record accepted receipt
and tracking identifiers. A selection for negotiation is not an issued award. Public
listings, historical success rates, or informal program feedback cannot establish
fundability, authorization to spend, or a guaranteed award date.

````

<a id="resource-8a804212ed42f0d2"></a>

### `references/nih_guidelines.md`

<!-- embedded-resource: {"path":"references/nih_guidelines.md","encoding":"utf-8","bytes":13591,"sha256":"ff3f8dda0a2f77743401b44caff6c4f94471fb0348e2d4abf4f7b86e8874f285"} -->
````markdown
# NIH application guidance

Reviewed 2026-10-01. Start from a specific active NOFO, its amendments, related NIH
Guide notices, due date, activity code, and application form package. Since October
2025, [Grants.gov is the official source of NIH funding opportunities](https://www.grants.nih.gov/funding/explore-nih-opportunities);
the NIH Guide continues to carry policy notices. An old Guide NOFO or a RePORTER award
is not proof of current availability or eligibility.

## Appropriate assistance and applicant ownership

[NIH policy](https://grants.nih.gov/grants/policy/nihgps/HTML5/section_2/2.3.7_policies_affecting_applications.htm)
permits limited AI assistance but will not consider applications, or sections,
substantially developed by AI to be applicants' original ideas. Use this skill to
extract requirements, critique investigator-authored material, check consistency and
calculations, and suggest limited edits. Keep the scientific ideas, interpretation,
and substantive application development with the applicant; human review alone does
not erase the policy. Never invent preliminary findings, citations, collaborators,
patient access, credentials, or commitments. The same policy section limits an
individual PD/PI or MPI to six covered applications per council calendar year, with
specified activity-code exclusions; verify how the limit applies before planning
multiple submissions.

## Review framework

For most research project grants with due dates on/after January 25, 2025, use the
[simplified review framework](https://www.grants.nih.gov/policy-and-compliance/policy-topics/peer-review/simplifying-review/framework):

| Factor | Applicant's evidence | Assessment |
| --- | --- | --- |
| Importance of the Research | Important gap and contribution; significance and innovation | 1-9 |
| Rigor and Feasibility | Design, analysis, sample-size justification, bias control, alternatives, timeline | 1-9 |
| Expertise and Resources | Project-specific capabilities, facilities, access and missing expertise | Sufficiency, not a separate numeric score |

All three affect overall impact. This is not a weighted average. Additional review
criteria, including applicable human-subject and animal protections, may affect
impact despite lacking standalone scores; budget appropriateness is a different
review consideration. Check Section V of the NOFO: fellowships, K awards, small
business, and complex multi-project mechanisms need their own review instructions.
The research narrative still uses Significance, Innovation, and Approach where the
application instructions require them; do not rename these to the review factors.

[NOT-OD-26-114](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-114.html)
continues modified practices for the January 2027 Advisory Council: most meetings
discuss 30-35% of applications; a middle category is competitive but not discussed.
Such applications can still be considered for funding. Summary statements are
simplified. Do not promise that half will be discussed or classify an application as
unfundable solely because it was not discussed. Overall impact scores for discussed
applications normally run 10-90; do not map a score to an agency-wide funding chance.

## Narrative and attachments

Use the [current page-limit table](https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/page-limits)
and the NOFO. For standard R01 applications, Specific Aims is **up to one page** and
Research Strategy up to 12; for standard R03/R21 the strategy is generally six. The
Project Summary/Abstract is generally at most 30 lines, and Project Narrative at most
three sentences. These are maxima, not required exact lengths or interchangeable
components. Check exceptions rather than shrinking type to fit.

An aims page should connect the gap, objective, investigator's hypothesis or research
question, achievable aims, expected knowledge, and impact. Two or three aims may work
well, but NIH has no universal required number. Avoid making all later aims depend on
one uncertain result; state alternatives. See [specific_aims_guide.md](specific_aims_guide.md)
for illustrative writing patterns, not a ready-to-submit application.

For the research strategy:

1. **Significance:** identify the important barrier and what resolving it changes.
   Cite the strengths and limitations of prior evidence, not just disease burden.
2. **Innovation:** explain the actual conceptual or technical advance. Do not claim
   that all worthwhile NIH research must be revolutionary.
3. **Approach:** connect each aim to design, subjects/models, controls, randomization
   and blinding where appropriate, sample-size rationale, analysis, quality controls,
   plausible outcomes, pitfalls, alternatives, resources, and a realistic timeline.
   Separate observed preliminary results from predictions. Do not present a power
   calculation as meaningful without its effect-size/variance assumptions.

Follow [attachment requirements](https://www.grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/format-attachments):
PDF; ordinarily at least 11-point body text, no more than 15 characters per horizontal
inch or six lines per vertical inch, and at least half-inch margins. Smaller graphic
text may be acceptable if legible at 100%. Check searchable text, embedded fonts,
filenames and file limits in the actual package. Do not put overflow narrative in
appendices or hyperlinks. Preserve SciENcv-generated certification in its PDF instead
of printing or altering it to imitate a manually formatted attachment.

## Common Forms, disclosures, and data sharing

For application due dates and relevant JIT/RPPR/prior-approval submissions on/after
January 25, 2026, NIH requires Common Forms; enforcement began May 8, 2026.
Use [SciENcv for the Biographical Sketch Common Form and NIH Supplement](https://www.grants.nih.gov/grants-process/write-application/forms-directory/biographical-sketch-common-form)
and the Current and Pending (Other) Support Common Form. There is no downloadable
blank substitute for the SciENcv biosketch. Each investigator must review and certify
accurate records, supply the required ORCID linkage to eRA Commons, and follow the
current field limits. Do not reuse the retired five-page Word biosketch format.
Other Support includes applicable external support and in-kind resources; reconcile
scientific, budgetary, and commitment overlap with the actual instructions.

For data-generating activities covered by the DMS policy, use the updated structured
plan format required for competing applications from May 25, 2026 under
[NOT-OD-26-046](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-046.html).
[NOT-OD-26-100](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-100.html)
explains JIT/RPPR transitions and, effective October 1, 2026, reporting plan changes in
RPPR C.5.c rather than obtaining DMS-plan prior approval. Check applicability and
format for the mechanism; do not substitute a generic NSF plan. Cost data management,
curation and sharing explicitly, with justified access restrictions.

## Mechanism selection

- **R01:** individual research project; not limited to established investigators.
  Preliminary studies normally support feasibility; the instructions and NOFO determine
  requirements. There is no universal $250,000 minimum or maximum award budget.
- **R21:** exploratory/developmental; the [activity-code guidance](https://www.grants.nih.gov/funding/activity-codes/r21)
  describes up to $275,000 direct costs across two years, no more than $200,000 in one
  year, and no required preliminary data. It is not renewable; that is different from
  a categorical ban on no-cost extensions. Check participating ICs and the NOFO.
- **R03:** small-scope research; use the active NOFO for budget, period and eligibility.
- **R15:** distinguish AREA and REAP eligibility; institutional research funding and
  student populations matter, not simply a label of "undergraduate institution."
- **K and fellowship awards:** check degree, citizenship/residency, career stage,
  protected effort, mentor/reference requirements, and IC-specific salary/research
  allowances. A K award is not a research-project grant with an extra training paragraph.
- **U/P/R35 and other codes:** use mechanism-specific scope and instructions. R35 is
  not synonymous with the NIGMS MIRA program across NIH.

[NOT-OD-26-098](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-098.html)
announces K-program changes for due dates on/after **October 12, 2027**, including
consolidated codes, DMS-plan changes and clinical-trial restrictions. Do not apply
those future rules to an October 2026 application merely because the notice exists.

## Budget

Select the budget form using the NOFO and organization eligibility. For eligible
applications, [modular budgets](https://grants.nih.gov/grants/developing_budget.htm)
request $25,000 modules, up to $250,000 direct costs per budget period **excluding
consortium F&A**. Foreign institutions and SBIR/STTR do not use the modular format.
Build a detailed internal estimate even when only a modular narrative is submitted.
Modular personnel justification states names, roles and person-months, not salary or
fringe rates. Explain variation in modules; there is no generic $125,000/25% rule.

The FY2026 Executive Level II cap is $228,000 effective January 1, 2026, as corrected by
[NOT-OD-26-038](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-038.html).
The September 28 [continuing-resolution notice](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-131.html)
continues FY2026 fiscal policies through December 11, 2026. Recheck for later awards.
Use actual institutional salary, appointment basis and effort; the cap is not a salary
recommendation. There is no general one-month PI effort limit. An NRSA stipend is not
an employee postdoctoral salary scale.

Use the applicable negotiated F&A rate and base. **NIH does not impose a blanket 8%
F&A rate on domestic subawards.** Do not apply the revised federal $50,000 MTDC
subaward threshold automatically: [NOT-OD-26-072](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-072.html)
rescinded NIH implementation of revised MTDC/de-minimis provisions. Verify the
applicable $25,000 treatment, agreement, and current fiscal instructions with the
institution. Equipment classification also uses the current NIH form instructions
and the institution's lower capitalization threshold where applicable.

Foreign collaborations no longer use ordinary nested foreign subawards for new
applications. Consult the [current subaward policy](https://www.grants.nih.gov/policy-and-compliance/policy-topics/subawards)
and [PF5 instructions](https://grants.nih.gov/funding/activity-codes/pf5) for eligible
linked domestic/foreign award routes. Do not infer eligibility from a legacy budget
webpage's mention of an 8% foreign consortium rate.

## Submission and deadlines

Use the NOFO's Key Dates and current
[standard-date table](https://www.grants.nih.gov/grants-process/submit/submission-policies/standard-due-dates).
For example, standard *new R01* dates are February/June/October 5; R01 A1 dates differ.
NIH no longer uses dedicated AIDS deadlines after the 2026 transition. Dates are
normally 5 p.m. applicant-organization local time; check weekends, federal holidays,
late-submission rules and any emergency notices. Do not infer eligibility for late or
continuous submission from old service history.

ASSIST, Grants.gov Workspace, and supported institutional system-to-system software
are preparation/submission options. ASSIST routes through Grants.gov; eRA Commons is
used to track receipt, errors and the assembled application, not an alternative
public submission API. Confirm UEI/SAM, Grants.gov, organization/PI Commons accounts,
affiliation and authorized signing roles well in advance. Do not assume registration
will finish within a fixed number of days. Review validation errors and the assembled
application within the applicable viewing/correction window.

[NOT-OD-26-094](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-094.html)
announces replacement of letters of support with short letters of collaboration at
**FORMS-J implementation in FY2027**. It is not a blanket instruction to relabel
FORMS-I attachments now. Confirm the implementation date and assigned form package;
when effective, the notice limits each collaboration letter to 100 words and removes
endorsements. Career/training commitments and confidential reference letters have
distinct instructions.

## Resubmission and feedback

NIH permits one A1 within 37 months of the initial application due date when the NOFO
accepts resubmissions. Follow the [resubmission policy](https://grants.nih.gov/grants-process/submit/submission-policies/resubmission-applications),
including waiting for the summary statement and restrictions on overlapping review.
A subsequent new A0 is not an unrestricted right to simultaneous duplicate submission.

For a standard research A1, use an introduction of up to one page responding to major
criticisms, then implement the changes throughout the application. Use exact final
section/page references and explain disagreements with evidence. Do not mark changes
by bolding, brackets, shading or track changes solely to identify revisions. Recheck
limits for other application types. Decide what to revise from reviewer concerns and
program fit, not invented score bands or historical payline predictions.

````

<a id="resource-b4ca4f14b0c87a7c"></a>

### `references/nsf_guidelines.md`

<!-- embedded-resource: {"path":"references/nsf_guidelines.md","encoding":"utf-8","bytes":7963,"sha256":"78fe17b0e5798767e6ff9074f28d6b8d154dbe256b9d36dcbdaa78fbd6b73f24"} -->
````markdown
# NSF proposal guidance

Reviewed 2026-10-01. Use the solicitation, amendments, and effective policy notices
before the base PAPPG. The [current PAPPG index](https://www.nsf.gov/policies/pappg)
still identifies NSF 24-1; draft replacement guidance is not an effective rule.
[Supplement 1](https://www.nsf.gov/policies/document/pappg24-1-supplement-1)
and [Supplement 2](https://www.nsf.gov/policies/document/pappg24-1-supplement-2)
modify it. Record which rules apply to the proposal and prospective award.

## Start from the opportunity

Record its NSF number, revision, due date and time zone, eligible organizations and
investigators, proposal type, budget, duration, and required documents. Use
[funding search](https://www.nsf.gov/funding/opportunities) for current opportunities;
a funded award or an archived solicitation does not establish an open call.
Use current directorate and program names from the opportunity, not an old org chart.

## Review and narrative

[Intellectual Merit and Broader Impacts](https://www.nsf.gov/policies/pappg/24-1/ch-3-proposal-processing-review)
are both required and receive full consideration. NSF does not prescribe a universal
50/50 numerical weighting. Include any additional solicitation criteria.

For intellectual merit, explain the question, existing evidence, specific gap,
new contribution, design, analysis, uncertainty, alternatives, and available expertise.
For broader impacts, connect an achievable benefit to activities, resources, owners,
and assessment. Research itself can deliver broader impacts; outreach is not mandatory
for every project. See [broader_impacts.md](broader_impacts.md) for drafting examples.

## Application package

Under [PAPPG Chapter II](https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation),
standard research proposals generally use the following package. Special proposal
classes and solicitations can differ; construct the actual checklist from those rules.

| Component | Check |
| --- | --- |
| Project Summary | Up to one page; identify Overview, Intellectual Merit, and Broader Impacts separately. |
| Project Description | Normally up to 15 pages. Include a separate **Broader Impacts** heading on its own line, even if impacts also appear elsewhere. |
| Prior NSF support | When applicable, include Results from Prior NSF Support within the description, up to five pages; check the current-award and preceding-five-year triggers for each PI/co-PI, and separately identify intellectual merit and broader impacts. |
| References | Complete identifiable citations; no narrative overflow. |
| Budget and justification | Match the narrative, person-months, and subawards; normally five pages of justification per proposing organization. |
| Facilities/resources | Describe available resources without quantifying voluntary committed cost sharing. |
| Senior/key documents | Certified SciENcv biosketch and Current and Pending (Other) Support, COA information, and separate Synergistic Activities document. |
| Mentoring | One-page plan when supporting graduate students or postdoctoral scholars, including supported people at subrecipients and collaborative organizations. |

The NSF Common Form biosketch has no overall page limit; individual fields/products
have limits. Synergistic Activities is a separate one-page document with up to five
examples, not a section in an old three-page biosketch. Use the current SciENcv export
and required certification; do not manufacture a lookalike or edit a certified PDF.
Check current research-security training and disclosure certifications under
Supplement 1 and the submission system.

### Data management and sharing

Supplement 2 specifies the **Research.gov DMSP tool**, released April 27, 2026.
The earlier two-page PDF-upload workflow applies to proposals submitted before that
date. Prepare the plan using the current tool and NSF-unit guidance. Address data,
repositories, timing, access, reuse, preservation, and justified restrictions. One
unified plan covers a simultaneously submitted collaboration and subawards. Under
the supplemented policy, data supporting publications are shared at publication
unless an exception is justified. Confirm the award's applicable public-access terms.

### Formatting

For ordinary uploaded proposal text, Chapter II permits Arial (not Arial Narrow),
Courier New, or Palatino Linotype at 10 points or larger; Times New Roman or Computer
Modern at 11 points or larger. Use margins of at least one inch, at most six lines per
vertical inch, and no larger than US letter paper. Smaller text is permitted for
specified equations/figures/tables/captions but must remain legible. Check exported
PDFs at actual size. Follow Research.gov pagination instructions and auto-checks.

## Budget decisions

- NSF's normal two-month salary policy applies per senior/key person **across all NSF
  grants**, not just summer salary on one proposal. Explain anticipated excess in
  the budget justification and obtain the required approval through the award.
- Do not offer voluntary committed cost sharing to improve competitiveness. Include
  mandatory sharing only when the solicitation requires it.
- Use the organization's applicable negotiated indirect-cost rate and base, current
  award terms, and governing cost rules. Equipment thresholds and subaward portions
  included in MTDC are not safely inferred from the unamended 2024 text; Chapter II
  states that 2 CFR takes precedence where inconsistent. Have sponsored research
  confirm the effective capitalization policy and rate agreement.
- Separate employees doing project work from eligible participants in a training
  activity; not every student payment is participant support. Classify tuition,
  fringe, and indirect-cost exclusions explicitly.

## Special proposal types

[CAREER NSF 22-586](https://www.nsf.gov/funding/opportunities/career-faculty-early-career-development-program/nsf22-586/solicitation)
requires an eligible untenured assistant professor or equivalent with at least a
50% tenure-track/equivalent appointment and no prior CAREER award, among other
conditions. There is **no general six-years-since-PhD rule**. Check the three-competition
limit, one proposal per competition, no co-PIs, departmental letter, five-year plan,
and directorate-specific minimum award amount. A minimum is not a budget ceiling.
Read the current deadline from the program listing rather than inferring it from July.

PAPPG RAPID and EAGER are special procedures requiring prior program-officer
consultation/authorization and their specified concept outlines. Check the current
PAPPG for limits (RAPID normally $200,000/one year; EAGER $300,000/two years, both including indirect costs), review
exceptions, and proposal-specific instructions. Do not treat them as ordinary open
calls or a guarantee of no external review.

Collaborations may use a single proposal with subawards or separately submitted,
linked proposals. Follow the selected method's shared-document and lead-organization
instructions rather than uploading duplicate near-identical narratives everywhere.

## Submission and revision

Use the opportunity's permitted route, normally Research.gov or the supported
Grants.gov route. FastLane is not the current proposal-submission workflow. Confirm
institutional registrations, PI affiliation, and AOR submission authority early.
Deadline times are normally 5 p.m. submitting organization's local time; the
solicitation and applicable exceptions control. Inspect the assembled application and
agency receipt/validation status; a local upload is not submission confirmation.

NSF generally treats a revised, previously declined proposal as a new proposal, with
no NIH-style A1 introduction. Address the reviews in the scientific plan, check any
program resubmission restrictions, and use permitted program-officer feedback.
Reviews and historical funding statistics do not guarantee a future award or timeline.

````

<a id="resource-ac8c6de84d2ff994"></a>

### `references/nstc_guidelines.md`

<!-- embedded-resource: {"path":"references/nstc_guidelines.md","encoding":"utf-8","bytes":7660,"sha256":"852b3bdcd990a17b9164680b4bf344f0800e551d4126310531f7c1d2be7f6c35"} -->
````markdown
# Taiwan NSTC proposal guidance

Reviewed 2026-10-01. NSTC (國家科學及技術委員會, formerly MOST) requirements depend on
the call, division, project type and year. Start with the
[research-project area](https://www.nstc.gov.tw/folksonomy/list/3555dc27-f75a-491d-b9b2-ab66c156801f?l=ch)
and the applicable call in the [solicitation directory](https://www.nstc.gov.tw/folksonomy/rfpList).
The date convention matters: ROC year 115 is 2026 and 116 is 2027. Never turn an old
114年度 deadline or August start date into a current application schedule.

## Establish the applicable rules

1. Record call title, version/date, responsible division, project type, research field,
   eligibility, application period and institutional deadline.
2. Retrieve the current [common forms](https://www.nstc.gov.tw/folksonomy/list/6c0b309f-518b-4613-a142-44af89109251?l=ch),
   division-specific forms and special-call attachments. Record the downloaded filename
   and revision so another reader can reproduce the requirements.
3. Read the [research-project operating rules, revised April 10, 2026](https://www.nstc.gov.tw/folksonomy/detail/2572b81b-2188-4fc5-af55-c2efac89c610).
   Eligibility of the institution and PI, concurrent-project limits and special
   program conditions need explicit checks; this guide is not an eligibility decision.
4. Have the institution reconcile call instructions with general rules. Do not use a
   colleague's past successful proposal as the controlling form specification.

## CM03 and associated forms

CM03 is the research-content narrative. Abstracts and project information may belong
in separate forms such as CM02; do not treat all application fields as CM03 sections.
Use the exact current form headings and instructions. The
[Humanities division](https://www.nstc.gov.tw/folksonomy/list/dea8c5cc-acd5-46d0-8dcb-15cfd8072e5d?l=ch)
and [Engineering division](https://www.nstc.gov.tw/folksonomy/list/49ec3266-51af-4527-be73-fe5e10d0cf13?l=ch)
publish separate materials. This skill does not assert a universal table of page
limits, fonts, abstract lengths or keyword counts across divisions.

Before writing, extract these exact constraints from the selected package:

| Constraint | Record |
| --- | --- |
| Narrative | Required sections, language, page size, font, spacing and page maximum. |
| Counted material | Whether references, figures, tables and attachments count toward limits. |
| Abstracts | Chinese/English fields and their own character/word limits. |
| Research period | Single/multi-year plan, each year's work and continuation requirements. |
| Other forms | PI record, achievements, budget, ethics, collaboration and any special attachments. |
| Upload | Permitted format, size, filename and system validation requirements. |

A research-architecture diagram can clarify methods and dependencies, but is not a
verified universal mandatory CM03 element. Community LaTeX/Overleaf classes are not
NSTC-issued forms or proof of compliance. If one is used, compare the final output to
the actual call template and visually check pagination and Chinese font rendering.
No community template installation or compiled example is validated by this skill.

## Narrative development

Adapt these writing prompts to the official headings; they are drafting advice.

**Background and objectives (背景及目的)**
- Define the problem, its importance, the precise knowledge gap and research question.
- Critically compare relevant domestic and international work, including foundational
  evidence as well as recent literature. Cite prior work and supervised theses accurately.
- Explain what is new, why it is plausible, and how it advances the selected field.
- For continuing work, distinguish completed results from new proposed activities.

**Methods, steps and schedule (研究方法、進行步驟及執行進度)**
- Connect each objective to a design, method, dataset/model, analysis and validation.
- State assumptions, scientific uncertainties, feasible alternatives and decision points.
- Explain required equipment/access and each year’s deliverable work.
- Justify international collaboration or travel when requested in the application.

**Expected work and outcomes (預期完成之工作項目及成果)**
- Separate outputs (datasets, methods, papers, trained personnel) from longer-term
  outcomes (uptake, policy or clinical benefit).
- Give achievable metrics and a measurement plan. A promised paper count, journal rank,
  licensing income or adoption target is not evidence it will happen.
- Tie resources, personnel and timing to the proposed deliverables.

A useful consistency chain is: problem -> objective -> methods -> work packages ->
validation -> outputs. If one link is absent, revise the research plan before polishing
language. Do not force a commercialization story onto basic research unless the call
requires it. No universal passing score, second-project cutoff or success percentage
is established here; use the program's published review rules and actual feedback.

## Budget and ethics

Under the April 2026 operating rules, research equipment means a directly relevant
item costing **at least NT$10,000** with useful life **at least two years**. Use current
institutional procurement and quotation requirements; NT$200,000 is not a universal
price-comparison trigger established by this guide. Distinguish research personnel,
consumables/other operating expenses, equipment, travel and management costs using
the actual forms.

The rules permit specified **research investigator fees (研究主持費)** for eligible
funded projects. Do not equate these with ordinary salary, prohibit all PI payments,
or assume multiple concurrent fees are allowed. Check the relevant project type,
current rate, exclusions and institutional administration. Justify travel with actual
purpose, itinerary and permitted rates rather than a canned NT$70,000-100,000 amount.

The rules require first-time PIs and the specified first-time participating researchers
to complete at least six hours of academic-ethics training within the three years
before institutional submission and provide evidence to the institution. For newly
hired first-time participating researchers after the project starts, check the
three-month-from-hire requirement. Preserve the distinction between applicant and
institutional certification responsibilities.

Do not invent data, achievements, partner commitments, ethics approval or equipment
access. The [NSTC academic-ethics rules](https://law.nstc.gov.tw/LawContent.aspx?id=FL044283)
cover fabrication, falsification, plagiarism and inappropriate ghostwriting. Keep the
investigator responsible for the substantive research plan and satisfy the institution's
current authorship and AI-assistance rules.

## Submission and final checks

Use the Academic Research Service Network (學術研發服務網) linked from NSTC. The PI
prepares the application and sends it to the institution; the institution reviews and
forwards it with required certifications. A PI's completed online draft does not prove
NSTC receipt. Leave time for institutional review and confirm its earlier deadline,
which can differ from the national deadline.

Check that the selected call, year, division and research-field codes match the
proposal; all required forms are included; budgets reconcile; cited evidence is real;
Chinese and English summaries agree; and the exported files satisfy the actual limits.
Save the submitted package and receipt only after authorized institutional submission.
No authenticated portal, credentials, upload, or API workflow was tested in this refresh.

````

<a id="resource-a8948a08470a93cf"></a>

### `references/proposal_types_and_resubmission.md`

<!-- embedded-resource: {"path":"references/proposal_types_and_resubmission.md","encoding":"utf-8","bytes":3252,"sha256":"267d3c8688407620c3cf633a0b4e18730c4d65b5380531796d1e8b4a4da9db1f"} -->
````markdown
# Proposal types and resubmission

Reviewed 2026-10-01. A mechanism name is a starting point for finding the right call,
not sufficient evidence of current availability, applicant eligibility or a budget cap.

## Mechanism selection

- **NSF:** ordinary research, CAREER, RAPID, EAGER and collaborative proposals have
  different rules. No universal $500,000 ceiling applies to standard research.
  CAREER award minima are not maxima; it has no general six-year post-PhD cutoff.
  RAPID/EAGER require their specified advance consultation and proposal procedure.
- **NIH:** distinguish new, renewal, resubmission and revision applications as well
  as activity code. R01 has no universal $250,000 budget floor; R21 commonly permits
  $275,000 over two years with no more than $200,000 in one year. R15 includes distinct
  AREA/REAP eligibility. R35 is not exclusively MIRA. F awards and mentored K awards
  need training/career and reference instructions, not only a research narrative.
- **DOE:** distinguish SC basic research, ARPA-E technology development, applied-office
  competitions and lab/facility access. Cost share, period and award instrument are
  opportunity-specific.
- **DARPA:** inspect the BAA/other solicitation and program or office scope. Do not
  present a Young Faculty Award option or Director's Fellowship as an always-open,
  generic grant. Verify stage and submission eligibility in the current notice.
- **NSTC:** identify year, division, project type, institutional/PI eligibility and
  project-count rules before adapting CM03 or other forms.

## NIH A1

Follow [NIH resubmission policy](https://grants.nih.gov/grants-process/submit/submission-policies/resubmission-applications)
and the active NOFO: one A1 within 37 months of the initial application due date, after
the summary statement is available, when resubmissions are accepted. A later A0 still
has to satisfy submission, overlap and application-limit policies.

For a standard research A1 introduction of up to one page:

1. Summarize the central concerns accurately and courteously.
2. Explain what the investigators changed, with actual new evidence where relevant.
3. Give correct final section/page references.
4. Explain a reasoned disagreement when necessary without claiming reviewers were biased.

Implement changes in methods, aims, budget, timeline and resources, not only the
introduction. Do not use change-marking typography or tracked changes to flag revisions
in the final narrative. Check the introduction limit for other application types.

Create a private revision matrix: reviewer concern -> scientific consequence ->
response/evidence -> location -> unresolved question. Decide whether to resubmit from
scientific merit and program fit, not invented score bands or historic success rates.

## NSF and other agencies

NSF generally treats revised declined proposals as new submissions, without a standard
NIH-style response introduction. Revise substantively, respect program restrictions,
and obtain permitted program feedback. Other agencies may require a new call, restrict
resubmission, or allow an appeal only on specified grounds. Read those rules before
preparing a response; no general right to resubmit or obtain an award is implied.

````

<a id="resource-63278007c26045f2"></a>

### `references/review_criteria.md`

<!-- embedded-resource: {"path":"references/review_criteria.md","encoding":"utf-8","bytes":2858,"sha256":"e6d6b9822ee6cb744eff39a79a7502c3ce6668c76ae49a5f652793421e81a458"} -->
````markdown
# Review criteria by agency

Reviewed 2026-10-01. Extract the actual opportunity's rubric before critiquing a
proposal. Do not average unrelated factors, invent weights or infer fundability from
a generic score. Use a table linking each criterion to the applicant's evidence,
remaining weakness and proposed revision.

## NSF

[Intellectual Merit and Broader Impacts](https://www.nsf.gov/policies/pappg/24-1/ch-3-proposal-processing-review)
both receive full consideration; this is not a fixed 50/50 arithmetic weighting.
Assess knowledge advancement, originality, design, team/resources, societal benefit
and assessment, together with any additional solicitation criteria. Broader impacts
can arise through the research itself. See [nsf_guidelines.md](nsf_guidelines.md).

## NIH

For applicable RPG due dates on/after January 25, 2025, the
[simplified framework](https://www.grants.nih.gov/policy-and-compliance/policy-topics/peer-review/simplifying-review/framework)
uses Importance of the Research (significance/innovation) and Rigor and Feasibility
(approach), each scored 1-9, plus Expertise and Resources assessed for sufficiency.
All inform overall impact. Check the mechanism: not every NIH application uses this
framework. Research Strategy headings remain those required in the application guide.

Additional review criteria can influence impact despite having no separate score;
these differ from considerations such as budget that do not determine scientific merit.
Match protections, inclusion, clinical-trial timeline and other checks to the NOFO.
Current modified review practices can leave competitive applications undiscussed;
see [nih_guidelines.md](nih_guidelines.md). Do not convert a score or percentile to
predicted funding odds or use old paylines as present policy.

## DOE

Use the NOFO's scientific/technical merit, method, personnel/facilities, budget,
mission relevance, programmatic selection factors and any defined weighting/order.
Do not apply an ARPA-E impact rubric to an SC basic-science application. Distinguish
concept-paper assessment from full-application review; see [doe_guidelines.md](doe_guidelines.md).

## DARPA

Use the solicitation's actual evaluation factors and award instrument. Technical
merit, national-security relevance and cost realism commonly matter, but their exact
role is solicitation-specific. Test goals against baselines, credible measurements,
risks, milestones and transition evidence. See [darpa_guidelines.md](darpa_guidelines.md).

## Taiwan NSTC

Use the division/program's published criteria and current application forms.
Innovation, feasibility, investigator capability and contribution are useful drafting
questions, not a universal numeric rubric or passing-score threshold. Differentiate
project outputs from claimed societal outcomes; see [nstc_guidelines.md](nstc_guidelines.md).

````

<a id="resource-b5d1ca1aecc4808c"></a>

### `references/specific_aims_guide.md`

<!-- embedded-resource: {"path":"references/specific_aims_guide.md","encoding":"utf-8","bytes":21099,"sha256":"f0bb4f76ceac2db418cdc556869cab16d9bccbc2ad0568894fd5a086a6e796a2"} -->
````markdown
# NIH Specific Aims Page: The Complete Guide

Reviewed 2026-10-01. This is writing advice, not an official template. All sample
research, preliminary results, statistics, sample sizes and resources below are
hypothetical, unvalidated teaching examples. Replace them with investigator-provided
evidence and current primary citations; do not submit them as real findings. Follow
[NIH application policy](https://grants.nih.gov/grants/policy/nihgps/HTML5/section_2/2.3.7_policies_affecting_applications.htm)
on limited AI assistance and applicant ownership. Read `nih_guidelines.md` for current
review/form requirements before using these patterns.

## Overview

The **Specific Aims page** gives reviewers a compact map of the question, planned work and contribution. Make it understandable on its own while ensuring the full research strategy supports every claim.

**Length**: Up to 1 page for standard applications; verify the NOFO
**Margins**: At least 0.5 inches (all sides)
**Font**: At least 11-point body text; graphic text follows the attachment-rule exception
**Line spacing**: At most six lines per vertical inch; at most 15 characters per horizontal inch. See [NIH attachment rules](https://www.grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/format-attachments).

**Purpose**: 
- Communicate your research vision clearly and compellingly
- Establish significance and innovation
- Demonstrate feasibility
- Show that you can accomplish meaningful work in the proposed timeframe
- Make reviewers excited to fund your work

## Anatomy of a Specific Aims Page

### Suggested drafting sequence (not a mandated format)

1. **Opening Hook** (2-4 sentences)
2. **Gap/Problem Statement** (2-4 sentences)  
3. **Long-Term Goal** (1 sentence)
4. **Objective** (1-2 sentences)
5. **Central Hypothesis** (1 sentence) [or Research Questions]
6. **Rationale** (2-3 sentences with preliminary data mention)
7. **Specific Aims** (enough to answer the question within the project's scope)
8. **Expected Outcomes and Impact** (2-4 sentences)

## Detailed Structure

### Opening Paragraph: The Hook

**Purpose**: Establish importance and grab attention

**What to include**:
- Broad context (disease burden, biological importance, technological need)
- Epidemiological data or statistics that establish scale
- Why this problem matters for health or science
- Create urgency

**Length**: 2-4 sentences

**Writing tips**:
- Start strong with compelling statement
- Use concrete numbers (prevalence, mortality, costs)
- Avoid jargon in first sentence
- Make it accessible to non-specialists on panel

**Examples**:

*Clinical Example*:
"Pancreatic cancer causes [current, cited burden]. Existing [specified diagnostic or therapeutic approaches] leave [evidence-supported limitation]. Resolving [defined gap] could enable [bounded scientific contribution]."

*Basic Science Example*:
"Mitochondrial dysfunction is a hallmark of aging and age-related diseases, yet the mechanisms linking mitochondrial decline to cellular senescence remain poorly understood. Emerging evidence suggests that mitochondrial-nuclear communication pathways play a central role in longevity determination across species, from yeast to mammals. Understanding how cells sense and respond to mitochondrial stress could reveal new therapeutic targets for age-related diseases affecting millions worldwide."

### Second Paragraph: Gap and Context

**Purpose**: Define what's known, what's unknown, and why it matters

**What to include**:
- Current state of knowledge (brief literature context)
- Specific gap or barrier to progress
- Why this gap is critical to address
- Why current approaches are insufficient

**Length**: 3-5 sentences

**Structure**:
1. What we know (1-2 sentences)
2. What we don't know / what's limiting progress (1-2 sentences)
3. Why this gap matters (1 sentence)

**Examples**:

"Prior studies have identified numerous genetic mutations associated with PDAC development, including KRAS, TP53, SMAD4, and CDKN2A. However, the tumor microenvironment (TME), comprising immune cells, fibroblasts, and extracellular matrix, is increasingly recognized as a critical determinant of therapeutic resistance. Current models fail to recapitulate the complex TME architecture and cell-cell interactions that drive therapy resistance in vivo, limiting our ability to develop effective treatments. Understanding how the TME protects tumor cells from chemotherapy is essential for designing combination therapies that overcome resistance."

### Third Paragraph: Long-Term Goal, Objective, Hypothesis, Rationale

**Purpose**: Set up your specific approach and justification

**Structure**:

**Long-Term Goal** (1 sentence):
- Your overarching research program direction
- Broader than this specific proposal
- Provides context for this work

*Example*: "The long-term goal of our research is to elucidate the molecular mechanisms by which the tumor microenvironment promotes therapeutic resistance in pancreatic cancer."

**Objective** (1-2 sentences):
- Specific objective of THIS grant
- What you will accomplish during the permitted project period
- More focused than long-term goal

*Example*: "The objective of this application is to define the role of cancer-associated fibroblasts (CAFs) in mediating gemcitabine resistance and to develop combination therapies targeting CAF-tumor interactions."

**Central Hypothesis** (1 sentence):
- Testable prediction
- Should unify the specific aims
- Based on preliminary data or logical reasoning
- Clear and specific

*Example*: "Our central hypothesis is that CAF-secreted factors activate protective autophagy in tumor cells, conferring resistance to gemcitabine, and that dual inhibition of CAF signaling and autophagy will restore drug sensitivity."

**Alternative: Research Questions** (if hypothesis-testing isn't appropriate):
- 2-3 focused questions
- Should correspond to specific aims

*Example*: "This project will address the following questions: (1) What factors secreted by CAFs promote tumor cell survival during chemotherapy? (2) How do tumor cells integrate CAF signals to activate protective responses? (3) Can targeting CAF-tumor interactions enhance therapeutic efficacy in preclinical models?"

**Rationale** (2-3 sentences):
- Why you think the hypothesis is true
- Mention key preliminary data (very briefly)
- Logical basis for your approach
- Why this approach will work

*Example*: "This hypothesis is based on our preliminary data showing that CAF-conditioned medium protects tumor cells from gemcitabine-induced apoptosis by 60% (Fig. 1), and that this protection is blocked by autophagy inhibitors (Fig. 2). Proteomic analysis of CAF secretomes identified 15 candidate factors enriched in drug-resistant contexts (Table 1). These findings suggest a targetable pathway linking CAF signaling to tumor cell survival that could be exploited therapeutically."

### Specific Aims (Main Section)

**How many aims**: Choose the number supported by the question, scope and resources.
Two or three is a common drafting pattern, not an NIH requirement. One coherent aim
can be appropriate; many large aims can exceed feasible scope.

**Structure for each aim**:
1. **Aim Statement** (1-2 sentences, bold or underlined)
2. **Rationale and Background** (1-3 sentences)
3. **Working Hypothesis** (1 sentence, if applicable)
4. **Approach Summary** (2-4 sentences)
5. **Expected Outcomes and Interpretation** (1-2 sentences)

**Length per aim**: Keep the combined narrative within the actual page maximum; the expanded teaching examples below are not a one-page finished layout.

**Relationships between aims**:
- **Independent**: Failure of one aim doesn't doom the others
- **Synergistic**: Aims build on each other or address complementary questions
- **Progressive**: Aim 1 enables Aim 2, Aim 2 enables Aim 3 (be careful—creates risk)

#### Example Aim Structure:

**Aim 1: Identify CAF-secreted factors that mediate gemcitabine resistance.**

*Rationale*: CAF-conditioned medium confers significant protection against gemcitabine (Fig. 1), suggesting secreted factors are responsible. We have identified 15 candidate proteins enriched in CAF secretomes from resistant versus sensitive contexts (Table 1). 

*Working Hypothesis*: CAFs secrete specific growth factors and cytokines (including IL-6, CXCL12, and HGF) that activate pro-survival pathways in tumor cells.

*Approach*: We will (1) validate candidate factors using neutralizing antibodies in co-culture assays, (2) measure activation of downstream signaling pathways (STAT3, PI3K/AKT, MAPK) in tumor cells, and (3) perform CRISPR screens in CAFs to identify factors required for resistance phenotype. We will use patient-derived CAFs and tumor cells to ensure clinical relevance.

*Expected Outcomes*: We expect to identify 3-5 CAF-secreted factors sufficient and necessary for gemcitabine resistance, and define their signaling mechanisms. These will serve as therapeutic targets for Aims 2-3.

---

**Aim 2: Determine the mechanisms by which CAF signals activate protective autophagy in tumor cells.**

*Rationale*: Our data show that CAF-mediated resistance requires autophagy (Fig. 2), but the signaling pathways linking CAF factors to autophagy activation remain unknown.

*Working Hypothesis*: CAF-secreted factors activate mTOR-independent autophagy through AMPK and ULK1 phosphorylation.

*Approach*: We will (1) measure autophagy flux in tumor cells exposed to CAF factors using LC3 turnover assays and electron microscopy, (2) define signaling pathways using phosphoproteomic analysis and pharmacologic inhibitors, and (3) validate pathways using genetic knockdowns (shRNA/CRISPR) of key nodes. Studies will be performed in 2D and 3D co-culture systems.

*Expected Outcomes*: We will define the signaling cascade from CAF factors to autophagy activation, identifying druggable nodes for combination therapy. Results will inform Aim 3 therapeutic strategies.

---

**Aim 3: Evaluate combination therapies targeting CAF-tumor interactions in preclinical models.**

*Rationale*: Single-agent therapies targeting CAFs or autophagy have shown limited efficacy clinically, suggesting combination approaches are needed.

*Working Hypothesis*: Dual inhibition of CAF signaling and autophagy will synergistically restore gemcitabine sensitivity in vivo.

*Approach*: Using patient-derived xenograft (PDX) models and genetically engineered mouse models (GEMM) of PDAC, we will test combinations of (1) gemcitabine + CAF pathway inhibitors identified in Aim 1, (2) gemcitabine + autophagy inhibitors, and (3) triple combinations. We will assess tumor growth, survival, and mechanism (IHC, RNA-seq) in n=10-15 mice per group.

*Expected Outcomes*: We expect combination therapies will reduce tumor growth by ≥60% compared to gemcitabine alone, with synergistic effects. The most effective regimen will be advanced toward clinical translation through an investigator-initiated trial (we have IND-enabling resources available at our institution).

### Closing Paragraph: Impact and Significance

**Purpose**: Leave reviewers with enthusiasm and clear understanding of importance

**What to include**:
- Expected outcomes of the overall project
- How findings will advance the field
- Positive impact on health or science
- Next steps or future directions
- Why this matters

**Length**: 2-4 sentences

**Writing tips**:
- Be confident but not arrogant
- Connect back to opening (full circle)
- Emphasize transformative potential
- Avoid over-promising

**Examples**:

"The proposed research is significant because it will define a novel mechanism of chemotherapy resistance in pancreatic cancer and identify new therapeutic targets to overcome this resistance. Results will provide mechanistic insights into CAF-tumor interactions that drive drug resistance, immediately applicable to clinical trial design. We expect findings will enable rational design of combination therapies that improve outcomes for PDAC patients, who currently have few effective treatment options. This work will establish new paradigms for targeting the tumor microenvironment in solid cancers."

## Writing Principles

### Clarity and Accessibility

**Write for a mixed audience**:
- Some panel members will be experts in your area
- Others will be in related but not identical fields
- Program officers and council members will read it
- Reviewers should be able to understand the overall logic from this page

**Strategies**:
- Define technical terms at first use
- Explain abbreviations (except very common ones)
- Use clear, direct language
- Avoid excessive jargon
- Make logical flow obvious

### Confidence Without Arrogance

**Confident** ✅:
- "Our preliminary data demonstrate..."
- "We have established a robust model system..."
- "This approach will elucidate..."

**Arrogant** ❌:
- "We are uniquely qualified..."
- "Only our lab can do this..."
- "This will revolutionize the field..."

**Tentative** ❌:
- "We hope to..."
- "We will try to..."
- "It is possible that..."

### Active and Specific

**Aim statements should**:
- Start with action verbs (Determine, Identify, Elucidate, Define, Characterize, Validate, Develop)
- Be specific and testable
- Indicate what will be learned

**Weak Aim** ❌:
"Aim 1: Study the role of protein X in disease Y"

**Strong Aim** ✅:
"Aim 1: Determine how protein X phosphorylation regulates disease Y progression using genetic and pharmacologic approaches"

### Show Feasibility

**Throughout the aims page**:
- Mention preliminary data (figures, tables)
- Reference established methods
- Show you have necessary resources
- Demonstrate expertise
- Indicate prior success

**Don't**:
- Relegate all preliminary data to Research Strategy
- Make it seem like you're starting from scratch
- Propose overly ambitious aims without support

## Common Mistakes

### Mistake 1: Too Much Background

❌ Half page of background before getting to aims

✅ Focused background that motivates your specific approach

The aims page is NOT a mini review article. Provide only enough background to establish importance and gaps.

### Mistake 2: Vague Objectives

❌ "We will study the mechanisms of disease X"
❌ "We will investigate the role of protein Y"

✅ "We will identify the phosphorylation sites on protein Y that regulate its interaction with Z using mass spectrometry and mutagenesis"

### Mistake 3: Overly Ambitious Scope

❌ Four aims, each of which could be a separate R01
❌ Proposing to solve multiple major questions in the field
❌ "Boil the ocean" approach

✅ Focused aims that are achievable within the permitted project period

### Mistake 4: Dependent Aims

❌ Aim 2 and Aim 3 both require Aim 1 to succeed

✅ Aims are synergistic but independent (failure of one doesn't doom the others)

### Mistake 5: No Preliminary Data Mentioned

❌ Seems like a fishing expedition
❌ Reviewers wonder if it's feasible

✅ Brief mentions of preliminary data throughout (refer to figures)

### Mistake 6: Weak Impact Statement

❌ "This will advance our understanding of X"
❌ "Results will be published and presented"

✅ "This will identify new therapeutic targets for disease X, affecting 500,000 patients annually, and provide the foundation for investigator-initiated clinical trials"

### Mistake 7: Jargon-Heavy First Paragraph

❌ Opening sentence full of abbreviations and specialized terminology
❌ Assumes all reviewers are experts in your subfield

✅ Opening that's comprehensible to broad scientific audience

### Mistake 8: No Clear Hypothesis

❌ Just listing aims without unifying framework
❌ Aims without a clear question or contribution

✅ A unifying hypothesis, research question or development objective suited to the work

### Mistake 9: Forgetting Page Limits

❌ Exceeding the applicable page maximum (risks validation failure or return without review)
❌ Tiny fonts to cram in more content (violations)

✅ Within the page maximum with compliant formatting

### Mistake 10: Not Telling a Story

❌ Disconnected aims that feel like 3 separate projects
❌ No logical flow or coherence

✅ Unified narrative with aims building on each other

## Advanced Tips

### Use Visual Elements

**Figures on Specific Aims Page**:
- NIH allows figures on aims page
- Can be very effective to show key preliminary data
- Must be legible at 100%; NIH permits smaller graphic text under its attachment rules
- Don't let figure crowd out text
- Typical: 1 small figure or panel showing most critical data

**Tables**:
- Can summarize preliminary data compactly
- Show patient characteristics, gene lists, etc.
- Must be readable

### Strategic Use of Bold/Italics

**Appropriate**:
- Bold aim statements to make them stand out
- Italicize gene names (standard convention)
- Underline key points (sparingly)

**Avoid**:
- Excessive formatting that looks cluttered
- All caps (looks like shouting)
- Colors (may not print/display correctly)

### The "Skim Test"

**Your aims page should pass the skim test**:
- Someone reading just aim statements should understand the project
- Bold aim statements that can be read independently
- Each paragraph has clear topic sentence
- Logical flow is apparent even when skimming

**Exercise**: Ask colleague to read only bold/underlined text—can they understand the project?

### Tailoring to Career Stage

**Early Stage Investigators**:
- Show you've thought through challenges
- Demonstrate strong mentorship and institutional support
- Emphasize innovation while ensuring feasibility
- Don't over-promise

**Established Investigators**:
- Show how this extends your research program
- Emphasize track record implicitly
- Can propose more ambitious aims if supported by extensive preliminary data
- Show how this opens new directions

## Examples of Strong Opening Paragraphs

### Example 1: Cancer Biology

"[Cited evidence] identifies treatment resistance as an important problem in [defined breast-cancer population]. The role of [specific mechanism] remains unresolved. The proposed work tests [applicant hypothesis] to determine [knowledge gained], without assuming that a preclinical result establishes clinical benefit."

### Example 2: Neuroscience

"Alzheimer's disease creates [current, cited burden]. Despite available treatments, [specific, evidence-supported limitation] remains. We will investigate [defined mechanistic question] using [applicant design]. Findings could inform [bounded future step]." Do not claim that no disease-modifying therapies exist.

### Example 3: Infectious Disease

"Antimicrobial resistance in [defined population/pathogen] causes [current, cited burden]. Existing treatment options leave [documented gap]. We will test [investigator approach] against [specified baseline], measuring efficacy and possible resistance-related tradeoffs rather than assuming either."

## Revision Checklist

Before finalizing, ensure your aims page:

**Content**:
- [ ] Opens with compelling statement of importance
- [ ] Clearly defines the gap or problem
- [ ] States specific, measurable objective
- [ ] Presents testable hypothesis (or focused research questions)
- [ ] Mentions preliminary data supporting feasibility
- [ ] Aim count and scope are justified by the science and resources
- [ ] Each aim is testable and achievable
- [ ] Aims are independent but synergistic
- [ ] Expected outcomes are clearly stated
- [ ] Closes with impact and significance

**Clarity**:
- [ ] First paragraph is accessible to non-specialists
- [ ] Technical terms are defined
- [ ] Abbreviations are spelled out at first use
- [ ] Logical flow is clear
- [ ] Aim statements can stand alone
- [ ] Language is confident and active

**Format**:
- [ ] Within the applicable one-page maximum
- [ ] At least 0.5-inch margins
- [ ] At least 11-point body text; legible graphic text under the applicable exception
- [ ] Readable line spacing
- [ ] Compliant with NIH formatting requirements
- [ ] Figures (if included) are legible

**Impact**:
- [ ] Passes the "skim test"
- [ ] Would make you excited if you were a reviewer
- [ ] Clearly articulates significance
- [ ] Shows feasibility without over-selling
- [ ] Connects to health or scientific impact

## Final Thoughts

Revise the Specific Aims page together with the full research strategy:

- Revise until the question, approach and scope are clear
- Get feedback from colleagues and mentors
- Test it on people outside your field
- Read it aloud to check flow
- Let it sit, then revise with fresh eyes
- Study funded examples in your field

Communicate importance, innovation and feasibility without assuming a particular reviewer workload or promising that writing quality guarantees funding.

---

**Key Takeaway**: The perfect Specific Aims page tells a compelling story within the page limit—establishing a significant problem, presenting an innovative and feasible solution, showing preliminary evidence of success, and articulating transformative impact. Every sentence must earn its place.

````

<a id="resource-375cf2e89bf3e0d1"></a>

### `references/writing_principles.md`

<!-- embedded-resource: {"path":"references/writing_principles.md","encoding":"utf-8","bytes":3590,"sha256":"718b079d8f93df8ce4bd44767b3d794ddde7ebe5901a9957caf7b2ace9c5bda8"} -->
````markdown
# Writing Principles for Competitive Proposals

Framing, specificity, reviewer psychology, and readability — the practices that separate
funded proposals from merely competent ones.

Reviewed 2026-10-01. These are writing heuristics, not agency rules or predictors of
funding. Preserve investigator authorship, check the selected opportunity's AI policy,
and ground every factual assertion, preliminary result and commitment in evidence.
Label projections and unknowns rather than polishing them into apparent facts.

## Writing Principles for Competitive Proposals

### Clarity and Accessibility

**Write for Multiple Audiences**:
- Technical reviewers in your field (will scrutinize methods)
- Reviewers in related but not identical fields (need context)
- Program officers (look for alignment with agency goals)
- Panel members with limited review time (need clear organization)

**Strategies**:
- Use clear section headings and subheadings
- Start sections with overview paragraphs
- Define technical terms and abbreviations
- Use figures, diagrams, and tables to clarify complex ideas
- Avoid jargon when possible; explain when necessary
- Use topic sentences to guide readers

### Persuasive Argumentation

**Build a Compelling Narrative**:
- Establish the problem and its importance
- Show gaps in current knowledge or approaches
- Present your solution as innovative and feasible
- Demonstrate that you're the right team
- Show that success will have significant impact

**Structure of Persuasion**:
1. **Hook**: Capture attention with significance
2. **Problem**: Establish what's not known or not working
3. **Solution**: Present your innovative approach
4. **Evidence**: Support with preliminary data
5. **Impact**: Show transformative potential
6. **Team**: Demonstrate capability to deliver

**Language Choices**:
- Use active voice for clarity and confidence
- Choose strong verbs (investigate, elucidate, discover vs. look at, study)
- Be confident but not arrogant (avoid "obviously," "clearly")
- Acknowledge uncertainty appropriately
- Use precise language (avoid vague terms like "several," "various")

### Visual Communication

**Effective Use of Figures**:
- Conceptual diagrams showing research framework
- Preliminary data demonstrating feasibility
- Timelines and Gantt charts
- Workflow diagrams showing methodology
- Expected results or predictions

**Design Principles**:
- Make figures self-explanatory with complete captions
- Use consistent color schemes and fonts
- Ensure readability (large enough fonts, clear labels)
- Integrate figures with text (refer to specific figures)
- Follow agency-specific formatting requirements

### Addressing Risk and Feasibility

**Balance Innovation and Risk**:
- Acknowledge potential challenges
- Provide alternative approaches
- Show preliminary data reducing risk
- Demonstrate expertise to handle challenges
- Include contingency plans

**Common Concerns**:
- Too ambitious for timeline/budget
- Technically infeasible
- Team lacks necessary expertise
- Preliminary data insufficient
- Methods not adequately described
- Lack of innovation or significance

### Integration and Coherence

**Ensure All Parts Align**:
- Budget supports activities in project description
- Timeline matches aims and milestones
- Team composition matches required expertise
- Broader impacts connect to research plan
- Letters of support confirm stated collaborations

**Avoid Contradictions**:
- Preliminary data vs. stated gaps
- Claimed expertise vs. publication record
- Stated aims vs. actual methods
- Budget vs. stated activities

````
