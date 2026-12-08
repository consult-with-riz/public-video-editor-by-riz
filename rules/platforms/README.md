# Platforms

A platform profile sits on top of a subcategory. The subcategory (from its reference reels) says *what kind of edit*
this is: structure, hook, pacing, captions, sound, colour. The platform says *how loud* to play it.

- `instagram.json`: follow the references as measured.
- `linkedin.json`: same structure, delivered calmly. Scales pacing down, makes captions sentence-based, removes
  effects and sound hits, keeps colour natural, and caps the whole edit's intensity score at "clean".

How a recipe is made (`.venv/bin/python -m analyzer.recipe <subcategory> --platform linkedin`):
1. If the subcategory has at least 2 references tagged for that platform in `refs.json`, their fingerprint is used.
   The platform's limits then only act as guardrails.
2. Otherwise the subcategory's general fingerprint is used and adapted by the platform's `measures` (scale, then clamp
   to min/max) and `set` values.

Every adjusted value is marked in the recipe, so you can see what came from references and what came from the platform.
