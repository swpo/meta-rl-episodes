# Track: Writing Style Detection

## Objective

Build a future `meta-` Verifiers environment where a model distinguishes
sentences drawn from an open-access book from LLM-generated sentences imitating
that book.

## Motivation

This is a compact path toward studying theory of writing style, taste, and
authorship. The task is not just surface classification; a good model should
learn what makes a sentence feel native to a corpus rather than merely generic
or book-themed.

## Environment Shape

Initial sketch:

- Pick a public-domain/open-access book with a permissive text source.
- Extract real sentences from the book.
- Generate LLM candidate sentences from prompts like "Generate a sentence from
  the book <title>".
- Remove any generated sentences that exactly occur in the source text.
- Present one sentence and ask whether it is from the book or LLM-generated.

## Reward Ideas

- Deterministic exact label match.
- Optional calibration field, for example confidence bucket.
- Optional explanation-free format reward to avoid models overfitting on
  verbose literary analysis.

## Cost Notes

The env itself can be cheap once the dataset is built. Dataset construction may
use subagents and LLM generation, so record generation prompts, source text
version, deduplication logic, and any model identifiers used to create negative
examples.

## Collision Avoidance

Keep this separate from science or general authorship benchmarks. The first
version should focus on one book and one binary label before broadening to
multiple authors or style-transfer settings.
