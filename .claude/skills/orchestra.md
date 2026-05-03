# Orchestra — Skills (Global)

> Load this file FIRST before opening any skill file.
> Read the index, pick only what the current task needs. Never load all files blindly.

## Global Skills Index

| File | Load when… |
|------|------------|
| [builder.md](builder.md) | Initial scaffolding, boilerplate setup, installing skills/rules |
| [database.md](database.md) | DB operations, query patterns, schema design, seeding |
| [docker.md](docker.md) | Docker service setup, multi-container compose, healthchecks |
| [ui-ux.md](ui-ux.md) | Applying design tokens, theme setup, design system integration |

---

## 🛠️ Skill Creator — Cara Membuat Skill Baru

> ⚠️ **WAJIB**: Setiap kali diminta membuat, merevisi, atau mengoptimalkan sebuah skill, baca dan ikuti panduan ini terlebih dahulu.

**File utama:** [skill-creator/SKILL.md](skill-creator/SKILL.md)

Skill creator menyediakan alur lengkap untuk membuat skill baru dari awal hingga siap pakai:

| Tahap | Deskripsi |
|-------|-----------|
| **Capture Intent** | Pahami tujuan skill, kapan trigger, dan format output yang diharapkan |
| **Write SKILL.md** | Buat YAML frontmatter (`name`, `description`) + instruksi markdown |
| **Test & Eval** | Buat 2–3 test prompt realistis, jalankan, dan review hasilnya |
| **Iterate** | Perbaiki skill berdasarkan feedback, ulangi sampai memuaskan |
| **Optimize Description** | Jalankan description optimizer agar skill ter-trigger dengan akurat |

### Struktur folder skill yang benar

```
skill-name/
├── SKILL.md             ← wajib (YAML frontmatter + instruksi)
├── agents/              ← instruksi untuk subagent khusus (opsional)
├── references/          ← dokumen referensi yang di-load saat dibutuhkan
├── assets/              ← template, icon, file output
└── scripts/             ← script untuk tugas repetitif/deterministik
```

### Sub-files skill-creator yang tersedia

| File | Gunakan saat… |
|------|---------------|
| [skill-creator/agents/grader.md](skill-creator/agents/grader.md) | Evaluasi assertion terhadap output test |
| [skill-creator/agents/comparator.md](skill-creator/agents/comparator.md) | Blind A/B comparison antara dua versi skill |
| [skill-creator/agents/analyzer.md](skill-creator/agents/analyzer.md) | Analisis mengapa satu versi lebih baik dari versi lain |
| [skill-creator/references/schemas.md](skill-creator/references/schemas.md) | Schema JSON untuk evals.json, grading.json, benchmark.json |
| [skill-creator/assets/eval_review.html](skill-creator/assets/eval_review.html) | Template HTML untuk review eval set (description optimization) |

---

## Platform Skills (populated after init)

Open the platform orchestra first — it will guide you to the correct `{ttype}` subfolder.

| Platform | When to load | Orchestra |
|----------|-------------|-----------|
| Web | Any frontend web implementation | [web/orchestra.md](web/orchestra.md) |
| Backend | Any backend implementation | [backend/orchestra.md](backend/orchestra.md) |
| Mobile | Any mobile implementation | [mobile/orchestra.md](mobile/orchestra.md) |

> Each platform orchestra lists available `{ttype}` subfolders and links to their specific orchestras.
> If a platform folder has no `{ttype}` subfolder yet (only `.gitkeep`), skip it.
