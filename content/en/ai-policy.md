---
title: AI Policy and Resources
summary: How we use AI to support careful research, learning, and scientific judgment at the SAGE Lab.
translationKey: ai-policy
layout: compact
toc: false
reading_time: false
share: false
---

I find the pace of AI progress exciting and unsettling. Tools that recently struggled with basic reasoning can now contribute to work that takes years of training. As a researcher and teacher, I keep coming back to the same question. What should a university degree give students if AI agents can do more and more of the work we train them for, faster than we can and sometimes better?

- The [Navier–Stokes problem](https://www.claymath.org/news/navier-stokes-announcement/), a question about how fluids move, had resisted mathematicians for about 90 years and carried a **US$1 million prize**. In 2026, [OpenAI reported](https://openai.com/index/navier-stokes-solution/) that its AI agents came up with a proof in under four days. Clay described the problem as apparently settled.
- In a 2026 study by [King and Worthington](https://gking.harvard.edu/peerless/), three former journal editors preferred AI reviews in 26 of 30 comparisons with highly regarded human reviews. AI judges also gave the AI reviews higher ratings across all seven review areas studied.
- In a 2026 *Nature* study, [Ashwini Ashokkumar and colleagues](https://www.nature.com/articles/s41586-026-10742-x) used GPT-4 to simulate responses to 70 U.S. survey experiments. The predicted effects correlated **0.85** with the effects measured in human participants. The model generally tracked which effects were larger or smaller, though it tended to overestimate their size.

For me, this shift is especially clear in research on reproducibility. In a [2026 *PNAS* study I coauthored with the Institute for Replication](https://doi.org/10.1073/pnas.2524747123), teams in a 2024 experiment reproduced published results at similar rates with and without AI assistance (91% and 94%). AI-led teams reproduced 37%, and human-only teams caught more major coding errors than AI-assisted teams.

In a [newer Institute for Replication preprint by Aparicio and colleagues](https://ideas.repec.org/p/zbw/i4rdps/349.html), 276 participants, from undergraduates to senior academics, took on a seven-hour research assignment. With AI assistance, participants were more likely to reproduce results and find verified errors, produced more expert-approved robustness checks, and wrote better referee reports. These results give us a concrete reason to take AI seriously as a research tool and to test where it helps us do more rigorous work.

[Michael Frank’s account of how his lab is adapting](https://babieslearninglanguage.blogspot.com/2026/10/my-labs-ai-policies-and-norms.html) helped shape this policy.

## What should the added value of a university education be?

### How do we learn to judge the work?

For me, the university’s first priority should be to develop **critical thinking**. That means knowing your field well enough to spot a shaky assumption, judge whether the evidence answers the question, and change your mind when it doesn’t. I also want students to discover which questions they care enough about to pursue. Whose concerns should we take seriously? What values should guide our work?

I like Dashun Wang’s image of the researcher as **pilot in command**. We can delegate parts of the work to AI while choosing the direction, checking the results, and taking responsibility for what we publish. How do we develop the judgment that role demands?

### What happens when publishing and training pull us in different directions?

In my lab, **training students and advancing science** have often gone hand in hand. I teach a student to analyze data, and their analysis helps us write a paper. We both benefit.

If my only goal were to publish quickly, I could often do the analysis faster and at less cost with AI. Yet the hours I’d save by skipping a beginner’s first attempts, mistakes, and revisions are precisely the hours when I have the most to teach. Where will undergraduates get the research experience that helps them enter a doctoral program? How will doctoral students learn enough statistics to recognize when AI gets an analysis wrong?

Suppose an AI treats 1,000 daily observations as independent. The code runs. The table looks convincing. Would you know why the estimates might look more precise than they are if the same 50 people answered every day for 20 days? I think students need time to work through problems like this **without AI**. Then they need practice using it, challenging its choices, and explaining which results they trust and why.

I want to train the next generation of researchers. But if universities reward publications and give little credit for the time it takes to teach someone to work independently, they encourage me to take on fewer students. How much time will they set aside for supervision in our workloads, and how will they recognize it when they evaluate us?

### How much research training does a future clinician need?

At UQAR, our psychology doctorate is a PsyD. For a student who plans to practise clinical psychology, the doctoral essay may be the last research project they lead. How much of our time together should we spend learning to conduct a study from start to finish? What else could we teach in those hours?

I want every graduate to be able to question an AI’s claim that a treatment works. Who took part in the study? What was the treatment compared with? How closely do the participants’ circumstances resemble those of the person sitting across from you? I’m still working out which parts of conducting a study yourself are indispensable to developing that judgment.

## Raise the standard

At the SAGE Lab, I want us to **do more rigorous work with the same effort**. Put time saved into learning a method, checking sources, testing analyses, or considering another explanation. Keep the workload sustainable.

AI can help you explore ideas, write and debug code, revise prose, and critique a study or manuscript. Choose a tool that fits the task. Discuss substantial uses with your supervisor or collaborators and agree on access and costs before anyone pays for a subscription.

When you send me work for feedback, I may use AI to help review it. For example, I might ask it to flag unclear reasoning, suggest checks for an analysis, or identify questions worth pursuing. That helps me get feedback to you sooner and spend more time on what needs a closer look. I check its suggestions and take responsibility for the feedback I give you. If you’d prefer that I review something without AI, please tell me when you send it.

## Learn enough to check the work

Use AI to tackle statistics and research design that would otherwise take too long to learn or feel out of reach. Ask it for worked examples, alternative explanations, practice problems, or feedback on your reasoning. The **virtuous cycle** I want to see is simple. You learn more, so you can catch more mistakes, and investigating those mistakes deepens your understanding.

Can you explain why the method fits the question, name its assumptions, and spot a misleading result? Try checking it against the data or an original source. Bring gaps, uncertainties, and errors to supervision early. For training tasks, agree on what to try independently and when to ask AI for help.

## Verify before sharing

- **Sources.** Read the original papers and check that each citation supports the claim.
- **Analyses.** Rerun the code on the appropriate data, inspect transformations and assumptions, and compare the results with what you report. Use version control, test reusable functions, and document the code.
- **Writing.** Check facts, numbers, quotations, and whether the evidence warrants the conclusions. Be ready to explain and defend the work.
- **Critiques.** Consider an AI-assisted manuscript critique or reproducibility check when permissions allow. Evaluate suggestions against the evidence and discuss them with coauthors. Agreement among models still calls for independent verification.

Reproducing a result is one part of checking it. In a [2026 *Nature* paper I coauthored](https://doi.org/10.1038/s41586-026-10251-x), we examined whether findings in economics and political science could be reproduced and whether they held up under different analysis choices. In a [2026 Institute for Replication working paper, Cook and colleagues](https://ideas.repec.org/p/zbw/i4rdps/364.html) examined 274 economics and political science articles. They found that 89% were computationally reproducible and 32% contained a coding error or research inconsistency. That’s why I want us to check the code and test whether the conclusions hold under other reasonable analysis choices.

For a reproducibility audit, see the [AI Audit Protocol](https://github.com/I4Replication/AI-audit-protocol) from the Institute for Replication (I4R), where I collaborate on replication research. It checks whether a published paper’s results can be reproduced from its data and code and flags discrepancies between the paper and its replication package. It provides a script so you can independently verify each finding.

For manuscript feedback, [Stanford’s PaperReview.ai](https://paperreview.ai/tech-overview) draws on arXiv and currently handles English papers. Expect thinner coverage in fields with fewer arXiv papers. For reporting checks, [statcheck](https://statcheck.io/) recalculates p-values for supported APA-style tests. You still need to assess the design and analysis yourself. [The File Drawer](https://filedrawer.org/) is an archive of AI-generated research reports with provenance you can inspect. Follow the reports back to the underlying work before drawing conclusions.

## Protect confidential work

Get explicit authorization and check safeguards before sharing identifiable participant data, confidential records, credentials, or peer-review materials with an AI service. Removing names alone may leave people identifiable. Check institutional and ethics requirements, consent, agreements, and how the service handles data before uploading. Use public or synthetic examples while you resolve any uncertainty. Check costs as well.

## Document substantial use

Record the tool, model, date or version, relevant prompts and settings, code, outputs, human checks, and decisions that affected the work. If AI is part of the research method, describe the procedure in the methods section and preserve the materials needed to reproduce it.

Discuss substantial assistance with coauthors and follow the disclosure rules of the journal, funder, institution, or course. Check the rules for any course or peer review separately. Authorship and responsibility belong to people.

## Respect readers’ time

Label AI-generated suggestions or critiques when you share them. Read and edit the material first. Tell your colleagues what matters and what you need from them.

We’ll revisit this policy as the evidence, tools, and institutional requirements change.
