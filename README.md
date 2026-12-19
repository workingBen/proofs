<p align="center">
  <picture>
    <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/banner-mobile-dark.svg">
    <source media="(max-width: 700px)" srcset="assets/banner-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="Claude skills that show their work. Skills for Claude Code." width="100%">
  </picture>
</p>

<h3 align="center"><i>Use <a href="https://github.com/obra/superpowers">Superpowers</a> to plan and build,<br>and Proofs to see and decide.</i></h3>

<p align="center">
  <img src="https://img.shields.io/badge/Claude_Code-plugin-c2410c" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/skills-13-1d1b17" alt="13 skills">
  <img src="https://img.shields.io/badge/license-MIT-6b6458" alt="MIT license">
  <a href="https://github.com/workingBen/proofs/actions/workflows/tests.yml"><img src="https://github.com/workingBen/proofs/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <a href="evals/"><img src="https://img.shields.io/badge/trigger_evals-108%2F108_clear_%C2%B7_42%2F42_ambiguous-2f6b3a" alt="Trigger evals: 108 of 108 on clear requests, 42 of 42 on ambiguous ones"></a>
</p>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.gif"><img src="assets/hero.gif" width="100%" alt="One design review, start to finish. Ask Claude for a design review; the review page shows the live retreat page beside three coded designs; tap the one you want, copy your decisions, paste them back to Claude; Claude builds it, and the real page wipes from a pale boxed card to a full-bleed sunset hero."></picture></p>
<p align="center"><sub><b>One design review, start to finish,</b> on a real page: ask, see three coded designs beside your live page, tap one, paste it back, and Claude builds it.</sub></p>

Stop reading walls of terminal text. Every skill here includes a page you can look at, click through and decide on, then hand back to Claude in one paste. Design reviews, visual QA, copy edits and decision pages for [Claude Code](https://claude.com/claude-code): Claude builds the review, you choose from real options, and Claude builds what you chose.

## Install

In Claude Code (the HTTPS form works without a GitHub SSH key):

```
/plugin marketplace add https://github.com/workingBen/proofs.git
/plugin install proofs@proofs
```

In unattended `claude -p` runs a skill will not start until the [Allow Proofs](#allow-proofs) block below is in your settings; interactive sessions just ask.

<!-- examples:grid:start -->
## See it work

Real pages, before and after one review. [See all of them, as sliders](https://workingben.github.io/proofs/).

<p>
<a href="https://workingben.github.io/proofs/design-review.html"><img src="assets/examples/c-retreat-look/tile.gif" width="380" alt="design-review: A pale boxed card becomes a full-bleed sunset hero. (Retreat page hero, before and after)"></a>
<a href="https://workingben.github.io/proofs/design-review.html"><img src="assets/examples/d-booking-dates/tile.gif" width="380" alt="design-review: A bare date picker gains the room photo and a teal stay. (Bare date picker to a room-and-dates step, before and after)"></a>
<a href="https://workingben.github.io/proofs/article-copy-edit.html"><img src="assets/examples/x-copy-edit/tile.gif" width="380" alt="article-copy-edit: A plain sentence becomes a tracked edit with a claims check. (Plain sentence to an edit with a claims check, before and after)"></a>
<a href="https://workingben.github.io/proofs/design-review.html"><img src="assets/examples/a-report-stacks/tile.gif" width="380" alt="design-review: Three plain links become fanned stacks of real report pages. (Plain report links to page stacks, before and after)"></a>
</p>

<details>
<summary><b>More examples (4)</b></summary>

<p>
<a href="https://workingben.github.io/proofs/design-review.html"><img src="assets/examples/e-card-back/tile.gif" width="380" alt="design-review: A text-only card back becomes a wildflower-photo card. (Text-only marketing flier to a photo card, before and after)"></a>
<a href="https://workingben.github.io/proofs/design-review.html"><img src="assets/examples/b-supplement-chart/tile.gif" width="380" alt="design-review: A text section gains a ranked green-to-red bar chart. (Supplement test text to a ranked bar chart, before and after)"></a>
<a href="https://workingben.github.io/proofs/design-review.html"><img src="assets/examples/a-organ-table-to-gauges/tile.gif" width="380" alt="design-review: A dense readings table becomes seven colored range gauges. (Biofield measurement table to range gauges, before and after)"></a>
<a href="https://workingben.github.io/proofs/design-review.html"><img src="assets/examples/b-bbi-plan/tile.gif" width="380" alt="design-review: A long Gantt list becomes a two-lane timeline. (Gantt list to a two-lane study plan, before and after)"></a>
</p>
</details>
<!-- examples:grid:end -->

**[Browse the site](https://workingben.github.io/proofs/)** for the skill pages and 230+ features, each with a short write-up.

**Prefer video?** [Watch the one-minute walkthrough on YouTube](https://youtu.be/Qztwm_b4WNo), or [the Short](https://youtube.com/shorts/LGoRROsziv8) on your phone.

## All 13 skills

Grouped by what you're doing. Each name opens that skill's page, with screenshots and a live example.

**See it and decide**

- [**design-review**](https://workingben.github.io/proofs/design-review.html) · *Start here*: Your live page next to three scored mockups per section (one for a small fix), or, when the page already works, small changes you take or leave one by one on a live preview. You pick, Claude builds it.
- [**pr-qa**](https://workingben.github.io/proofs/pr-qa.html) · *Critical for UI changes*: Before and after screenshots of each open pull request, with one decision per PR.
- [**questions**](https://workingben.github.io/proofs/questions.html): Claude's questions on a page, with real buttons, its pick marked and one Copy.
- [**article-copy-edit**](https://workingben.github.io/proofs/article-copy-edit.html): Line edits shown on your real article, with a claims check first.
- [**photo-picker**](https://workingben.github.io/proofs/photo-picker.html): Licensed photo candidates for every spot that needs one, in a gallery you choose from.

**Check it**

- [**visual-qa**](https://workingben.github.io/proofs/visual-qa.html): Measures pages at three screen sizes, finds layout problems, and designs the fixes.
- [**qa-checklist**](https://workingben.github.io/proofs/qa-checklist.html): The checks only you can run, each marked Pass, Fail or Couldn't test.
- [**style-guide**](https://workingben.github.io/proofs/style-guide.html): Audits the whole site for one consistent look and saves the rules you accept.

**Keep track**

- [**working-log**](https://workingben.github.io/proofs/working-log.html) · *Most used*: One page per session: what's waiting on you first, then the log, with one Copy button.
- [**review-cycle**](https://workingben.github.io/proofs/review-cycle.html): Report bugs and ideas as they come; each is fixed, reviewed or saved for later.
- [**todos**](https://workingben.github.io/proofs/todos.html): Your to-do list as a tickable page. Done items are checked before they are archived.
- [**changelog**](https://workingben.github.io/proofs/changelog.html): A "What's new" page split by month, updated at the end of every session that ships something.

**Set up**

- [**settings**](#settings): Every Proofs setting on one page with real controls; Claude saves what you change.

## How every skill works

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/how-it-works-steps-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/how-it-works-steps-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/how-it-works-row-dark.svg">
  <img src="assets/how-it-works-row-light.svg" alt="Four steps. 1: Claude shows you first: mockups, measurements and drafts, before anything changes. 2: Publishes a page. 3: You decide visually, with clear buttons on every item and room for a comment. 4: Paste it back, with one Copy button, and Claude does exactly what you chose." width="100%">
</picture>

Every skill below plugs into this loop. And every skill puts the result first: it saves tokens by cutting waste, never by cutting the checks that make the result right.

### Why paste it back?

Because your agents keep working while you decide, and you can decide from anywhere, with nothing running on your computer. Tools that send your answers straight back to the agent are smoother, and they pay for it in other ways:

| | Proofs | [Lavish](https://github.com/kunchenguid/lavish-axi) | [make-pages-interactive](https://github.com/paraschopra/make-pages-interactive) |
| --- | --- | --- | --- |
| Keeps working while you decide | **Yes** | No, it waits | Yes, it watches an inbox |
| Decide on your phone | **Yes, any device** | With Tailscale | Not stated |
| Server on your computer | **None** | Yes | Yes |

Both are good tools, and neither replaces our visual communication skills.

## Four skills up close

### design-review: see your live page beside real mockups, then approve what ships

<img src="docs/cards/design-review.jpg" width="100%" alt="A live retreat page wiping into the mockup that shipped.">

Claude puts a real screenshot of your page next to working mockups for each section: three for a redesign (Careful, Step up and Bold), one for a bug-sized fix. You pick one, and Claude builds it. When your page already works and you ask to improve it, Refine mode keeps it as it is and offers 3 to 8 small changes instead, each with a cropped before and after, and one preview that updates as you tap Yes or No.

- A real screenshot as the Before
- Mockups drawn in your site's own fonts, colors and spacing, and your optional design profile
- Every element of the section accounted for: kept, moved or removed, with a reason
- Each option scored against a design rubric and the current page before you see it
- One decision per item, then one paste back

[Read the design-review page](https://workingben.github.io/proofs/design-review.html)

### visual-qa: measure your pages the way people see them, then fix what fails

<img src="docs/cards/visual-qa.jpg" width="100%" alt="Before and after: lines on screen 1 to 8, tap targets 32 to 48 px.">

Opens every page at desktop, laptop and phone sizes and measures it: text too small, tap targets too tight, text cut off, too few items on the first screen. Every problem gets a mockup fix, and you get a before and after.

- Real numbers, not opinions
- Before and after screenshots
- Hands its findings to design-review

[Read the visual-qa page](https://workingben.github.io/proofs/visual-qa.html)

### working-log: never scroll endless terminal output again

<img src="docs/cards/working-log.jpg" width="100%" alt="A session page: a top bar with a Copy my replies button, Waiting on you asking whether to ship the refund flow with answer buttons, a background log entry under it, and Checks for you and Decided at the side.">

Claude keeps one page per session up to date while it works. Anything waiting on you sits at the top with answer buttons, then checks only you can run, then the newest news, each with a read tick. Tap your answers, press Copy, paste. Check it from the couch on your phone, and nothing you need is buried 400 lines up.

- Questions you answer with a tap
- Read it on your phone, anywhere
- Decided items fold out of the way
- Optional board: one page of every session, with the ones waiting on you first

[Read the working-log page](https://workingben.github.io/proofs/working-log.html)

### article-copy-edit: review copy edits word by word, with a claims check first

<img src="docs/cards/article-copy-edit.jpg" width="100%" alt="A tracked edit with a claims check flagging a medical promise.">

Shows the edits on a page styled like your real article. A claims check comes first, and nothing changes in your files until you have decided.

The claims check is set up for your field: medical and wellness promises, financial guarantees, legal outcomes, product-safety or environmental claims, and more. It asks once what's risky for you, remembers the answer, and also catches what every site gets wrong: guarantees, "results vary" left off, and missing affiliate disclosures.

- Keep, use, comment or revise, per edit
- A reason on every suggestion
- Risky claims flagged before anything else

[Read the article-copy-edit page](https://workingben.github.io/proofs/article-copy-edit.html)

## Works with Superpowers

[Superpowers](https://github.com/obra/superpowers) is the best-known workflow skill set for Claude Code (brainstorming, plans, writing tests first, subagents), and it is excellent. It works as text in the terminal. Proofs sits next to it as the visual decision layer, not a rival: use Superpowers to plan and build, and Proofs to see and decide. This project has no affiliation with or endorsement from Superpowers.

## After installing

Install the whole plugin, not single skill folders. The skills share a page builder and reference files at the plugin root; a skill copied on its own into `.claude/skills/` can't find them, and says so.

Ask for a skill by name, like `design review for /pricing`, or run `/proofs:visual-qa /checkout`. To get new versions later: `/plugin marketplace update proofs`.

No claude.ai artifacts? Pages open in your browser instead, or on your phone over Wi-Fi. See [Where the Page Goes](https://workingben.github.io/proofs/design-review.html#wp).

Screenshots shrink automatically when ImageMagick or libwebp (`cwebp`) is installed: they're converted to WebP as each page is built. Without either, pages still work, just heavier.

## Settings

Every Proofs setting (the port, the spend cap, where pages go, the text and tap floors and the rest) lives in one table, `shared/settings.json`, and in the `env` block of a Claude Code settings file. To change them on a page with real controls, say **"open Proofs settings"** or run `/proofs:settings`. Change what you want, tap **Send to Claude**, and Claude saves each value to the right file with a dry run first. It writes only `PROOFS_` keys and never touches permissions.

- **Without the page:** `python3 <the proofs plugin folder>/shared/settings.py --print` shows every setting and where its value came from; `--set KEY=VALUE` changes one.
- **Every key, its default and range:** [`plugin/reference/settings.md`](plugin/reference/settings.md).
- **Checks stay fixed.** The text and tap floors can only go up, and no setting turns a check off.

## What it costs Claude

Proofs adds no tools. Every session carries only the 13 skill descriptions, about 1,000 tokens, so Claude knows when to reach for one. A skill's own instructions load only when it runs, and its reference files load only when it reads them.

| Skill | Its instructions | Reference files it may read | Most per use |
| --- | --- | --- | --- |
| design-review | 15,100 | 21,900 | 37,000 |
| style-guide | 4,200 | 14,800 | 19,000 |
| article-copy-edit | 3,700 | 14,800 | 18,500 |
| photo-picker | 2,700 | 14,800 | 17,400 |
| working-log | 6,000 | 9,200 | 15,200 |
| pr-qa | 11,400 | 2,400 | 13,800 |
| settings | 1,500 | 10,700 | 12,200 |
| questions | 3,100 | 8,700 | 11,800 |
| qa-checklist | 2,200 | 8,700 | 10,800 |
| review-cycle | 5,800 | 2,400 | 8,200 |
| visual-qa | 3,900 | 1,300 | 5,300 |
| todos | 3,300 | 1,300 | 4,600 |
| changelog | 2,700 | 700 | 3,400 |

Tokens, estimated as characters ÷ 4 and rounded to the nearest hundred, for version 1.13.0. This counts the text Claude reads to learn how to run a skill. The pages themselves are built by helper scripts, so their HTML never enters Claude's context, but the screenshots and summaries Claude opens while it works are extra. Most of the reference cost is the review page builder's reference, in three files: every page skill reads the core, `review-page.md`; skills that publish a page taking answers add `review-page-answers.md`; only the four review skills add `review-page-review.md`.

## What runs automatically

One hook, and it is off until you turn it on. At the start of each session (a `SessionStart` hook in `hooks/hooks.json`), it tells Claude how many pull requests are open in the current repo and lists them oldest first with their age, so an unreviewed one cannot sit forgotten.

- **Off by default.** It does nothing unless `PROOFS_PR_REMINDER=1` is set for the project.
- **Never blocks a session.** No token, no network, GitHub down: it exits quietly and the session starts as usual. Its one GitHub call gives up after 5 seconds.
- **Turn it on** from your project's root folder (the script edits the `.claude/settings.json` of the folder you run it in): `python3 <the proofs plugin folder>/skills/pr-qa/scripts/install_session_hook.py`. Or add `"PROOFS_PR_REMINDER": "1"` to the `"env"` block of that file yourself. It reads GitHub access from `GITHUB_TOKEN`, then `gh auth token`.

<!-- allow-proofs:start -->
## Allow Proofs

Proofs reads its own reference files and runs its own scripts, which sit outside your project, so Claude Code asks each time; in `claude -p` it simply refuses. Run this once to print the rules that stop that, with your home folder filled in (it also follows `$CLAUDE_CONFIG_DIR` if you set one):

```
python3 "$(ls -d "${CLAUDE_CONFIG_DIR:-$HOME/.claude}"/plugins/cache/proofs/proofs/*/ | sort -V | tail -1)shared/allow_block.py"
```

Put the output in `~/.claude/settings.json` for every project, or `.claude/settings.local.json` for one. If you use a custom `CLAUDE_CONFIG_DIR`, put the rules in that folder's `settings.json` instead of `~/.claude/settings.json`. Never put it in a project's committed `.claude/settings.json`: it holds your home path. If the file already has a `permissions` key, don't paste a second one. Add `--lines` to the command to print just the rules, and add them to your existing `permissions.allow` list (or add them one at a time with `/permissions` in Claude Code).

If you added the marketplace from a local folder (`/plugin marketplace add <folder>`), Claude Code runs the plugin from that folder rather than the cache, and the output adds the same rules for that folder (only for a marketplace that lists the proofs plugin). The folder path is written into the rules, so rerun it after adding or moving a local marketplace.

Example of the output; run the command above to get yours. `/YOUR/HOME` stands for your home folder, and these lines do nothing until it's replaced, which is why the command exists:

```json
{
  "permissions": {
    "allow": [
      "Read(~/.claude/plugins/cache/proofs/**)",
      "Skill(proofs:*)",
      "Bash(node /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/skills/visual-qa/scripts/capture.cjs *)",
      "Bash(node /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/skills/visual-qa/scripts/print.cjs *)",
      "Bash(python3 /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/shared/review_page/review_page.py *)",
      "Bash(python3 /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/shared/settings.py --json)",
      "Bash(python3 /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/shared/settings.py --print)",
      "Bash(python3 /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/shared/settings.py --spec)",
      "Bash(python3 /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/skills/pr-qa/scripts/pr_qa_findings.py *)",
      "Bash(python3 /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/skills/pr-qa/scripts/pr_qa_page.py *)",
      "Bash(python3 /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/skills/pr-qa/scripts/pr_qa_plan.py *)",
      "Bash(python3 /YOUR/HOME/.claude/plugins/cache/proofs/proofs/*/skills/todos/scripts/todos_page.py *)"
    ]
  }
}
```

The `Skill(proofs:*)` line matters: skills that pre-approve their own scripts make Claude Code ask before the skill itself runs, and `claude -p` refuses it outright. The `*` in the middle of each Bash line is the plugin's version folder, so the rules keep working after an update. Claude Code matches a rule against the whole command, so the skills run one command per Bash call: no pipes, redirects, `;`, `&&`, `cd`, `$(...)` or `VAR=` in front. Any of those makes it ask (or, in `claude -p`, refuse), even when every part on its own is allowed.

The command leaves five scripts out, on purpose, so they still ask every time: `todos_apply.py` and `todos_adopt.py` (rewrite `TODO.md`), `install_session_hook.py` (edits `.claude/settings.json`), `pr_qa_collect.py` (calls GitHub with your token) and `with_server.py` (starts a dev server from whatever command it is given). Don't add them by hand; the optional line below is the one exception.

**For unattended (`claude -p`) runs only** (optional, never part of the standard block): `shared/capture/with_server.py` starts a dev server for screenshots, waits for it, runs the capture and always stops the server again. It runs whatever start command it is given, which is why it asks. The one exit it cannot clean up after is a SIGKILL of the helper itself: the server then keeps running until the next run in that folder stops it (even one killed mid-boot; this needs `ps`, and the helper warns if it is missing), but nothing is left holding your terminal's or `claude -p`'s output open. If an unattended run has to start a server with nobody there to approve it, add `--headless` to the command, which prints the same rules plus one for this helper:

```
python3 "$(ls -d "${CLAUDE_CONFIG_DIR:-$HOME/.claude}"/plugins/cache/proofs/proofs/*/ | sort -V | tail -1)shared/allow_block.py" --headless
```

Leave it out for normal, attended use: Claude Code then asks before each server start, and you can see the command it is about to run.

**Allow your project's commands too (optional, never part of the standard block).** The skills also run a few commands of your project's, not the plugin's: your toolchain's install, tests and type check, the pr-qa base worktree (`git fetch origin`, `git worktree add` and `git worktree remove` on `.proofs/base`, plus `cp .env` into it), the pr-qa PR checkout and listing (`gh pr checkout`, `gh pr list`, and the read-only `gh pr diff` and `gh pr view` it uses to check another open PR for overlap; a branch with no PR goes in the same `.proofs/base` slot, so your own checkout is never switched), the one-time Playwright install into `~/.cache/proofs-playwright`, and `open` (or `xdg-open`) on a page under `.proofs/pages/`. With `PROOFS_BASE_DIR` set, the base-folder lines carry an absolute path, which no home-path-free rule can cover, so those still ask. Add `--project` to print just those rules, running it in your project's folder:

```
python3 "$(ls -d "${CLAUDE_CONFIG_DIR:-$HOME/.claude}"/plugins/cache/proofs/proofs/*/ | sort -V | tail -1)shared/allow_block.py" --project
```

It picks the toolchain lines from the marker files it finds in that folder, and only those commands, in the forms the skills type:

| Stack | Found by | Allows |
|---|---|---|
| `node` | `package.json` | `npm install`, `npm ci` (also into `.proofs/base/<app>`), `npx tsc --noEmit`, `pnpm install` and `yarn install` (plain or `--frozen-lockfile`); the Vue, Svelte, Astro and Angular checks `npx vue-tsc --noEmit` (or `--build`), `npx svelte-check` (plain or `--tsconfig <file>`), `npx astro check`, `npx ng build` and `npx ng test --watch=false`; `npx astro dev stop` and `npx astro dev status` (also `--root .proofs/base/<app>`), to stop an Astro dev server that moved itself to the background; and the scripts `npm run build`, `npm test` (or `npm run test`), `npm run lint`, `npm run type-check` (or `typecheck`) and `npm run check` |
| `python` | `requirements.txt`, `pyproject.toml`, `setup.py`, `Pipfile`, `manage.py`, `uv.lock` | `python3 -m venv .venv`, `.venv/bin/pip install -r requirements.txt` (any requirements file) or `-e .`, `.venv/bin/python manage.py` `test`, `migrate`, `check` and `collectstatic`, `.venv/bin/pytest`, `.venv/bin/python -m pytest`, `uv sync`, `uv run pytest`, `uv run manage.py test` |
| `php` | `composer.json`, `artisan` | `composer install`, `php artisan` `key:generate`, `migrate` and `test`, `vendor/bin/phpunit` |
| `ruby` | `Gemfile` | `bundle install` (also `--gemfile .proofs/base/<app>/Gemfile`, pr-qa's base folder), `bin/rails db:prepare`, `bin/rails test`, `bundle exec rake test`, `bundle exec rspec` |
| `dotnet` | `*.csproj`, `*.fsproj`, `*.sln`, `global.json` | `dotnet restore`, `dotnet build`, `dotnet test` |
| `java` | `pom.xml`, `build.gradle(.kts)`, `settings.gradle`, `mvnw`, `gradlew` | `mvn` and `./mvnw` `install -DskipTests` and `test`, `gradle` and `./gradlew` `build` and `test` |

None of them is a bare interpreter: `python3 -c`, `manage.py shell`, `bin/rails runner`, `php artisan tinker`, any other `npm run` script (`dev`, `start`, `deploy`) and a plain `pip install <package>` still ask. If the folder has no marker file, it prints the `node` (npm) rules, as before, and says so; to get another set, name the stack with `--stack`, for example `--project --stack python`, or `--stack python,node` for both; `--stack` replaces what was found and needs `--project`.

The main risk: every install runs your project's own install scripts (`npm install` and `npm ci` run package scripts, and so do the named `npm run` and `npm test` lines, `composer install` runs Composer scripts, `pip install` can run a package's build code), so only turn this on for a project you trust. Two smaller ones: `gh pr checkout *` also accepts `--force`, which resets a local branch of that name, and the `.proofs/base/*` rules (`npm ci --prefix`, `bundle install --gemfile`, `cp .env`) and `open .proofs/pages/*` also accept a path with `..` in it. These rules hold no home path, so they can go in `.claude/settings.local.json` (the default) or, if the team wants them, the committed `.claude/settings.json`. Besides installs, tests, the type check and the base worktree, it only allows opening pages under `.proofs/pages` (`open`, `xdg-open`); it does not run dev servers. To get both this and the `--headless` rule in one go, give both flags (that output holds your home folder again, so keep it out of a committed file). For pr-qa in `claude -p`, use `--headless --project`: without the project block its git, install and checkout lines are refused.

**Let the skills save and share work too (optional, never part of `--project`).** Add `--commit` to print the rules for `git add`, `git commit`, `git push -u origin HEAD` (and its larger-buffer form, `git -c http.postBuffer=524288000 push -u origin HEAD`, the retry for a push refused with HTTP 400 on a large pack) and `gh pr create`; it is its own flag because the push and the pull request reach GitHub. It holds no home path and combines with every other flag (`--project --commit`, `--headless --project --commit`). Its `git add *` and `git commit *` rules are broad: `git commit *` also allows `--no-verify` and `--amend`, and a stray `git add .` can stage secrets, which is why the block is opt-in.
<!-- allow-proofs:end -->

## How it's built

Proofs is a small, tested codebase, not just a folder of prompts.

**One page builder for every skill.** Design reviews, copy edits, photo picks, style audits, questions, QA checklists and the working log all come from one builder (`plugin/shared/review_page/`). A skill writes the content as a JSON spec, and the builder makes a single self-contained page with every mechanic built in: decision buttons, variant galleries, a sticky tally, saved progress, light and dark themes, and a Copy button that falls back to a selectable text box when the clipboard is blocked. Every page is checked before it's published, and can be clicked through in a real browser (`--smoke`).

**Questions come first.** Anything waiting on you is at the top of the page, above every recap and log entry. The builder enforces it: a page that puts anything above the open questions fails its check.

**Tests and evals.**
- 97 unit and browser tests cover the builder, the exports, the site and the README tiles (`python3 -m unittest discover -s tests`).
- 50 trigger evals check that the right skill fires for a real request, that its nearest sibling doesn't, and that a plain coding request fires none (`claude plugin eval . --ablation none`). The latest run passed 108 of 108 on everyday requests and 42 of 42 on deliberately ambiguous ones.

**Repo checks.**
- `bin/check-skills` holds every skill to the same rules: a description that says when to use it, a version and a changelog.
- `bin/bump-version` bumps the plugin version whenever a commit changes what ships (skills, shared code, references, hooks), so `claude plugin update` sees every release. `bin/install-hooks` runs it, with the other checks, on every commit and merge.
- `bin/privacy-scan` blocks private names and details from ever reaching a public commit, since the examples come from real projects.

## FAQ

<details>
<summary>Do I need anything besides Claude Code?</summary>

<br>

Review pages are published as Claude artifacts when you have them, and open in your browser otherwise. Beyond that, a few skills need small extras:

- **Python 3** for todos and pr-qa (their scripts use only the standard library).
- **`gh` (the GitHub CLI) or a GitHub token** for pr-qa.
- **Node and Playwright** for visual-qa and for screenshots.
- **Superpowers** is optional. review-cycle uses it when it is installed and works without it.

</details>

<details>
<summary>Will these work in my stack?</summary>

<br>

Any stack. The pages are plain HTML, and each skill asks your project how it starts, tests and deploys instead of assuming. They were built and tested on Rails sites, so reports from other stacks are welcome.

</details>

<details>
<summary>Can I change a skill for my own team?</summary>

<br>

Yes. Fork it, or put your house rules in your own `CLAUDE.md` and the skills will follow them.

</details>

## License

MIT. Made with Claude Code. Improvements welcome. See [LICENSE](LICENSE).
