# Rules for AI coding tools in tiktok-mp3

The UI uses the **Baseline** design system (https://github.com/gbbowers/baseline).

- Follow Baseline's `AGENTS.md` for all UI work: tokens instead of literal values, `bl-` components first,
  one Primary button per view, GAIWA messaging (text stays grey; `role="alert"` only for Alert), and
  Phosphor Light icons from the sprite.
- `src/tiktok_mp3/static/baseline/` is a **copy** made by `scripts/sync-baseline.sh`. Don't edit it here.
  Change Baseline itself, rebuild it, then re-sync.
- App-specific CSS lives in the `<style>` block of `src/tiktok_mp3/static/index.html` and covers layout only.
  If you need a value that no token provides, say so rather than inventing one.
