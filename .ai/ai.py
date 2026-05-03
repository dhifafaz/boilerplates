"""
ai.py -- AI Agent CLI Wrapper (Embedded • Bilingual • Rich)

Run without arguments to enter the interactive wizard:
    python .ai

Session state  → .ai-session.json   (gitignored)
Session history → .ai-sessions.json (gitignored)
Settings        → .ai-config.json   (gitignored)
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# ── Paths ──────────────────────────────────────────────────────────────────────
AI_DIR          = Path(__file__).parent          # .ai/
ROOT            = AI_DIR.parent                  # repo root
STATE_FILE      = AI_DIR / ".ai-session.json"
SESSIONS_FILE   = AI_DIR / ".ai-sessions.json"
CONFIG_FILE     = AI_DIR / ".ai-config.json"
AGENT_REQUEST   = ROOT / "apps" / "agent-request.json"
PLAN_DIR        = ROOT / "plan"
CHANGELOG_DIR   = PLAN_DIR / "changelog"
CLAUDE_DIR      = ROOT / ".claude"               # rules, skills, agents, commands

# ── Scaffold paths (merged from .builder) ──────────────────────────────────────
APPS_DIR             = ROOT / "apps"
TEMPLATES_JSON       = AI_DIR / "templates.json"          # registry of remote templates
TEMPLATE_DIR         = AI_DIR / "template"                # local starter templates
TEMPLATE_CLAUDE_DIR  = AI_DIR / ".claude-brains"          # per-template skills & rules

# Maps template name → (template_type, platform_folder)
_TEMPLATE_META: dict[str, tuple[str, str]] = {
    "web-reactjs":    ("reactjs", "web"),
    "web-nextjs":     ("nextjs",  "web"),
    "be-python":      ("python",  "backend"),
    "be-rust":        ("rust",    "backend"),
    "mobile-flutter": ("flutter", "mobile"),
}
STACK_OUTPUT: dict[str, str] = {"be": "be-svc", "fe": "web", "mobile": "mobile"}

# ── AI Registry ────────────────────────────────────────────────────────────────
# name → (cli binary, extra_flags_for_non_print_mode)
AI_REGISTRY: dict[str, tuple[str, list[str]]] = {
    "claude": ("claude", []),
    "openclaude": ("openclaude", []),
    "codex": ("codex", []),
    "gemini": ("gemini", ["-p"]),
    "copilot": ("gh", ["copilot", "suggest", "-t", "shell"]),
}


# ── i18n ───────────────────────────────────────────────────────────────────────

_lang: str = "en"
_config: dict = {}

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        # ── Main menu ──
        "menu_open": "Open AI Session",
        "menu_resume": "Resume Session",
        "menu_close": "Close AI Session",
        "menu_hydrate": "Hydrate  — load project context",
        "menu_plan": "Plan Management  — blueprint, features & changelog",
        "menu_atomize": "Atomize  — Figma to Design System",
        "menu_switch": "Switch Design System",
        "menu_execute": "Execute Custom Command",
        "menu_settings": "Settings",
        "menu_exit": "Exit",
        "menu_back": "Back",
        # ── Plan sub-menu ──
        "plan_setup": "Setup Plan  — blueprint & roadmap (quick start)",
        "plan_create_blueprint": "Create Blueprint  — plan/00-blueprint.md",
        "plan_edit_blueprint": "Edit Blueprint  — plan/00-blueprint.md",
        "plan_create_roadmap": "Create Roadmap  — plan/01-roadmap.md",
        "plan_edit_roadmap": "Edit Roadmap  — plan/01-roadmap.md",
        "plan_create_feat": "Create Feature  — scaffold feat-<name>/ folder",
        "plan_revise_feat": "Revise Feature  — overview / web / backend / mobile",
        "plan_execute_feat": "Execute Feature  — run implementation for a feature",
        "plan_create_bug": "Create Bug  — plan/bugs/fix-<name>.md",
        "plan_edit_bug": "Edit Bug  — plan/bugs/fix-<name>.md",
        # ── Plan descriptions ──
        "plan_desc_setup": "One-shot quick start: generates blueprint, roadmap & changelog folders",
        "plan_desc_blueprint_c": "Define project from scratch — stack table, features list, directory structure",
        "plan_desc_blueprint_e": "Update existing blueprint to reflect current decisions & scope changes",
        "plan_desc_roadmap_c": "Generate feature checklist with active sprint, backlog & bugs sections",
        "plan_desc_roadmap_e": "Tick off done items, reorder backlog, sync with current progress",
        "plan_desc_feat_c": "Scaffold feat-<name>/ with overview, web, backend & mobile plan files",
        "plan_desc_feat_r": "Revise one aspect of an existing feature (overview / web / backend / mobile)",
        "plan_desc_bug_c": "Scaffold plan/bugs/fix-<name>.md",
        "plan_desc_bug_e": "Update an existing bug plan",
        # ── Settings ──
        "settings_title": "Settings",
        "settings_language": "Language",
        "settings_saved": "Settings saved.",
        # ── Chat ──
        "chat_you": "You",
        "chat_exit_hint": "Type  /exit  to return to the main menu",
        "chat_ai_thinking": "Thinking…",
        "chat_session_label": "Session",
        "chat_history_label": "recent history",
        "chat_goodbye": "Returned to menu. You can resume this session anytime.",
        "chat_tool_use": "Using",
        # ── Status ──
        "status_active": "ACTIVE",
        "status_no_session": "NO ACTIVE SESSION",
        # ── Prompts / questions ──
        "ask_session_title": "Session title (e.g. 'auth feature'): ",
        "ask_select_ai": "Select AI:",
        "ask_proceed": "Proceed? [Y/n]: ",
        "ask_close_confirm": "Close this session? [y/N]: ",
        "ask_feat_name": "Feature name (without 'feat-' prefix): ",
        "ask_bug_name": "Bug short name (without 'fix-' prefix): ",
        "ask_figma_url": "Figma URL: ",
        "ask_custom_prompt": "Prompt: ",
        "ask_plan_context": "AI guidance / focus (optional, Enter to skip): ",
        "ask_plan_brief": "Describe the project — what to build, stack, main features: ",
        "ask_plan_brief_feat": "Describe this feature — goal, scope, key behaviour: ",
        "ask_bug_brief": "Describe the bug — reproduction, goals: ",
        "err_brief_required": "Description is required. Please enter at least a short summary.",
        "ask_platform": "Platform:",
        "ask_aspect": "Aspect to revise:",
        "ask_select_session": "Select session to resume:",
        "ask_resume_confirm": "Resume this session? [Y/n]: ",
        "press_enter": "Press Enter to continue",
        # ── Info ──
        "info_feat_scaffolded": "Feature folder scaffolded:",
        "info_bug_scaffolded": "Bug file scaffolded:",
        "info_no_sessions": "No previous sessions found.",
        "info_session_exists": "A session is already active — close it first.",
        "info_hydrating": "Sending project context to AI…",
        "info_cancelled": "Cancelled.",
        "info_prompt_preview": "Prompt preview",
        "info_session_opened_external": "Session opened in a separate terminal.",
        # ── Errors ──
        "err_no_session": "No AI session is open. Select 'Open AI Session' from the menu.",
        "err_ai_open": "'{ai}' is already open. Close it first.",
        "err_ai_missing": "'{binary}' is not installed or not in PATH.",
        "err_ai_active": "'{ai}' is not the active AI. Currently active: {active}",
        "err_bad_aspect": "Unknown aspect '{aspect}'. Choose from: {choices}",
        "err_feat_missing": "Feature folder not found: {path}",
        "err_bug_missing": "Bug file not found: {path}",
        "err_timeout": "AI request timed out (300 s).",
        "err_generic": "Error",
        # ── Screen subtitles ──
        "sub_open": "Open AI Session",
        "sub_resume": "Resume Session",
        "sub_close": "Close AI Session",
        "sub_hydrate": "Hydrate — Load Project Context",
        "sub_setup_plan": "Setup Plan",
        "sub_blueprint_c": "Create Blueprint",
        "sub_blueprint_e": "Edit Blueprint",
        "sub_roadmap_c": "Create Roadmap",
        "sub_roadmap_e": "Edit Roadmap",
        "sub_feat_c": "Create Feature",
        "sub_feat_r": "Revise Feature",
        "sub_feat_x": "Execute Feature",
        "sub_bug_c": "Create Bug",
        "sub_bug_e": "Edit Bug",
        "sub_atomize": "Atomize — Figma to Design System",
        "sub_switch": "Switch Design System",
        "sub_execute": "Execute Custom Command",
        "sub_plan_mgmt": "Plan Management",
        # ── Scaffold menu ──
        "menu_scaffold": "Scaffold  — templates, apps & AI brains",
        "scaffold_list": "List Templates",
        "scaffold_init": "Init App  — Base-Project (Boilerplate), Skills & Rules",
        "scaffold_init_skills": "Init Skills  — install skills to .claude/skills/<platform>/<type>/",
        "scaffold_init_rules": "Init Rules  — install rules to .claude/rules/<platform>/<type>/",
        "scaffold_init_design": "Init Design System  — install design system to design/<platform>/<theme>/",
        "scaffold_setup": "Setup App  — install dependencies",
        "scaffold_run": "Run App  — start dev server",
        "sub_scaffold": "Scaffold",
        "ask_app_name": "App name (under apps/): ",
        "ask_template": "Template name (e.g. web-reactjs, be-python): ",
        # ── Switch Theme ──
        "menu_switch_theme": "Switch Theme  — apply design-system tokens to app variables.css",
        "sub_switch_theme": "Switch Theme",
        "ask_ds_type": "Design system (tactical / fusion): ",
        "ask_app_target": "Select app to apply theme to:",
        "err_app_not_found": "App '{name}' not found in apps/. Run Init App first.",
        "err_ds_not_found": "Design system '{ds}' not found at {path}.",
        "err_no_vars_css": "variables.css not found in '{app}'. Unsupported boilerplate.",
        "info_theme_done": "Theme applied! variables.css updated → apps/{app}/",
    },
    "id": {
        # ── Main menu ──
        "menu_open": "Buka Sesi AI",
        "menu_resume": "Lanjutkan Sesi",
        "menu_close": "Tutup Sesi AI",
        "menu_hydrate": "Hydrate  — muat konteks proyek",
        "menu_plan": "Manajemen Plan  — blueprint, fitur & changelog",
        "menu_atomize": "Atomize  — Figma ke Design System",
        "menu_switch": "Ganti Design System",
        "menu_execute": "Jalankan Perintah Kustom",
        "menu_settings": "Pengaturan",
        "menu_exit": "Keluar",
        "menu_back": "Kembali",
        # ── Plan sub-menu ──
        "plan_setup": "Setup Plan  — blueprint & roadmap (mulai cepat)",
        "plan_create_blueprint": "Buat Blueprint  — plan/00-blueprint.md",
        "plan_edit_blueprint": "Edit Blueprint  — plan/00-blueprint.md",
        "plan_create_roadmap": "Buat Roadmap  — plan/01-roadmap.md",
        "plan_edit_roadmap": "Edit Roadmap  — plan/01-roadmap.md",
        "plan_create_feat": "Buat Fitur  — buat folder feat-<nama>/",
        "plan_revise_feat": "Revisi Fitur  — overview / web / backend / mobile",
        "plan_execute_feat": "Eksekusi Fitur  — jalankan implementasi untuk suatu fitur",
        "plan_create_bug": "Buat Bug  — plan/bugs/fix-<nama>.md",
        "plan_edit_bug": "Edit Bug  — plan/bugs/fix-<nama>.md",
        # ── Plan descriptions ──
        "plan_desc_setup": "Mulai cepat: buat blueprint, roadmap & folder changelog sekaligus",
        "plan_desc_blueprint_c": "Definisi proyek dari nol — tabel stack, daftar fitur, struktur direktori",
        "plan_desc_blueprint_e": "Perbarui blueprint sesuai keputusan & perubahan scope saat ini",
        "plan_desc_roadmap_c": "Buat daftar fitur dengan seksi sprint aktif, backlog & bugs",
        "plan_desc_roadmap_e": "Centang item selesai, urutkan ulang backlog, sinkron progress",
        "plan_desc_feat_c": "Buat folder feat-<nama>/ berisi file plan overview, web, backend & mobile",
        "plan_desc_feat_r": "Revisi satu aspek fitur yang sudah ada (overview / web / backend / mobile)",
        "plan_desc_bug_c": "Buat kerangka plan/bugs/fix-<nama>.md",
        "plan_desc_bug_e": "Perbarui file plan bug yang sudah ada",
        # ── Settings ──
        "settings_title": "Pengaturan",
        "settings_language": "Bahasa",
        "settings_saved": "Pengaturan tersimpan.",
        # ── Chat ──
        "chat_you": "Kamu",
        "chat_exit_hint": "Ketik  /exit  untuk kembali ke menu utama",
        "chat_ai_thinking": "Sedang berpikir…",
        "chat_session_label": "Sesi",
        "chat_history_label": "riwayat terakhir",
        "chat_goodbye": "Kembali ke menu. Kamu bisa melanjutkan sesi ini kapan saja.",
        "chat_tool_use": "Menggunakan",
        # ── Status ──
        "status_active": "AKTIF",
        "status_no_session": "TIDAK ADA SESI AKTIF",
        # ── Prompts / questions ──
        "ask_session_title": "Judul sesi (contoh: 'fitur auth'): ",
        "ask_select_ai": "Pilih AI:",
        "ask_proceed": "Lanjutkan? [Y/n]: ",
        "ask_close_confirm": "Tutup sesi ini? [y/N]: ",
        "ask_feat_name": "Nama fitur (tanpa awalan 'feat-'): ",
        "ask_bug_name": "Nama pendek bug (tanpa awalan 'fix-'): ",
        "ask_figma_url": "URL Figma: ",
        "ask_custom_prompt": "Perintah: ",
        "ask_plan_context": "Panduan / fokus untuk AI (opsional, Enter untuk lewati): ",
        "ask_plan_brief": "Deskripsikan proyeknya — apa yang dibangun, stack, fitur utama: ",
        "ask_plan_brief_feat": "Deskripsikan fitur ini — tujuan, scope, behaviour utama: ",
        "ask_bug_brief": "Deskripsikan bug ini — cara reproduksi, tujuan: ",
        "err_brief_required": "Deskripsi wajib diisi. Masukkan minimal ringkasan singkat.",
        "ask_platform": "Platform:",
        "ask_aspect": "Aspek yang akan direvisi:",
        "ask_select_session": "Pilih sesi untuk dilanjutkan:",
        "ask_resume_confirm": "Lanjutkan sesi ini? [Y/n]: ",
        "press_enter": "Tekan Enter untuk melanjutkan",
        # ── Info ──
        "info_feat_scaffolded": "Folder fitur telah dibuat:",
        "info_bug_scaffolded": "File bug telah dibuat:",
        "info_no_sessions": "Tidak ada sesi sebelumnya.",
        "info_session_exists": "Sesi sudah aktif — tutup terlebih dahulu.",
        "info_hydrating": "Mengirim konteks proyek ke AI…",
        "info_cancelled": "Dibatalkan.",
        "info_prompt_preview": "Pratinjau prompt",
        "info_session_opened_external": "Sesi telah dibuka di terminal terpisah.",
        # ── Errors ──
        "err_no_session": "Tidak ada sesi AI yang aktif. Pilih 'Buka Sesi AI' dari menu.",
        "err_ai_open": "'{ai}' sudah aktif. Tutup dulu sebelum membuka yang baru.",
        "err_ai_missing": "'{binary}' tidak terinstal atau tidak ada di PATH.",
        "err_ai_active": "'{ai}' bukan AI aktif. Aktif saat ini: {active}",
        "err_bad_aspect": "Aspek '{aspect}' tidak dikenal. Pilih dari: {choices}",
        "err_feat_missing": "Folder fitur tidak ditemukan: {path}",
        "err_bug_missing": "File bug tidak ditemukan: {path}",
        "err_timeout": "Permintaan ke AI habis waktu (300 detik).",
        "err_generic": "Error",
        # ── Screen subtitles ──
        "sub_open": "Buka Sesi AI",
        "sub_resume": "Lanjutkan Sesi",
        "sub_close": "Tutup Sesi AI",
        "sub_hydrate": "Hydrate — Muat Konteks Proyek",
        "sub_setup_plan": "Setup Plan",
        "sub_blueprint_c": "Buat Blueprint",
        "sub_blueprint_e": "Edit Blueprint",
        "sub_roadmap_c": "Buat Roadmap",
        "sub_roadmap_e": "Edit Roadmap",
        "sub_feat_c": "Buat Fitur",
        "sub_feat_r": "Revisi Fitur",
        "sub_bug_c": "Buat Bug",
        "sub_bug_e": "Edit Bug",
        "sub_atomize": "Atomize — Figma ke Design System",
        "sub_switch": "Ganti Design System",
        "sub_execute": "Jalankan Perintah Kustom",
        "sub_plan_mgmt": "Manajemen Plan",
        # ── Scaffold menu ──
        "menu_scaffold": "Scaffold  — template, app & AI brains",
        "scaffold_list": "Daftar Template",
        "scaffold_init": "Init App  — Base-Project (Boilerplate), Skills dan Rules",
        "scaffold_init_skills": "Init Skills  — install skills ke .claude/skills/<platform>/<type>/",
        "scaffold_init_rules": "Init Rules  — install rules ke .claude/rules/<platform>/<type>/",
        "scaffold_init_design": "Init Design System  — install design system ke design/<platform>/<theme>/",
        "scaffold_setup": "Setup App  — install dependensi",
        "scaffold_run": "Jalankan App  — mulai dev server",
        "sub_scaffold": "Scaffold",
        "ask_app_name": "Nama app (di bawah apps/): ",
        "ask_template": "Nama template (contoh: web-reactjs, be-python): ",
        # ── Switch Theme ──
        "menu_switch_theme": "Switch Theme  — terapkan token design-system ke variables.css app",
        "sub_switch_theme": "Switch Theme",
        "ask_ds_type": "Design system (tactical / fusion): ",
        "ask_app_target": "Pilih app yang akan diterapkan theme-nya:",
        "err_app_not_found": "App '{name}' tidak ditemukan di apps/. Jalankan Init App terlebih dahulu.",
        "err_ds_not_found": "Design system '{ds}' tidak ditemukan di {path}.",
        "err_no_vars_css": "variables.css tidak ditemukan di '{app}'. Boilerplate tidak didukung.",
        "info_theme_done": "Theme berhasil diterapkan! variables.css diperbarui → apps/{app}/",
    },
}


def t(key: str, **kw) -> str:
    s = STRINGS.get(_lang, STRINGS["en"]).get(key) or STRINGS["en"].get(key, key)
    return s.format(**kw) if kw else s


def load_config() -> dict:
    global _config, _lang
    if CONFIG_FILE.exists():
        try:
            _config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            _config = {}
    _lang = _config.get("language", "en")
    return _config


def save_config() -> None:
    CONFIG_FILE.write_text(
        json.dumps(_config, indent=2, ensure_ascii=False), encoding="utf-8"
    )


# ── Auto-install deps ──────────────────────────────────────────────────────────


def _ensure_deps() -> None:
    for pkg in ("questionary", "rich"):
        try:
            __import__(pkg)
        except ImportError:
            print(f"  [ai] Installing '{pkg}'…")
            subprocess.run(
                [sys.executable, "-m", "pip", "install", pkg, "-q"],
                check=True,
            )


_rich_console = None


def _con():
    """Return a singleton Rich Console."""
    global _rich_console
    if _rich_console is None:
        _ensure_deps()
        from rich.console import Console

        _rich_console = Console()
    return _rich_console


def user_select(title: str, choices: list[str]) -> str:
    _ensure_deps()
    import questionary

    answer = questionary.select(title, choices=choices).ask()
    if answer is None:
        sys.exit("\n[cancelled]")
    return answer


# ── Exception ──────────────────────────────────────────────────────────────────


class AiError(Exception):
    pass


# ── State ──────────────────────────────────────────────────────────────────────


def _load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def _save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _require_open() -> dict:
    state = _load_state()
    if not state.get("active_ai"):
        raise AiError(t("err_no_session"))
    return state


# ── Session History ────────────────────────────────────────────────────────────


def _load_sessions() -> list:
    if SESSIONS_FILE.exists():
        try:
            return json.loads(SESSIONS_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return []


def _save_sessions(sessions: list) -> None:
    SESSIONS_FILE.write_text(json.dumps(sessions, indent=2), encoding="utf-8")


def _create_session(ai: str, title: str = "") -> dict:
    sid = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6]
    session: dict = {
        "id": sid,
        "ai": ai,
        "title": title or ai,
        "started_at": datetime.now().isoformat(),
        "last_used_at": datetime.now().isoformat(),
        "prompts": [],
        "status": "active",
        "claude_session_id": None,
    }
    sessions = _load_sessions()
    sessions.insert(0, session)
    _save_sessions(sessions)
    return session


def _update_session(
    session_id: str | None,
    prompt: str | None = None,
    status: str | None = None,
    claude_session_id: str | None = None,
) -> None:
    if not session_id:
        return
    sessions = _load_sessions()
    for s in sessions:
        if s["id"] == session_id:
            s["last_used_at"] = datetime.now().isoformat()
            if prompt:
                s.setdefault("prompts", []).append(
                    {
                        "text": prompt[:200],
                        "at": datetime.now().isoformat(),
                    }
                )
            if status:
                s["status"] = status
            if claude_session_id:
                s["claude_session_id"] = claude_session_id
            break
    _save_sessions(sessions)


# ── AI Communication ───────────────────────────────────────────────────────────


def _send_to_ai(
    ai: str,
    prompt: str,
    claude_session_id: str | None,
) -> tuple[str, str]:
    """Send *prompt* to *ai*, render the response live, return (text, new_claude_session_id).

    For Claude: uses --output-format stream-json so tool calls and text stream in real-time.
    For others: captures stdout and renders as Markdown.
    """
    _ensure_deps()
    from rich.live import Live
    from rich.markdown import Markdown
    from rich.text import Text
    from rich.panel import Panel
    from rich.spinner import Spinner

    c = _con()
    binary, _extra = AI_REGISTRY[ai]
    resolved = shutil.which(binary)
    if not resolved:
        raise AiError(t("err_ai_missing", binary=binary))

    # ── Claude (streaming) ────────────────────────────────────────────────────
    if ai in ("claude", "openclaude"):
        cmd = [resolved, "--print", "--output-format", "stream-json"]
        if claude_session_id and claude_session_id not in ("", "history"):
            cmd.extend(["--resume", claude_session_id])
        else:
            cmd.extend(["--continue"])
        cmd.append(prompt)

        full_text = ""
        new_sid = claude_session_id or ""

        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                cwd=str(ROOT),
                bufsize=1,
            )

            spinner_text = Text()
            spinner_text.append(t("chat_ai_thinking"), style="bold green dim italic")

            with Live(
                Panel(
                    Spinner("dots", text=spinner_text),
                    border_style="dim",
                    padding=(0, 1),
                ),
                console=c,
                refresh_per_second=12,
                vertical_overflow="visible",
            ) as live:
                for raw in proc.stdout:
                    line = raw.strip()
                    if not line:
                        continue
                    try:
                        ev = json.loads(line)
                        etype = ev.get("type", "")

                        if etype == "system":
                            sid = ev.get("session_id") or ev.get("sessionId", "")
                            if sid:
                                new_sid = sid

                        elif etype == "assistant":
                            for block in ev.get("message", {}).get("content", []):
                                btype = block.get("type", "")
                                if btype == "text":
                                    full_text = block.get("text", "")
                                    if full_text.strip():
                                        live.update(Markdown(full_text))
                                elif btype == "tool_use":
                                    name = block.get("name", "?")
                                    inp = block.get("input", {})
                                    detail = ""
                                    if "file_path" in inp:
                                        detail = f": {inp['file_path']}"
                                    elif "command" in inp:
                                        detail = f": {str(inp['command'])[:60]}"
                                    elif "pattern" in inp:
                                        detail = f": {inp['pattern']}"
                                    tool_txt = Text()
                                    tool_txt.append(
                                        f"  {t('chat_tool_use')} {name}{detail}",
                                        style="dim italic",
                                    )
                                    live.update(tool_txt)

                        elif etype == "result":
                            result_text = ev.get("result", "")
                            if result_text:
                                full_text = result_text
                            sid = ev.get("session_id", "")
                            if sid:
                                new_sid = sid
                            live.update(
                                Markdown(full_text) if full_text.strip() else Text("")
                            )

                    except json.JSONDecodeError:
                        pass  # skip malformed lines

            proc.wait(timeout=10)
            _, stderr = proc.communicate() if proc.poll() is None else ("", "")

            if proc.returncode not in (0, None) and not full_text:
                err = (stderr or "").strip()[:400]
                raise AiError(err or t("err_generic"))

            return full_text, new_sid

        except KeyboardInterrupt:
            try:
                proc.kill()
            except Exception:
                pass
            c.print(f"\n[yellow]{t('info_cancelled')}[/]")
            return full_text, new_sid

        except subprocess.TimeoutExpired:
            proc.kill()
            raise AiError(t("err_timeout"))

    # ── Other AIs (capture + spinner) ────────────────────────────────────────
    cmd = [resolved] + _extra + [prompt]
    with c.status(t("chat_ai_thinking"), spinner="dots"):
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=str(ROOT),
            )
        except subprocess.TimeoutExpired:
            raise AiError(t("err_timeout"))

    out = result.stdout.strip()
    if result.returncode != 0 and not out:
        raise AiError(
            (result.stderr or "").strip()[:400] or t("err_ai_missing", binary=binary)
        )

    if out:
        c.print(Markdown(out))

    return out, ""


# ── One-shot command runner (for menu-driven commands) ─────────────────────────


def _run(state: dict, prompt: str, allowed_tools: list[str] | None = None) -> None:
    """Launch the active AI interactively with *prompt* pre-submitted.

    allowed_tools: if set, passed as --allowedTools to Claude so it cannot
    use any tool outside the list (e.g. plan commands pass ["Read","Write","Edit"]).
    """
    from rich.rule import Rule
    from rich.panel import Panel

    ai = state["active_ai"]
    session_id = state.get("session_id")
    claude_sid = state.get("claude_session_id")

    _update_session(session_id, prompt=prompt)
    c = _con()

    if ai in ("claude", "openclaude"):
        binary = AI_REGISTRY[ai][0]
        resolved = shutil.which(binary)
        if not resolved:
            raise AiError(t("err_ai_missing", binary=binary))

        # Show first line of prompt so user knows what was dispatched
        preview = prompt.splitlines()[0][:120]
        if len(prompt) > 120 or "\n" in prompt:
            preview += "…"
        c.print(
            Panel(
                f"[dim]{preview}[/]",
                title=f"[bold green]{ai.upper()}[/]  [dim]·  {t('chat_exit_hint')}[/]",
                border_style="green",
                padding=(0, 1),
            )
        )

        cmd = [resolved]
        if claude_sid and claude_sid not in ("", "history"):
            cmd.extend(["--resume", claude_sid])

        if allowed_tools:
            cmd.extend(["--tools", ",".join(allowed_tools)])
        cmd.extend(["-p", "--dangerously-skip-permissions"])

        try:
            subprocess.run(
                cmd, cwd=str(ROOT), input=prompt, text=True, encoding="utf-8"
            )
        except KeyboardInterrupt:
            c.print(f"\n[yellow]{t('info_cancelled')}[/]")
        except Exception as e:
            c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")

        c.print(Rule(style="dim"))
        c.print(f"[dim]{t('chat_goodbye')}[/]\n")
        _update_session(session_id)

    else:
        # Non-Claude AIs: capture output and render as Markdown
        c.print(Rule(f"[bold green]{ai.upper()}[/]", style="green"))
        response, new_claude_sid = _send_to_ai(ai, prompt, claude_sid)
        if new_claude_sid and new_claude_sid != claude_sid:
            state["claude_session_id"] = new_claude_sid
            _save_state(state)
            _update_session(session_id, claude_session_id=new_claude_sid)
        c.print(Rule(style="dim"))


# ── Embedded chat loop ─────────────────────────────────────────────────────────


def run_embedded_chat(session_id: str) -> None:
    """Interactive chat loop that runs inside the wrapper terminal."""
    _ensure_deps()
    from rich.rule import Rule
    from rich.panel import Panel
    from rich.text import Text

    sessions = _load_sessions()
    session = next((s for s in sessions if s["id"] == session_id), None)
    if not session:
        raise AiError(f"Session {session_id} not found")

    c = _con()
    ai = session["ai"]
    title = session.get("title") or session_id[:12]
    claude_sid = session.get("claude_session_id")

    _clear()
    c.print(
        Panel(
            f"[bold]{t('chat_session_label')}:[/]  [cyan]{title}[/]   [dim]|[/]   "
            f"[bold green]{ai.upper()}[/]\n"
            f"[dim]{t('chat_exit_hint')}[/]",
            title="[bold]vibe-fs  AI  Chat[/]",
            border_style="cyan",
            padding=(0, 2),
        )
    )

    c.print(Rule(style="dim"))

    binary, _ = AI_REGISTRY[ai]
    resolved = shutil.which(binary)
    if not resolved:
        raise AiError(t("err_ai_missing", binary=binary))

    cmd = [resolved]
    if (
        ai in ("claude", "openclaude")
        and claude_sid
        and claude_sid not in ("", "history")
    ):
        cmd.extend(["--resume", claude_sid])

    try:
        subprocess.run(cmd, cwd=str(ROOT))
    except Exception as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")

    _update_session(session_id)

    # Back to menu — keep session active so it can be resumed
    c.print(Rule(style="dim"))
    c.print(f"[dim]{t('chat_goodbye')}[/]\n")
    _pause()


# ── Core commands ──────────────────────────────────────────────────────────────


def _init_claude_session(ai: str) -> str | None:
    """Run claude silently to generate a session ID."""
    binary = AI_REGISTRY[ai][0]
    import shutil

    resolved = shutil.which(binary)
    if not resolved:
        return None

    cmd = [resolved, "-p", "Session initialized.", "--output-format", "json"]
    try:
        import subprocess

        proc = subprocess.run(
            cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8"
        )
        # Find the last valid JSON line
        for line in reversed(proc.stdout.splitlines()):
            if not line.strip():
                continue
            try:
                import json

                ev = json.loads(line)
                sid = ev.get("session_id") or ev.get("sessionId")
                if sid:
                    return sid
            except:
                pass
    except Exception:
        pass
    return None


def cmd_open(ai_name: str, title: str = "") -> dict:
    """Create a new session, update STATE_FILE, return the session dict."""
    ai_key = ai_name.lower()
    if ai_key not in AI_REGISTRY:
        raise AiError(t("err_ai_missing", binary=ai_name))

    binary = AI_REGISTRY[ai_key][0]
    if not shutil.which(binary):
        raise AiError(t("err_ai_missing", binary=binary))

    state = _load_state()
    if state.get("active_ai"):
        raise AiError(t("err_ai_open", ai=state["active_ai"]))

    session = _create_session(ai_key, title or ai_key)

    claude_sid = None
    if ai_key in ("claude", "openclaude"):
        from rich.console import Console

        Console().print("  [dim]Initializing AI session in background...[/]")
        claude_sid = _init_claude_session(ai_key)
        if claude_sid:
            session["claude_session_id"] = claude_sid
            _update_session(session["id"], claude_session_id=claude_sid)

    _save_state(
        {
            "active_ai": ai_key,
            "pid": None,
            "opened_at": datetime.now().isoformat(),
            "session_id": session["id"],
            "claude_session_id": claude_sid,
            "title": title or ai_key,
        }
    )
    return session


def cmd_close() -> None:
    state = _load_state()
    if not state.get("active_ai"):
        raise AiError(t("err_no_session"))
    _update_session(state.get("session_id"), status="closed")
    _save_state({})


def cmd_resume_session(session_id: str) -> dict:
    """Reactivate a previous session, update STATE_FILE, return the session dict."""
    sessions = _load_sessions()
    target = next((s for s in sessions if s["id"] == session_id), None)
    if not target:
        raise AiError(f"Session '{session_id}' not found.")

    ai_key = target["ai"]
    if ai_key not in AI_REGISTRY:
        raise AiError(t("err_ai_missing", binary=ai_key))

    binary = AI_REGISTRY[ai_key][0]
    if not shutil.which(binary):
        raise AiError(t("err_ai_missing", binary=binary))

    state = _load_state()
    if state.get("active_ai"):
        raise AiError(t("info_session_exists"))

    target["status"] = "active"
    target["last_used_at"] = datetime.now().isoformat()
    _save_sessions(sessions)

    _save_state(
        {
            "active_ai": ai_key,
            "pid": None,
            "opened_at": datetime.now().isoformat(),
            "session_id": session_id,
            "claude_session_id": target.get("claude_session_id"),
            "title": target.get("title", ai_key),
        }
    )
    return target


def cmd_hydrate() -> None:
    state = _require_open()

    def _rel(path: str) -> str | None:
        return path if (ROOT / path).exists() else None

    # Priority 1 — SSOT + core rules (always mandatory)
    p1 = [
        _rel("apps/agent-request.json"),
        _rel("CLAUDE.md"),
    ]

    # Priority 2 — Orchestra indexes
    p2 = [
        _rel(".claude/rules/orchestra.md"),
        _rel(".claude/skills/orchestra.md"),
    ]

    # Priority 3 — Platform orchestra (dynamically discover installed ttype orchestras)
    p3 = [
        path
        for platform in ("web", "backend", "mobile")
        for ftype in ("rules", "skills")
        for path in _find_platform_orchestras(ftype, platform)
    ]

    # Priority 4 — Design system
    p4 = [_rel(".claude/rules/design-system.md")]

    # Priority 5 — Project state
    p5 = [
        f
        for f in [
            _rel("plan/01-roadmap.md"),
            _rel("apps/agent-memory.json"),
            _rel("apps/orchestra.md"),
        ]
        if f
    ]

    def _section(title: str, files: list) -> list[str]:
        valid = [f for f in files if f]
        if not valid:
            return []
        lines = [f"", f"── {title} ──"]
        for f in valid:
            lines.append(f"  Read: {f}")
        return lines

    body: list[str] = [
        "HYDRATE — read every file below IN ORDER using the Read tool.",
        "Do NOT generate code, answer questions, or take any action until ALL files are loaded.",
        "",
        "If a file is missing, skip it and continue to the next.",
    ]
    body += _section("PRIORITY 1 · SSOT + Core Rules (mandatory)", p1)
    body += _section("PRIORITY 2 · Orchestra Indexes", p2)
    if p3:
        body += _section("PRIORITY 3 · Platform Orchestra", p3)
    body += _section("PRIORITY 4 · Design System", p4)
    if p5:
        body += _section("PRIORITY 5 · Project State", p5)

    body += [
        "",
        "After reading ALL files, reply with a concise structured summary:",
        "  • Stack        — backend / frontend / mobile (from agent-request.json)",
        "  • Design system — template in use",
        "  • Active sprint — current features in progress (from roadmap)",
        "  • Open bugs    — list from plan/bugs/ if any exist",
        "  • Last session — pending tasks from agent-memory.json (if present)",
        "  • Key rules    — top constraints to apply for this session",
        "",
        "Then await the next instruction.",
    ]

    _run(state, "\n".join(body))


def _write_brief(context: str) -> Path:
    """Write context to .ai/.plan-brief.md and return the path."""
    brief_file = ROOT / ".ai" / ".plan-brief.md"
    brief_file.write_text(context, encoding="utf-8")
    return brief_file


def cmd_setup_plan() -> None:
    """Trigger full 3-phase setup-plan flow (Phase 0 → 1 → 2) as defined in sprint-planning.md SOP.

    The wrapper only prepares the folder skeleton. The AI drives the entire interactive
    intake → refine → execute flow — the user must NOT be asked for a brief here.
    """
    state = _require_open()

    # ── Pre-scaffold folder skeleton (idempotent) ──────────────────────────────
    CHANGELOG_DIR.mkdir(parents=True, exist_ok=True)
    for fname in ("web.md", "backend.md", "mobile.md"):
        fpath = CHANGELOG_DIR / fname
        if not fpath.exists():
            label = fname.replace(".md", "").capitalize()
            fpath.write_text(
                f"# Changelog — {label}\n\n"
                "_AI appends a dated entry here after every change on this platform._\n\n"
                "<!-- Format: ## YYYY-MM-DD — <title> followed by bullet points -->\n",
                encoding="utf-8",
            )
    for sub in ("active", "archive", "backlog", "bugs", "brief"):
        (PLAN_DIR / sub).mkdir(parents=True, exist_ok=True)

    # ── Detect active platforms (SOP §1A / §2A) ────────────────────────────────
    active_platforms = _detect_active_platforms()
    platforms_str = ", ".join(active_platforms) if active_platforms else "(none yet — apps/ not scaffolded)"

    # ── Read sprint-planning.md SOP if available ───────────────────────────────
    sop_file = CLAUDE_DIR / "rules" / "sprint-planning.md"
    sop_content = sop_file.read_text(encoding="utf-8") if sop_file.exists() else ""

    # ── Check existing plan files ──────────────────────────────────────────────
    blueprint = PLAN_DIR / "00-blueprint.md"
    roadmap   = PLAN_DIR / "01-roadmap.md"
    existing_note = ""
    if blueprint.exists() or roadmap.exists():
        existing_note = (
            "⚠️  EXISTING FILES DETECTED:\n"
            + (f"  - plan/00-blueprint.md (exists)\n" if blueprint.exists() else "")
            + (f"  - plan/01-roadmap.md (exists)\n" if roadmap.exists() else "")
            + "Check what exists before overwriting. If files already have content, "
            "ask the user whether to update or start fresh.\n\n"
        )

    ref_block = _ref_context_block("all")

    prompt = (
        ref_block
        + existing_note
        + f"ACTIVE_PLATFORMS (detected from apps/) = [{platforms_str}]\n"
        "Only generate plan tasks and sprint platform subfolders for these platforms.\n\n"
        + "━━━ /setup-plan — FOLLOW THIS SOP EXACTLY ━━━\n"
        "You must execute the 3-phase intake-refine-execute flow below. "
        "Never generate plan files without completing Phase 0 and Phase 1 first.\n\n"
        + (sop_content if sop_content else (
            "## PHASE 0 — INTAKE\n"
            "Present the intake form to the user and WAIT for their answers:\n"
            "  1. Kamu lagi bangun apa?\n"
            "  2. Target user-nya siapa?\n"
            "  3. Fitur utama apa saja?\n"
            "  4. Backend preference? (Rust/Axum | Python/FastAPI | Belum tau)\n"
            "  5. Ada constraint atau requirement khusus?\n"
            "HARD STOP — do not continue until user answers.\n\n"
            "## PHASE 1 — REFINE\n"
            "Synthesize input into a polished brief. Show it to the user. "
            "HARD STOP — wait for CONFIRM or corrections.\n\n"
            "## PHASE 2 — EXECUTE\n"
            "Only after CONFIRM: write 00-blueprint.md (NON-TECHNICAL), "
            "01-roadmap.md (fase-based), and scaffold sprint folders to plan/backlog/."
        ))
    )
    _run(state, prompt, _PLAN_TOOLS)


_PLAN_TOOLS = ["Read", "Write", "Edit"]


def _plan_guard(files: list[str]) -> str:
    """Return a hard constraint block to place at the START of every plan prompt."""
    listed = "\n".join(f"  - {f}" for f in files)
    return (
        "🚫 STRICT SCOPE — READ THIS FIRST:\n"
        "This is a DOCUMENTATION-ONLY task. You are writing plan files, NOT building an application.\n"
        "DO NOT over-deliver. You must ONLY write to the exact files listed below.\n"
        "DO NOT generate any other files (like roadmap, active features, or backlog) if they are not in the list.\n"
        f"Files you are ALLOWED to create/edit:\n"
        f"{listed}\n\n"
    )


def _detect_active_platforms() -> list[str]:
    """Scan apps/ folder to detect initialized platforms per SOP sprint-planning.md.

    Mapping (SOP §1A):
      apps/be/ OR apps/be-svc/  → backend
      apps/web/                 → web
      apps/mobile/              → mobile
    """
    platforms: list[str] = []
    if not APPS_DIR.exists():
        return platforms
    if (APPS_DIR / "be").exists() or (APPS_DIR / "be-svc").exists():
        platforms.append("backend")
    if (APPS_DIR / "web").exists():
        platforms.append("web")
    if (APPS_DIR / "mobile").exists():
        platforms.append("mobile")
    return platforms


def _brief_prefix(context: str, file_label: str = "project brief") -> str:
    """Return a brief instruction block that tells Claude to read the brief and write plan docs only."""
    return (
        f"The user has already confirmed this action. "
        f"Use the Read tool to read `.ai/.plan-brief.md` — it contains the {file_label}. "
        f"After reading it, proceed with the task below.\n"
        f"Do NOT ask for confirmation. Do NOT generate any source code or project files.\n\n"
    )


def _aspect_to_platform(aspect: str) -> str:
    """Map feat aspect name to platform key for _ref_context_block."""
    return "all" if aspect == "overview" else aspect


def _ref_context_block(aspect: str) -> str:
    """
    Build a reference-loading preamble for plan and execute prompts.

    aspect: 'web' | 'backend' | 'mobile' | 'all'

    Instructs the AI to load in order:
      1. Global orchestra indexes  (.ai-brains/rules/ + skills/)
      2. Platform-specific orchestra (rules + skills per aspect)
      3. Existing app code as mandatory pattern reference (apps/web, apps/be-svc, apps/mobile)
    """

    def _has(p: str) -> bool:
        return (ROOT / p).exists()

    _platform_app_dirs: dict[str, list[str]] = {
        "web":     ["apps/web"],
        "backend": ["apps/be-svc", "apps/be"],
        "mobile":  ["apps/mobile"],
    }

    platforms = (
        list(_platform_app_dirs.keys())
        if aspect == "all"
        else ([aspect] if aspect in _platform_app_dirs else [])
    )

    lines: list[str] = [
        "━━━ REFERENCE LOADING — Read IN ORDER before writing anything ━━━",
        "",
        "STEP 1 — Global orchestra (mandatory):",
        f"  {'Read' if _has('.claude/rules/orchestra.md') else 'MISSING'}: .claude/rules/orchestra.md",
        f"  {'Read' if _has('.claude/skills/orchestra.md') else 'MISSING'}: .claude/skills/orchestra.md",
    ]

    if platforms:
        lines += [
            "",
            "STEP 2 — Platform orchestra (read what exists, skip what does not):",
        ]
        for p in platforms:
            r_paths = _find_platform_orchestras("rules", p)
            s_paths = _find_platform_orchestras("skills", p)
            if r_paths or s_paths:
                lines.append(f"  [{p.upper()}]")
            for path in r_paths:
                lines.append(f"    Read: {path}")
            for path in s_paths:
                lines.append(f"    Read: {path}")

    app_refs: list[str] = []
    for p in platforms:
        for d in _platform_app_dirs[p]:
            if _has(d):
                app_refs.append(
                    f"  Study: {d}/  ← follow existing code patterns exactly (mandatory)"
                )
                break

    if app_refs:
        lines += [
            "",
            "STEP 3 — App code reference (mandatory — study before writing any code):",
        ]
        lines += app_refs
    else:
        lines += [
            "",
            "STEP 3 — App code reference:",
            "  (apps/ not scaffolded yet — rely on rules/skills only)",
        ]

    lines += [
        "",
        "Do NOT write code or plan content until all available files above are read.",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
    ]

    return "\n".join(lines) + "\n\n"


def cmd_create_blueprint(context: str = "") -> None:
    state = _require_open()
    if context:
        _write_brief(context)
    today = datetime.now().strftime("%Y-%m-%d")
    prompt = (
        _ref_context_block("all")
        + _plan_guard(["plan/00-blueprint.md"])
        + (_brief_prefix(context) if context else "")
        + f"Write the project blueprint at `plan/00-blueprint.md`.\n\n"
        "⚠️  THIS IS A NON-TECHNICAL DOCUMENT. It must be readable by non-technical stakeholders "
        "(product owners, clients, founders).\n"
        "DO NOT include: tech stack names, database schema, API endpoints, code blocks, library names, "
        "directory structure, or any technical jargon.\n\n"
        f"Use this exact template structure (date: {today}):\n"
        "  1. Latar Belakang & Masalah — pain points in plain language\n"
        "  2. Solusi — what the product does, in plain language + tagline\n"
        "  3. Target Pengguna — table: Segmen | Deskripsi\n"
        "  4. Aktor & Peran — table: Aktor | Peran dalam Sistem (business-level, not class diagrams)\n"
        "  5. Fitur Utama — plain language descriptions per feature, no technical terms\n"
        "  6. Alur Penggunaan — plain step-by-step flows (no code blocks)\n"
        "  7. Entitas Data Utama — table: Entitas | Deskripsi (conceptual objects, no schema/types)\n"
        "  8. Yang Tidak Termasuk (Scope MVP) — bullet list of non-goals\n"
        "  9. Ukuran Keberhasilan — table: Indikator | Target\n"
        "  10. Risiko & Antisipasi — table: Risiko | Antisipasi\n"
        "  11. Rencana Pengembangan — SA-level: capabilities per phase, actors served, "
        "business processes enabled, data managed, kriteria selesai\n\n"
        "Print a summary when done."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_edit_blueprint(context: str = "") -> None:
    state = _require_open()
    focus = f"User focus: {context}\n\n" if context else ""
    prompt = (
        _ref_context_block("all")
        + _plan_guard(["plan/00-blueprint.md"])
        + focus
        + "Read the current `plan/00-blueprint.md` and update it:\n"
        "  - Preserve the existing structure\n"
        "  - Update sections to reflect the current project state\n"
        "  - Add any new stack decisions or feature scope changes\n\n"
        "Print a summary of what changed."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_create_roadmap(context: str = "") -> None:
    state = _require_open()
    focus = f"User focus: {context}\n\n" if context else ""
    active_platforms = _detect_active_platforms()
    platforms_str = ", ".join(active_platforms) if active_platforms else "(none yet)"
    today = datetime.now().strftime("%Y-%m-%d")
    prompt = (
        _ref_context_block("all")
        + _plan_guard(["plan/01-roadmap.md"])
        + focus
        + f"ACTIVE_PLATFORMS = [{platforms_str}]\n"
        "Only include sprint platform subfolders for detected platforms.\n\n"
        f"Write the project roadmap at `plan/01-roadmap.md` (date: {today}).\n\n"
        "⚠️  This roadmap is SLIGHTLY TECHNICAL — readable by technical leads and product owners.\n"
        "DO NOT include full API specs, database schema details, or code blocks.\n\n"
        "Use this exact structure:\n"
        "  1. Status Proyek — table: Tahap (POC / MVP / Production) | Status (all start as ⏳ Belum Mulai)\n"
        "  2. Ringkasan Fase — table: Fase | Sprint | Target Waktu | Status\n"
        "     Sprint column links to plan/active/sprint-{name}/ or plan/backlog/sprint-{name}/\n"
        "  3. Per-Fase detail (one section per phase):\n"
        "     - Tujuan: what this phase achieves (1 sentence)\n"
        "     - Durasi estimasi\n"
        "     - Sprint: link to sprint folder\n"
        "     - Progress Fase: checkbox list of deliverables (short tech hint allowed)\n"
        "     - Note: fase selesai ketika semua checkbox terceklis\n"
        "  4. Backlog (Belum Dijadwalkan) — table: Sprint | Fitur / Modul | Prioritas\n\n"
        "Cross-reference rules:\n"
        "  - Link sprint folder paths that already exist in plan/backlog/ or plan/active/\n"
        "  - Blueprint (plan/00-blueprint.md) must be consistent with this roadmap\n\n"
        "Print a summary when done."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_edit_roadmap(context: str = "") -> None:
    state = _require_open()
    focus = f"User focus: {context}\n\n" if context else ""
    prompt = (
        _ref_context_block("all")
        + _plan_guard(["plan/01-roadmap.md"])
        + focus
        + "Read the current `plan/01-roadmap.md` and update it:\n"
        "  - Check off completed items\n"
        "  - Move finished features from active sprint to archive if applicable\n"
        "  - Adjust backlog order based on current priorities\n\n"
        "Print a summary of what changed."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_create_feat(feat_name: str, context: str = "") -> None:
    state = _require_open()
    feat_dir = PLAN_DIR / "active" / f"feat-{feat_name}"
    feat_dir.mkdir(parents=True, exist_ok=True)

    stubs = {
        "overview.md": (
            f"# feat-{feat_name} — Overview\n\n"
            "## Status\n\n"
            "| Platform | Status          |\n"
            "|----------|-----------------|\n"
            "| Web      | \U0001f532 Not started  |\n"
            "| Backend  | \U0001f532 Not started  |\n"
            "| Mobile   | \U0001f532 Not started  |\n\n"
            "## Description\n\n_General description of this feature._\n\n"
            "## Goals\n\n- \n\n"
            "## Progress\n\n"
            "### Web\n_Summary of web progress._\n\n"
            "### Backend\n_Summary of backend progress._\n\n"
            "### Mobile\n_Summary of mobile progress._\n"
        ),
        "web.md": f"# feat-{feat_name} — Web (Frontend)\n\n## Technical TODOs\n\n- [ ] \n\n## Notes\n\n",
        "backend.md": f"# feat-{feat_name} — Backend\n\n## Technical TODOs\n\n- [ ] \n\n## Notes\n\n",
        "mobile.md": f"# feat-{feat_name} — Mobile\n\n## Technical TODOs\n\n- [ ] \n\n## Notes\n\n",
    }
    for fname, content in stubs.items():
        p = feat_dir / fname
        if not p.exists():
            p.write_text(content, encoding="utf-8")

    _con().print(
        f"\n  [green]\u2713[/] {t('info_feat_scaffolded')} {feat_dir.relative_to(ROOT)}"
    )

    if context:
        _write_brief(context)
    prompt = (
        _ref_context_block("all")
        + _plan_guard(
            [
                f"plan/active/feat-{feat_name}/overview.md",
                f"plan/active/feat-{feat_name}/web.md",
                f"plan/active/feat-{feat_name}/backend.md",
                f"plan/active/feat-{feat_name}/mobile.md",
                "plan/01-roadmap.md",
            ]
        )
        + (_brief_prefix(context, "feature brief") if context else "")
        + f"Fill in the feature plan documents for 'feat-{feat_name}'.\n\n"
        "Files to populate:\n"
        f"  1. plan/active/feat-{feat_name}/overview.md  — description, goals, cross-platform status\n"
        f"  2. plan/active/feat-{feat_name}/web.md       — frontend TODOs (components, API, state)\n"
        f"  3. plan/active/feat-{feat_name}/backend.md   — backend TODOs (endpoints, models, logic)\n"
        f"  4. plan/active/feat-{feat_name}/mobile.md    — mobile TODOs (screens, widgets, state)\n\n"
        "Also add this feature as a checklist item in plan/01-roadmap.md.\n"
        "Print a summary when done."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_revise_feat(feat_name: str, aspect: str, context: str = "") -> None:
    state = _require_open()
    feat_dir = PLAN_DIR / "active" / f"feat-{feat_name}"
    if not feat_dir.exists():
        raise AiError(t("err_feat_missing", path=str(feat_dir.relative_to(ROOT))))

    aspect_map = {
        "overview": (
            "overview.md",
            "overall description, goals, and cross-platform progress",
        ),
        "web": ("web.md", "web frontend technical TODOs and implementation details"),
        "backend": (
            "backend.md",
            "backend technical TODOs, endpoints, models, and business logic",
        ),
        "mobile": (
            "mobile.md",
            "mobile technical TODOs, screens, and state management",
        ),
    }
    if aspect not in aspect_map:
        raise AiError(t("err_bad_aspect", aspect=aspect, choices=", ".join(aspect_map)))

    fname, description = aspect_map[aspect]
    focus = f"User focus: {context}\n\n" if context else ""
    prompt = (
        _ref_context_block(_aspect_to_platform(aspect))
        + _plan_guard([f"plan/active/feat-{feat_name}/{fname}"])
        + focus
        + f"Revise the {aspect} plan document for feature 'feat-{feat_name}'.\n\n"
        f"File: plan/active/feat-{feat_name}/{fname}\n"
        f"Focus: {description}\n\n"
        "Read the current file first, then update or expand it.\n"
        "Preserve existing structure — add or update, do not remove entries.\n"
        "Print a brief summary of changes."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_execute_feat(feat_name: str, aspect: str, context: str = "") -> None:
    state = _require_open()
    feat_dir = PLAN_DIR / "active" / f"feat-{feat_name}"
    if not feat_dir.exists():
        raise AiError(t("err_feat_missing", path=str(feat_dir.relative_to(ROOT))))

    aspect_map = {
        "web": ("web.md", "web frontend"),
        "backend": ("backend.md", "backend"),
        "mobile": ("mobile.md", "mobile app"),
    }
    if aspect not in aspect_map:
        raise AiError(t("err_bad_aspect", aspect=aspect, choices=", ".join(aspect_map)))

    fname, description = aspect_map[aspect]
    focus = f"User focus: {context}\n\n" if context else ""
    prompt = (
        _ref_context_block(aspect)
        + f"🔨 EXECUTE MODE — Implement the {description} feature.\n"
        f"You MUST write code to the app directory. This is NOT a documentation-only task.\n\n"
        + focus
        + f"Execute the {description} plan for feature 'feat-{feat_name}'.\n\n"
        f"EXECUTION STEPS:\n"
        f"1. Read the plan at `plan/active/feat-{feat_name}/{fname}`.\n"
        f"2. Read `plan/active/feat-{feat_name}/overview.md` for full feature context.\n"
        f"3. Check `apps/agent-request.json` for tech stack details.\n"
        f"4. Implement ALL unchecked TODOs from the plan following the loaded rules and app patterns.\n"
        f"5. Tick off each completed TODO in the plan file (`[ ]` → `[x]`).\n"
        f"6. Append a dated entry to `plan/changelog/{aspect}.md` after all changes.\n"
    )
    _run(state, prompt)


def cmd_create_sprint(sprint_name: str, scope: str = "") -> None:
    state = _require_open()
    sprint_dir = PLAN_DIR / "backlog" / f"sprint-{sprint_name}"
    sprint_dir.mkdir(parents=True, exist_ok=True)

    # ── Detect active platforms (SOP §2D) ──────────────────────────────────
    active_platforms = _detect_active_platforms()
    # If nothing initialized yet, scaffold all 3 so user isn't blocked
    scaffold_platforms = active_platforms if active_platforms else ["backend", "web", "mobile"]

    # ── Scaffold sprint.md (SOP template) ────────────────────────────────
    sprint_md = sprint_dir / "sprint.md"
    if not sprint_md.exists():
        today = datetime.now().strftime("%Y-%m-%d")
        scope_rows = "\n".join(
            f"| {p.capitalize()} | task-001-{{name}} |"
            for p in scaffold_platforms
        )
        sprint_md.write_text(
            f"# \U0001f3c3 Sprint \u2014 {sprint_name}\n\n"
            f"> **Dibuat:** {today} | **Status:** \u23f3 Backlog\n\n"
            "---\n\n## Goals\n\n_Deskripsikan apa yang dihasilkan sprint ini._\n\n"
            "## Scope\n\n"
            f"| Platform | Tasks |\n|---|---|\n{scope_rows}\n\n"
            "## Definition of Done\n\n"
            "- [ ] Semua task di setiap platform selesai (semua TODO terceklis)\n"
            "- [ ] API terintegrasi dengan frontend\n"
            "- [ ] Tidak ada bug blocker\n"
            "- [ ] Roadmap phase checkbox diupdate\n\n"
            "---\n\n"
            f"> **Ref:** [Roadmap](../../01-roadmap.md) | [Blueprint](../../00-blueprint.md)\n",
            encoding="utf-8",
        )

    # ── Scaffold platform task stubs (SOP: only scaffold_platforms) ──────────
    blank_task_tpl = (
        "# Task 001 \u2014 (Blank \u2014 Tasks TBD)\n\n"
        "> **Sprint:** sprint-{sn} | **Platform:** {platform} | **Status:** \u23f3 Pending\n\n"
        "---\n\n## Overview\n\nTasks untuk platform ini belum direncanakan. "
        "Update file ini ketika sprint dimulai.\n\n"
        "## TODOs\n\n- [ ] (tasks belum ditentukan)\n"
    )

    scaffolded_files: list[str] = [f"plan/backlog/sprint-{sprint_name}/sprint.md"]
    for platform in scaffold_platforms:
        plat_dir = sprint_dir / platform
        plat_dir.mkdir(exist_ok=True)
        stub = plat_dir / "task-001-blank.md"
        if not stub.exists():
            stub.write_text(
                blank_task_tpl.format(sn=sprint_name, platform=platform),
                encoding="utf-8",
            )
        scaffolded_files.append(
            f"plan/backlog/sprint-{sprint_name}/{platform}/task-001-blank.md"
        )
    scaffolded_files += ["plan/01-roadmap.md", "plan/00-blueprint.md"]

    _con().print(
        f"\n  [green]\u2713[/] {t('info_sprint_scaffolded')} {sprint_dir.relative_to(ROOT)}"
    )

    platforms_str = ", ".join(scaffold_platforms)
    if scope:
        _write_brief(scope)

    # Build per-platform task file instructions dynamically
    task_file_instructions = ""
    for i, platform in enumerate(scaffold_platforms, start=2):
        task_file_instructions += (
            f"  {i}. plan/backlog/sprint-{sprint_name}/{platform}/task-001-blank.md\n"
            f"     \u2014 Rename to task-001-{{descriptive-name}}.md (kebab-case)\n"
            f"     \u2014 TECHNICAL DEPTH: Each TODO must be an actionable, specific step\n"
            f"       naming exact files, functions, routes, or schema fields involved.\n"
            f"     \u2014 If no {platform} work in this sprint, leave task-001-blank.md as-is\n\n"
        )

    prompt = (
        _ref_context_block("all")
        + _plan_guard(scaffolded_files)
        + (_brief_prefix(scope, "sprint scope") if scope else "")
        + f"Fill in the sprint plan documents for 'sprint-{sprint_name}'.\n\n"
        f"ACTIVE_PLATFORMS = [{platforms_str}]\n"
        "Only populate task subfolders for these platforms. "
        "Do NOT create or mention platform subfolders that are not in ACTIVE_PLATFORMS.\n\n"
        "SPRINT SCOPE / DESCRIPTION:\n"
        f"  {scope or '(no scope provided \u2014 use blueprint/roadmap context)'}\n\n"
        "NOTE: A sprint can cover one or more features, and can span one or more roadmap phases.\n\n"
        "\u26a0\ufe0f  THIS SPRINT IS PLACED IN plan/backlog/ \u2014 it is NOT active yet.\n"
        "Do NOT reference it as an active sprint in the roadmap. Add it to the Backlog section.\n\n"
        "FILES TO POPULATE:\n"
        f"  1. plan/backlog/sprint-{sprint_name}/sprint.md\n"
        "     \u2014 Fill in: Goals (1-3 sentences describing what this sprint delivers end-to-end)\n"
        "     \u2014 Scope table: list task file names per platform\n"
        "     \u2014 Definition of Done checkboxes\n"
        "     \u2014 IMPORTANT: Keep technology references HIGH-LEVEL only\n"
        "       Allowed: FastAPI (Python), Rust (Axum), Flutter (Dart), React (TypeScript), MongoDB, Redis\n"
        "       NOT allowed: library names (Pydantic, Zustand, Motor), ORM specifics, state management tools\n\n"
        + task_file_instructions
        + "CROSS-REFERENCE RULES (MANDATORY):\n"
        "  - Add this sprint to the Backlog section in plan/01-roadmap.md (NOT to an active phase)\n"
        "  - If this sprint scope implies a blueprint-level change, update plan/00-blueprint.md too\n"
        "  - All three documents (blueprint, roadmap, sprint.md) must stay in sync\n\n"
        "Print a summary when done."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_revise_sprint(sprint_name: str, aspect: str, context: str = "") -> None:
    state = _require_open()
    sprint_dir = PLAN_DIR / "active" / f"sprint-{sprint_name}"
    if not sprint_dir.exists():
        raise AiError(t("err_sprint_missing", path=str(sprint_dir.relative_to(ROOT))))

    valid_aspects = ("sprint", "backend", "web", "mobile")
    if aspect not in valid_aspects:
        raise AiError(t("err_bad_aspect", aspect=aspect, choices=", ".join(valid_aspects)))

    if aspect == "sprint":
        fname = "sprint.md"
        file_path = f"plan/active/sprint-{sprint_name}/sprint.md"
        description = "sprint goals, scope, definition of done"
        platform_ctx = "all"
    else:
        plat_dir = sprint_dir / aspect
        task_files = sorted(plat_dir.glob("task-*.md")) if plat_dir.exists() else []
        task_names = [f.name for f in task_files] if task_files else ["task-001-blank.md"]
        fname = task_names[0]
        file_path = f"plan/active/sprint-{sprint_name}/{aspect}/{fname}"
        description = f"{aspect} task TODOs and implementation details"
        platform_ctx = aspect

    focus = f"User focus: {context}\n\n" if context else ""
    cross_ref = (
        "CROSS-REFERENCE RULES (MANDATORY):\n"
        "  - If this revision changes sprint scope, update plan/01-roadmap.md phase checkboxes too\n"
        "  - If this revision implies a blueprint-level change (new feature, removed feature, scope shift),\n"
        "    update plan/00-blueprint.md as well\n"
        "  - Keep blueprint \u2192 roadmap \u2192 sprint.md in sync at all times\n\n"
    )
    prompt = (
        _ref_context_block(platform_ctx)
        + _plan_guard([
            file_path,
            "plan/01-roadmap.md",
            "plan/00-blueprint.md",
        ])
        + focus
        + cross_ref
        + f"Revise the '{aspect}' section for sprint 'sprint-{sprint_name}'.\n\n"
        f"Primary file : {file_path}\n"
        f"Focus        : {description}\n\n"
        "Read the current file first, then update or expand it.\n"
        "Preserve existing TODOs \u2014 add or update, do not remove unless explicitly obsolete.\n"
        "Apply cross-reference rules above before finishing.\n"
        "Print a brief summary of changes."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_execute_sprint(sprint_name: str, aspect: str, context: str = "") -> None:
    state = _require_open()
    sprint_dir = PLAN_DIR / "active" / f"sprint-{sprint_name}"
    if not sprint_dir.exists():
        raise AiError(t("err_sprint_missing", path=str(sprint_dir.relative_to(ROOT))))

    valid_aspects = ("web", "backend", "mobile")
    if aspect not in valid_aspects:
        raise AiError(t("err_bad_aspect", aspect=aspect, choices=", ".join(valid_aspects)))

    plat_dir = sprint_dir / aspect
    task_files = sorted(plat_dir.glob("task-*.md")) if plat_dir.exists() else []
    task_list = "\n".join(
        f"  - plan/active/sprint-{sprint_name}/{aspect}/{f.name}" for f in task_files
    ) or f"  - plan/active/sprint-{sprint_name}/{aspect}/task-001-blank.md"

    focus = f"User focus: {context}\n\n" if context else ""
    prompt = (
        _ref_context_block(aspect)
        + f"\U0001f528 EXECUTE MODE \u2014 Implement the {aspect} tasks for sprint '{sprint_name}'.\n"
        f"You MUST write code to the app directory. This is NOT a documentation-only task.\n\n"
        + focus
        + f"EXECUTION STEPS:\n"
        f"1. Read `plan/active/sprint-{sprint_name}/sprint.md` for sprint goals and scope.\n"
        f"2. Read ALL task files for this platform:\n{task_list}\n"
        f"3. Check `apps/agent-request.json` for tech stack details.\n"
        f"4. Implement ALL unchecked TODOs from task files, following loaded rules and app patterns.\n"
        f"5. Tick off each completed TODO (`[ ]` \u2192 `[x]`) in the task file immediately after finishing it.\n"
        f"6. Append a dated entry to `plan/changelog/{aspect}.md` after all changes.\n\n"
        "CROSS-REFERENCE RULES (MANDATORY after execution):\n"
        "  - Update the corresponding phase checkboxes in plan/01-roadmap.md\n"
        "    (tick off deliverables that are now complete)\n"
        "  - If implementation reveals a scope change, update plan/00-blueprint.md and\n"
        "    plan/01-roadmap.md accordingly \u2014 keep all three documents in sync\n"
    )
    _run(state, prompt)




def cmd_create_bug(bug_name: str, context: str = "") -> None:
    state = _require_open()
    bug_path = PLAN_DIR / "bugs" / f"fix-{bug_name}.md"
    bug_path.parent.mkdir(parents=True, exist_ok=True)


    if not bug_path.exists():
        bug_path.write_text(
            f"# Bug: fix-{bug_name}\\n\\n## Description\\n\\n## Reproduction\\n\\n## Proposed Fix\\n\\n",
            encoding="utf-8",
        )

    _con().print(
        f"\\n  [green]✓[/] {t('info_bug_scaffolded')} {bug_path.relative_to(ROOT)}"
    )

    if context:
        _write_brief(context)

    prompt = (
        _plan_guard([f"plan/bugs/fix-{bug_name}.md", "plan/01-roadmap.md"])
        + (_brief_prefix(context, "bug brief") if context else "")
        + f"Fill in the bug plan document for 'fix-{bug_name}'.\\n\\n"
        f"File to populate: plan/bugs/fix-{bug_name}.md\\n"
        "Include a detailed description of the bug, reproduction steps if applicable, and technical TODOs to fix it.\\n"
        "Also add this bug to the Bugs section in plan/01-roadmap.md.\\n"
        "Print a summary when done."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_edit_bug(bug_name: str, context: str = "") -> None:
    state = _require_open()
    bug_path = PLAN_DIR / "bugs" / f"fix-{bug_name}.md"
    if not bug_path.exists():
        raise AiError(t("err_bug_missing", path=bug_path.relative_to(ROOT)))

    if context:
        _write_brief(context)

    prompt = (
        _plan_guard([f"plan/bugs/fix-{bug_name}.md"])
        + (_brief_prefix(context, "bug revision brief") if context else "")
        + f"Update the bug plan document for 'fix-{bug_name}' at plan/bugs/fix-{bug_name}.md.\\n\\n"
        "Read the current file first, then update or expand it.\\n"
        "Preserve existing structure — add or update, do not remove entries unless requested.\\n"
        "Print a brief summary of changes."
    )
    _run(state, prompt, _PLAN_TOOLS)


def cmd_atomize(figma_url: str, platform: str) -> None:
    state = _require_open()
    platform = platform.lower()
    if platform not in ("web", "mobile"):
        raise AiError("Platform must be 'web' or 'mobile'.")

    if platform == "web":
        token_ref = "design/tokens-web.json"
        catalog_out = "design/web/"
        catalog_fmt = (
            "Split multi-file component catalog inside the 'design/web/' directory.\n"
            "  Include separate .html, .css, and .js files breaking down the design system into digestible pages (e.g., atoms.html, molecules.html, etc.).\n"
            "  Styling: Tailwind CSS + Phosphor Icons. No hardcoded hex — CSS variables only."
        )
    else:
        token_ref = "design/tokens-mobile.json"
        catalog_out = "design/mobile/"
        catalog_fmt = (
            "Split multi-file component catalog inside the 'design/mobile/' directory.\n"
            "  Include separate .html, .css, and .js files breaking down the design system into digestible pages (e.g., atoms.html, molecules.html, etc.).\n"
            "  Styling: Tailwind CSS + Phosphor Icons. Reference token names from tokens-mobile.json. No hardcoded hex — CSS variables only."
        )

    prompt = (
        f"Atomize the Figma design at {figma_url} for the {platform.upper()} platform.\n\n"
        f"CRITICAL INSTRUCTION FOR TOKENS:\n"
        f"Your absolute point of reference for all design tokens MUST be `{token_ref}`.\n"
        f"You must read and strictly apply the tokens provided in `{token_ref}`.\n"
        "Absolutely NO hardcoded hex values, raw spacing, or unmapped colors are allowed. "
        "You must solely use the mapped token names/variables declared in the reference file.\n\n"
        "Methodology (strict order): Atoms → Molecules → Organisms → Templates → Pages.\n\n"
        f"Output catalog: {catalog_out}\nFormat: {catalog_fmt}\n\n"
        f"Only if a completely new property/color is genuinely required by the design and missing, "
        f"you may update `{token_ref}` to add it (APPEND ONLY — never remove or alter existing tokens).\n\n"
        "Print a summary of components created when finished."
    )
    _run(state, prompt)


def cmd_switch_design(platform: str) -> None:
    state = _require_open()
    platform = platform.lower()
    if platform not in ("web", "mobile", "both"):
        raise AiError("Platform must be 'web', 'mobile', or 'both'.")

    parts = []
    if platform in ("web", "both"):
        parts.append(
            "Web:\n"
            "  Token source: design/tokens-web.json\n"
            "  Apply to apps/web/ — update Tailwind config and CSS variables.\n"
            "  Only update token/theme references — do NOT rewrite component logic."
        )
    if platform in ("mobile", "both"):
        parts.append(
            "Mobile:\n"
            "  Token source: design/tokens-mobile.json\n"
            "  Apply to apps/mobile/ — update Flutter ThemeData.\n"
            "  Only update token/theme references — do NOT rewrite widget logic."
        )

    if AGENT_REQUEST.exists():
        try:
            req = json.loads(AGENT_REQUEST.read_text(encoding="utf-8"))
            req.setdefault("design_system", {})["platform"] = platform
            AGENT_REQUEST.write_text(json.dumps(req, indent=2), encoding="utf-8")
        except (json.JSONDecodeError, OSError):
            pass

    prompt = (
        f"Apply the current design tokens to the {platform} platform(s).\n\n"
        + "\n\n".join(parts)
        + "\n\nList every file modified."
    )
    _run(state, prompt)


def cmd_execute(prompt: str) -> None:
    state = _require_open()
    _run(state, prompt)


# ── Scaffold helpers (merged from .builder) ────────────────────────────────────


def _find_platform_orchestras(folder_type: str, platform: str) -> list[str]:
    """Return relative paths of all installed orchestra.md files under
    .claude/{folder_type}/{platform}/{ttype}/orchestra.md."""
    base = ROOT / ".claude" / folder_type / platform
    if not base.is_dir():
        return []
    results = []
    for tdir in sorted(base.iterdir()):
        if tdir.is_dir():
            orch = tdir / "orchestra.md"
            if orch.exists():
                results.append(str(orch.relative_to(ROOT)).replace("\\", "/"))
    return results


def _infer_meta(template_name: str) -> tuple[str, str] | None:
    if template_name in _TEMPLATE_META:
        return _TEMPLATE_META[template_name]
    for prefix, platform in [("web-", "web"), ("fe-", "web"),
                              ("be-", "backend"), ("mobile-", "mobile")]:
        if template_name.startswith(prefix):
            return template_name[len(prefix):], platform
    return None


def _load_remote_templates() -> dict:
    if not TEMPLATES_JSON.exists():
        return {"web": [], "backend": [], "mobile": []}
    with open(TEMPLATES_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def _available_local_templates() -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {"be": [], "fe": [], "mobile": []}
    if not TEMPLATE_DIR.exists():
        return groups
    prefixes = {"be-": "be", "web-": "fe", "fe-": "fe", "mobile-": "mobile"}
    for d in sorted(TEMPLATE_DIR.iterdir()):
        if d.is_dir():
            for prefix, group in prefixes.items():
                if d.name.startswith(prefix):
                    groups[group].append(d.name)
                    break
    return groups


def _install_claude_content(src: Path, dest: Path) -> None:
    """Copy skills or rules into .claude/<platform>/, replacing existing files."""
    if not src.exists():
        return
    dest.mkdir(parents=True, exist_ok=True)
    c = _con()
    for item in src.iterdir():
        item_dest = dest / item.name
        replaced = item_dest.exists()
        if item.is_file():
            shutil.copy2(item, item_dest)
        else:
            if item_dest.exists():
                shutil.rmtree(item_dest)
            shutil.copytree(item, item_dest)
        label = "[yellow]↺  Replaced[/]" if replaced else "[green]✓[/]  Installed"
        c.print(f"  {label}: {item.name}  →  {item_dest.relative_to(ROOT)}")


def _download_remote_template(url: str, dest: Path) -> None:
    match = re.match(r"^(.*?)(?:/-/tree/|/tree/)([^/]+)/(.*)$", url)
    if not match:
        print(f"  ⚙  Downloading full repository from {url} ...")
        subprocess.run(["git", "clone", "--depth", "1", url, str(dest)], check=True)
        shutil.rmtree(dest / ".git", ignore_errors=True)
        return
    repo_url = match.group(1)
    if not repo_url.endswith(".git"):
        repo_url += ".git"
    ref, subpath = match.group(2), match.group(3)
    is_branch = not re.match(r"^[0-9a-f]{40}$", ref)
    print(f"  ⚙  Downloading '{subpath}' from {repo_url} (ref: {ref}) ...")
    with tempfile.TemporaryDirectory() as tmpdir:
        if is_branch:
            # Shallow clone the branch, then copy the subfolder directly
            subprocess.run(
                ["git", "clone", "--depth", "1", "--branch", ref, repo_url, tmpdir],
                check=True,
            )
        else:
            # Full clone then checkout specific commit path
            subprocess.run(
                ["git", "clone", "--filter=blob:none", "--no-checkout", repo_url, tmpdir],
                check=True,
            )
            subprocess.run(["git", "checkout", ref, "--", subpath], cwd=tmpdir, check=True)
        src_folder = Path(tmpdir) / subpath
        if not src_folder.exists():
            raise AiError(f"Subfolder '{subpath}' not found in repository.")
        shutil.copytree(src_folder, dest)


def _download_and_install_claude(url: str, dest: Path) -> None:
    if not url:
        return
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir) / "content"
        _download_remote_template(url, tmp_path)
        _install_claude_content(tmp_path, dest)


def _resolve_template_entry(template_name: str) -> dict | None:
    data = _load_remote_templates()
    for entries in data.values():
        for entry in entries:
            if entry.get("name") == template_name:
                return entry
    return None


def _pick_template_interactive(title: str) -> str:
    all_templates = list(_TEMPLATE_META.keys())
    if TEMPLATE_DIR.exists():
        for d in sorted(TEMPLATE_DIR.iterdir()):
            if d.is_dir() and d.name not in all_templates:
                all_templates.append(d.name)
    if not all_templates:
        raise AiError("No templates available.")
    return user_select(title, all_templates)


def cmd_copy_template(template_name: str, dest: Path) -> None:
    src = TEMPLATE_DIR / template_name
    if not src.exists():
        raise AiError(f"Template '{template_name}' not found at {src}")
    c = _con()
    if dest.exists():
        c.print(f"\n  [yellow]⚠[/]  Destination already exists: {dest.relative_to(ROOT)}")
        proceed = input("  Replace existing directory? [y/N]: ").strip().lower()
        if proceed != "y":
            c.print("  Aborted.")
            return
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    _con().print(f"  [green]✓[/]  {template_name}  →  {dest.relative_to(ROOT)}")
    meta = _infer_meta(template_name)
    if meta:
        ttype, platform = meta
        tpl_claude = TEMPLATE_CLAUDE_DIR / ttype
        if tpl_claude.exists():
            _install_claude_content(tpl_claude / "skills", CLAUDE_DIR / "skills" / platform / ttype)
            _install_claude_content(tpl_claude / "rules",  CLAUDE_DIR / "rules"  / platform / ttype)
    if template_name.startswith(("web-", "fe-")):
        _con().print("  ⚙  Running npm install --force …")
        subprocess.run(["npm", "install", "--force"], cwd=dest, check=True)


def cmd_scaffold_single(template: str, stack: str, name: str | None = None) -> None:
    if stack not in STACK_OUTPUT:
        raise AiError(f"Unknown stack '{stack}'. Choose from: {', '.join(STACK_OUTPUT)}")
    out = name or STACK_OUTPUT[stack]
    dest = APPS_DIR / out
    _con().print(f"\n  Scaffolding '{out}' ({stack}) …")
    cmd_copy_template(template, dest)
    _con().print(f"\n  [green]Done![/]  →  apps/{out}\n")


def cmd_scaffold_fullstack(
    be_tpl: str | None, fe_tpl: str | None, mobile_tpl: str | None,
    be_out: str = "be-svc", fe_out: str = "web", mobile_out: str = "mobile",
) -> None:
    _con().print("\n  Scaffolding fullstack project …")
    if be_tpl:
        cmd_copy_template(be_tpl, APPS_DIR / be_out)
    if fe_tpl:
        cmd_copy_template(fe_tpl, APPS_DIR / fe_out)
    if mobile_tpl:
        cmd_copy_template(mobile_tpl, APPS_DIR / mobile_out)
    _con().print("\n  [green]Done![/]\n")


def cmd_install_skills(template_name: str | None = None) -> None:
    """Install only skills for a template → .claude/skills/<platform>/<ttype>/."""
    if template_name is None:
        template_name = _pick_template_interactive("Install Skills — Select template:")
    meta = _infer_meta(template_name)
    if not meta:
        raise AiError(f"Cannot determine platform for template '{template_name}'")
    ttype, platform = meta
    dest = CLAUDE_DIR / "skills" / platform / ttype
    _con().print(f"\n  Template : {template_name}")
    _con().print(f"  Target   : .claude/skills/{platform}/{ttype}/")
    _con().print(f"  [yellow]⚠  Existing files in the target folder will be replaced.[/]")
    proceed = input("  Proceed? [y/N]: ").strip().lower()
    if proceed != "y":
        _con().print("  Aborted.")
        return
    local_src = TEMPLATE_CLAUDE_DIR / ttype / "skills"
    if local_src.exists():
        _install_claude_content(local_src, dest)
    else:
        entry = _resolve_template_entry(template_name)
        skills_url = (entry or {}).get("skills", "")
        if not skills_url:
            _con().print(f"  [yellow]warning[/]  No local or remote skills source found for '{template_name}'.")
            return
        _con().print("  ⚙  Downloading skills from remote …")
        _download_and_install_claude(skills_url, dest)
    _con().print(f"\n  [green]✓[/]  Skills installed → .claude/skills/{platform}/{ttype}/\n")


def cmd_install_rules(template_name: str | None = None) -> None:
    """Install only rules for a template → .claude/rules/<platform>/<ttype>/."""
    if template_name is None:
        template_name = _pick_template_interactive("Install Rules — Select template:")
    meta = _infer_meta(template_name)
    if not meta:
        raise AiError(f"Cannot determine platform for template '{template_name}'")
    ttype, platform = meta
    dest = CLAUDE_DIR / "rules" / platform / ttype
    _con().print(f"\n  Template : {template_name}")
    _con().print(f"  Target   : .claude/rules/{platform}/{ttype}/")
    _con().print(f"  [yellow]⚠  Existing files in the target folder will be replaced.[/]")
    proceed = input("  Proceed? [y/N]: ").strip().lower()
    if proceed != "y":
        _con().print("  Aborted.")
        return
    local_src = TEMPLATE_CLAUDE_DIR / ttype / "rules"
    if local_src.exists():
        _install_claude_content(local_src, dest)
    else:
        entry = _resolve_template_entry(template_name)
        rules_url = (entry or {}).get("rules", "")
        if not rules_url:
            _con().print(f"  [yellow]warning[/]  No local or remote rules source found for '{template_name}'.")
            return
        _con().print("  ⚙  Downloading rules from remote …")
        _download_and_install_claude(rules_url, dest)
    _con().print(f"\n  [green]✓[/]  Rules installed → .claude/rules/{platform}/{ttype}/\n")


def cmd_install_design() -> None:
    platform = user_select(t("ask_platform"), ["web", "mobile", t("menu_back")])
    if platform == t("menu_back"):
        return
    
    templates_data = _load_remote_templates()
    projects = templates_data.get(platform, [])
    
    design_systems = []
    seen = set()
    for p in projects:
        for ds in p.get("design_systems", []):
            if ds["name"] not in seen:
                seen.add(ds["name"])
                design_systems.append(ds)
                
    if not design_systems:
        _con().print(f"  [dim]No design systems defined for '{platform}' in templates.json.[/]")
        return
        
    ds_choices = [ds["name"] for ds in design_systems]
    ds_choices.append(t("menu_back"))
    
    ds_name = user_select("Select Design System:", ds_choices)
    if ds_name == t("menu_back"):
        return
        
    chosen = next(ds for ds in design_systems if ds["name"] == ds_name)
    ds_url = chosen.get("path", "")
    if not ds_url:
        _con().print("\n  [red]No 'path' configured for this design system.[/]")
        return
        
    dest = ROOT / "design" / platform / ds_name
    _con().print(f"\n  ⚙  Downloading design system '{ds_name}' to {dest.relative_to(ROOT)} …")
    
    _download_and_install_claude(ds_url, dest)
    _con().print(f"\n  [green]✓[/]  Design system installed → {dest.relative_to(ROOT)}/\n")


def cmd_list_templates() -> None:
    c = _con()
    groups = _available_local_templates()
    remote = _load_remote_templates()
    c.print("\n  [bold]Local templates:[/]")
    labels = {"be": "Backend", "fe": "Frontend", "mobile": "Mobile"}
    for stack, templates in groups.items():
        c.print(f"\n    [{labels[stack]}]")
        for t_name in templates or ["(none)"]:
            c.print(f"      • {t_name}")
    c.print("\n  [bold]Remote templates (templates.json):[/]")
    for category, entries in remote.items():
        c.print(f"\n    [{category.capitalize()}]")
        for entry in entries or [{"name": "(none)"}]:
            c.print(f"      • {entry['name']}  —  {entry.get('description', '')}")
    c.print()


def _download_platform_interactive(platform: str, default_out_dir: str) -> None:
    templates_data = _load_remote_templates()
    projects = templates_data.get(platform, [])
    if not projects:
        _con().print(f"  [dim]No projects defined for '{platform}' in templates.json.[/]")
        return
    project_choices = [f"{p['name']} - {p.get('description', '')}" for p in projects]
    project_choices.append(t("menu_back"))
    chosen_str = user_select(f"Select {platform.capitalize()} project:", project_choices)
    if chosen_str == t("menu_back"):
        return
    project_name = chosen_str.split(" - ", 1)[0]
    chosen = next(p for p in projects if p["name"] == project_name)
    _ensure_deps()
    import questionary
    out_dir = questionary.text(f"Output dir under apps/ (for {platform})", default=default_out_dir).ask()
    if not out_dir:
        return
    dest = APPS_DIR / out_dir
    if dest.exists():
        _con().print(f"\n  [yellow]Destination already exists: {dest}. Skipping.[/]")
        return
    url = chosen.get("path", "")
    if not url:
        _con().print("\n  [red]No 'path' configured for this project. Skipping.[/]")
        return
    _download_remote_template(url, dest)
    meta = _infer_meta(project_name)
    if meta:
        ttype, plat = meta
        if chosen.get("skills"):
            _con().print(f"  ⚙  Downloading skills for {plat}/{ttype} …")
            _download_and_install_claude(chosen["skills"], CLAUDE_DIR / "skills" / plat / ttype)
        if chosen.get("rules"):
            _con().print(f"  ⚙  Downloading rules for {plat}/{ttype} …")
            _download_and_install_claude(chosen["rules"], CLAUDE_DIR / "rules" / plat / ttype)
    if platform == "web":
        try:
            is_win = os.name == "nt"
            subprocess.run(["npm", "install", "--force"], cwd=dest, check=True, shell=is_win)
        except Exception as e:
            _con().print(f"  [yellow]npm install failed: {e}[/]")
    _con().print(f"\n  [green]Done![/]  →  apps/{out_dir}\n")


def cmd_detect_stack(app_dir: Path) -> str | None:
    if (app_dir / "Cargo.toml").exists():     return "rust"
    if (app_dir / "pubspec.yaml").exists():   return "flutter"
    if (app_dir / "requirements.txt").exists() or (app_dir / "main.py").exists(): return "python"
    if (app_dir / "package.json").exists():   return "web"
    return None


def cmd_setup_app(name: str) -> None:
    app_dir = APPS_DIR / name
    if not app_dir.exists():
        raise AiError(f"App '{name}' not found at {app_dir}")
    stack = cmd_detect_stack(app_dir)
    if not stack:
        raise AiError(f"Cannot detect stack for '{name}'.")
    c = _con()
    c.print(f"\n  Setting up '{name}' ({stack}) …")
    if stack == "rust":
        subprocess.run(["cargo", "fetch"], cwd=app_dir, check=True)
    elif stack == "flutter":
        subprocess.run(["flutter", "pub", "get"], cwd=app_dir, check=True)
    elif stack == "python":
        is_win = os.name == "nt"
        subprocess.run([sys.executable, "-m", "venv", ".venv"], cwd=app_dir, check=True)
        pip = str(app_dir / ".venv" / ("Scripts/pip.exe" if is_win else "bin/pip"))
        subprocess.run([pip, "install", "-U", "pip", "wheel"], cwd=app_dir, check=True)
        if (app_dir / "requirements.txt").exists():
            subprocess.run([pip, "install", "-r", "requirements.txt"], cwd=app_dir, check=True)
    elif stack == "web":
        is_win = os.name == "nt"
        subprocess.run(["npm", "install"], cwd=app_dir, check=True, shell=is_win)
    c.print(f"\n  [green]✓[/]  Setup complete for '{name}'!\n")


def cmd_run_app(name: str) -> None:
    app_dir = APPS_DIR / name
    if not app_dir.exists():
        raise AiError(f"App '{name}' not found at {app_dir}")
    stack = cmd_detect_stack(app_dir)
    if not stack:
        raise AiError(f"Cannot detect stack for '{name}'.")
    c = _con()
    c.print(f"\n  Running '{name}' ({stack}) …\n")
    try:
        is_win = os.name == "nt"
        if stack == "rust":
            subprocess.run(["cargo", "run", "--bin", "api"], cwd=app_dir, check=True)
        elif stack == "flutter":
            subprocess.run(["flutter", "run"], cwd=app_dir, check=True, shell=is_win)
        elif stack == "python":
            py = str(app_dir / ".venv" / ("Scripts/python.exe" if is_win else "bin/python"))
            if not Path(py).exists():
                py = sys.executable
            entry = next((e for e in ["api.py", "main.py", "app.py"] if (app_dir / e).exists()), None)
            if not entry:
                py_files = list(app_dir.glob("*.py"))
                entry = py_files[0].name if py_files else "main.py"
            cmd_args = [py, entry]
            if entry == "api.py":
                cmd_args += ["--port", "8020"]
            subprocess.run(cmd_args, cwd=app_dir, check=True)
        elif stack == "web":
            subprocess.run(["npm", "run", "dev"], cwd=app_dir, check=True, shell=is_win)
    except KeyboardInterrupt:
        c.print(f"\n  [dim]Stopped '{name}'[/]")


# ── UI helpers ─────────────────────────────────────────────────────────────────


def _clear() -> None:
    os.system("cls" if sys.platform == "win32" else "clear")


def _pause() -> None:
    try:
        input(f"  ↵  {t('press_enter')} …")
    except (EOFError, KeyboardInterrupt):
        pass


def _ask_plan_context() -> str | None:
    """Ask user for optional AI guidance. Cancels if empty."""
    try:
        val = input(f"  {t('ask_plan_context')}").strip()
    except (EOFError, KeyboardInterrupt):
        return None
    if not val:
        _con().print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return None
    return val


def _ask_required_brief(key: str = "ask_plan_brief") -> str | None:
    """Ask user for a required brief. Cancels if empty."""
    try:
        val = input(f"  {t(key)}").strip()
    except (EOFError, KeyboardInterrupt):
        return None
    if not val:
        _con().print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return None
    return val


def _plan_confirm(desc_key: str, detail_lines: list[str]) -> bool:
    """Print description + detail lines, then ask proceed. Returns True to proceed."""
    from rich.panel import Panel

    c = _con()
    body = f"[bold]{t(desc_key)}[/]"
    if detail_lines:
        body += "\n\n" + "\n".join(f"  {ln}" for ln in detail_lines)
    c.print(Panel(body, border_style="dim", padding=(0, 2)))
    return input(f"  {t('ask_proceed')}").strip().lower() != "n"


def _plan_brief_preview(brief: str) -> None:
    """Show the brief the user entered so they can verify it before sending."""
    from rich.panel import Panel

    lines = brief.splitlines()
    shown = "\n".join(lines[:6])
    if len(lines) > 6:
        shown += f"\n[dim]… (+{len(lines) - 6} more lines)[/]"
    _con().print(
        Panel(
            f"[dim italic]{shown}[/]",
            title="[dim]Brief yang akan dikirim ke AI[/]",
            border_style="cyan dim",
            padding=(0, 2),
        )
    )


def _draw_header(subtitle: str = "") -> None:
    from rich.panel import Panel
    from rich.text import Text

    c = _con()
    state = _load_state()
    ai = state.get("active_ai")
    stitle = state.get("title", "")

    if ai:
        badge = Text()
        badge.append("●  ", style="bold green")
        badge.append(ai.upper(), style="bold cyan")
        if stitle:
            badge.append(f"  {stitle}", style="cyan")
        badge.append(f"  [{t('status_active')}]", style="bold green")
    else:
        badge = Text(f"○  {t('status_no_session')}", style="dim")

    body = Text()
    body.append("vibe-fs  AI  Manager\n", style="bold white")
    body.append_text(badge)
    if subtitle:
        body.append(f"\n{subtitle}", style="dim")

    c.print(Panel(body, border_style="bright_blue", padding=(0, 2)))


def _prompt_preview(prompt_text: str, max_lines: int = 10) -> None:
    from rich.panel import Panel

    lines = prompt_text.splitlines()
    shown = "\n".join(lines[:max_lines])
    if len(lines) > max_lines:
        shown += f"\n[dim]… (+{len(lines) - max_lines} more lines)[/]"
    _con().print(
        Panel(
            shown,
            title=f"[dim]{t('info_prompt_preview')}[/]",
            border_style="dim",
            padding=(0, 1),
        )
    )


# ── Screen functions ───────────────────────────────────────────────────────────


def screen_open() -> None:
    _clear()
    _draw_header(t("sub_open"))
    c = _con()

    ai_choice = user_select(
        t("ask_select_ai"), list(AI_REGISTRY.keys()) + [t("menu_back")]
    )
    if ai_choice == t("menu_back"):
        return

    _ensure_deps()
    import questionary

    raw_title = questionary.text(t("ask_session_title"), default="").ask()
    if not raw_title or not raw_title.strip():
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return
    title = raw_title.strip()

    try:
        session = cmd_open(ai_choice, title)
        c.print(
            f"\n  [green]✓[/] {t('info_session_opened_external')} (ID: {session['id']})"
        )
        _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_resume() -> None:
    _clear()
    _draw_header(t("sub_resume"))
    c = _con()

    sessions = _load_sessions()
    if not sessions:
        c.print(f"\n  [dim]{t('info_no_sessions')}[/]")
        _pause()
        return

    state = _load_state()
    if state.get("active_ai"):
        c.print(f"\n  [yellow]{t('info_session_exists')}[/]")
        _pause()
        return

    def _fmt(s: dict) -> str:
        dt = s.get("last_used_at", s.get("started_at", ""))[:16].replace("T", " ")
        ai = s.get("ai", "?").upper()
        n = len(s.get("prompts", []))
        title = s.get("title", "")
        st = "  [ACTIVE]" if s.get("status") == "active" else ""
        label = f"[{dt}]  {ai}"
        if title:
            label += f"  {title}"
        label += f"  ({n} msg){st}"
        return label

    choices = [_fmt(s) for s in sessions] + [t("menu_back")]
    picked = user_select(t("ask_select_session"), choices)
    if picked == t("menu_back"):
        return

    idx = choices.index(picked)
    if idx >= len(sessions):
        return
    selected = sessions[idx]

    _clear()
    _draw_header(f"{t('sub_resume')} — {selected['ai'].upper()}")
    from rich.table import Table

    tbl = Table.grid(padding=(0, 2))
    tbl.add_row("ID", selected["id"])
    tbl.add_row("Title", selected.get("title", "—"))
    tbl.add_row("AI", selected["ai"].upper())
    tbl.add_row("Started", selected["started_at"][:16].replace("T", " "))
    tbl.add_row("Last use", selected["last_used_at"][:16].replace("T", " "))
    tbl.add_row("Messages", str(len(selected.get("prompts", []))))
    c.print(tbl)

    recent = selected.get("prompts", [])[-3:]
    if recent:
        from rich.rule import Rule

        c.print(Rule("[dim]last prompts[/]", style="dim"))
        for p in recent:
            dt = p["at"][:16].replace("T", " ")
            txt = p["text"][:72]
            c.print(f"[dim]  [{dt}]  {txt}[/]")

    confirm = input(f"\n  {t('ask_resume_confirm')}").strip().lower()
    if confirm == "n":
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return

    try:
        session = cmd_resume_session(selected["id"])
        c.print(
            f"\n  [green]✓[/] {t('info_session_opened_external')} (ID: {session['id']})"
        )
        _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_close() -> None:
    _clear()
    _draw_header(t("sub_close"))
    c = _con()

    state = _load_state()
    ai = state.get("active_ai")
    if not ai:
        c.print(f"\n  [dim]{t('err_no_session')}[/]")
        _pause()
        return

    stitle = state.get("title", ai)
    c.print(f"\n  [bold]{t('chat_session_label')}:[/]  {stitle}  ({ai.upper()})")

    confirm = input(f"\n  {t('ask_close_confirm')}").strip().lower()
    if confirm == "y":
        try:
            cmd_close()
            c.print(f"\n  [green]✓[/] Session closed.")
        except AiError as e:
            c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
    else:
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
    _pause()


def screen_hydrate() -> None:
    _clear()
    _draw_header(t("sub_hydrate"))
    c = _con()
    c.print(
        f"\n  Loads global rules, MASTER_PROMPT, orchestra indices,\n"
        f"  and platform rules/skills into the active AI.\n"
    )

    if input(f"  {t('ask_proceed')}").strip().lower() == "n":
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return
    try:
        cmd_hydrate()
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_setup_plan() -> None:
    """Launch the full /setup-plan SOP flow — AI drives Phase 0 (intake) interactively."""
    _clear()
    _draw_header(t("sub_setup_plan"))
    c = _con()

    from rich.panel import Panel
    c.print(
        Panel(
            "[bold]AI akan memandu proses setup plan secara interaktif.[/]\n\n"
            "[dim]Phase 0[/]  AI akan bertanya tentang proyekmu (intake form)\n"
            "[dim]Phase 1[/]  AI membuat polished brief — kamu konfirmasi\n"
            "[dim]Phase 2[/]  AI generate blueprint, roadmap & scaffold sprint folders\n\n"
            "[dim]Ketik [bold]/exit[/] kapan saja untuk kembali ke menu.[/]",
            title="[bold cyan]Setup Plan — 3-Phase Flow[/]",
            border_style="cyan",
            padding=(0, 2),
        )
    )

    if input(f"\n  {t('ask_proceed')}").strip().lower() == "n":
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return

    try:
        cmd_setup_plan()
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_create_blueprint() -> None:
    _clear()
    _draw_header(t("sub_blueprint_c"))
    c = _con()

    ctx = _ask_required_brief("ask_plan_brief")
    if ctx is None:
        return

    _plan_brief_preview(ctx)
    if not _plan_confirm("plan_desc_blueprint_c", ["plan/00-blueprint.md"]):
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return
    try:
        cmd_create_blueprint(ctx)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_edit_blueprint() -> None:
    _clear()
    _draw_header(t("sub_blueprint_e"))
    c = _con()

    ctx = _ask_plan_context()
    if ctx is None:
        return

    if not _plan_confirm("plan_desc_blueprint_e", ["plan/00-blueprint.md"]):
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return
    try:
        cmd_edit_blueprint(ctx)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_create_roadmap() -> None:
    _clear()
    _draw_header(t("sub_roadmap_c"))
    c = _con()

    ctx = _ask_plan_context()
    if ctx is None:
        return

    if not _plan_confirm("plan_desc_roadmap_c", ["plan/01-roadmap.md"]):
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return
    try:
        cmd_create_roadmap(ctx)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_edit_roadmap() -> None:
    _clear()
    _draw_header(t("sub_roadmap_e"))
    c = _con()

    ctx = _ask_plan_context()
    if ctx is None:
        return

    if not _plan_confirm("plan_desc_roadmap_e", ["plan/01-roadmap.md"]):
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return
    try:
        cmd_edit_roadmap(ctx)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_create_feat() -> None:
    _clear()
    _draw_header(t("sub_feat_c"))
    c = _con()

    feat_name = input(f"  {t('ask_feat_name')}").strip()
    if not feat_name:
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return

    ctx = _ask_required_brief("ask_plan_brief_feat")
    if ctx is None:
        return

    _plan_brief_preview(ctx)
    if not _plan_confirm(
        "plan_desc_feat_c",
        [
            f"plan/active/feat-{feat_name}/overview.md",
            f"plan/active/feat-{feat_name}/web.md",
            f"plan/active/feat-{feat_name}/backend.md",
            f"plan/active/feat-{feat_name}/mobile.md",
        ],
    ):
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return
    try:
        cmd_create_feat(feat_name, ctx)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_revise_feat() -> None:
    _clear()
    _draw_header(t("sub_feat_r"))
    c = _con()

    active_dir = PLAN_DIR / "active"
    if not active_dir.exists():
        c.print(f"\n  [dim]{t('info_no_sessions')}[/]")
        _pause()
        return

    feat_dirs = sorted(
        d.name
        for d in active_dir.iterdir()
        if d.is_dir() and d.name.startswith("feat-")
    )
    if not feat_dirs:
        c.print(f"\n  [dim]No feat- folders found in plan/active/.[/]")
        _pause()
        return

    choice = user_select(t("ask_select_ai"), feat_dirs + [t("menu_back")])
    if choice == t("menu_back"):
        return

    feat_name = choice.removeprefix("feat-")
    _clear()
    _draw_header(f"{t('sub_feat_r')} — {choice}")

    aspect = user_select(
        t("ask_aspect"),
        ["overview", "web", "backend", "mobile", t("menu_back")],
    )
    if aspect == t("menu_back"):
        return

    ctx = _ask_plan_context()
    if ctx is None:
        return

    if not _plan_confirm(
        "plan_desc_feat_r",
        [
            f"plan/active/feat-{feat_name}/{aspect}.md",
        ],
    ):
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return
    try:
        cmd_revise_feat(feat_name, aspect, ctx)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_execute_feat() -> None:
    _clear()
    _draw_header(t("sub_feat_x"))
    c = _con()

    active_dir = PLAN_DIR / "active"
    if not active_dir.exists():
        c.print(f"\n  [dim]{t('info_no_sessions')}[/]")
        _pause()
        return

    feat_dirs = sorted(
        d.name
        for d in active_dir.iterdir()
        if d.is_dir() and d.name.startswith("feat-")
    )
    if not feat_dirs:
        c.print(f"\n  [dim]No feat- folders found in plan/active/.[/]")
        _pause()
        return

    choice = user_select(t("ask_select_ai"), feat_dirs + [t("menu_back")])
    if choice == t("menu_back"):
        return

    feat_name = choice.removeprefix("feat-")
    _clear()
    _draw_header(f"{t('sub_feat_x')} — {choice}")

    aspect = user_select(
        t("ask_aspect"),
        ["web", "backend", "mobile", t("menu_back")],
    )
    if aspect == t("menu_back"):
        return

    ctx = _ask_plan_context()
    if ctx is None:
        return

    try:
        cmd_execute_feat(feat_name, aspect, ctx)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_create_bug() -> None:
    _clear()
    _draw_header(t("sub_bug_c"))
    c = _con()
    c.print(f"\n  {t('plan_desc_bug_c')}\n")

    name = input(f"  {t('ask_bug_name')}").strip()
    if not name:
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return

    brief = input(f"  {t('ask_bug_brief')}").strip()
    if not brief:
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return

    try:
        cmd_create_bug(name, brief)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_edit_bug() -> None:
    _clear()
    _draw_header(t("sub_bug_e"))
    c = _con()
    c.print(f"\n  {t('plan_desc_bug_e')}\n")

    name = input(f"  {t('ask_bug_name')}").strip()
    if not name:
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return

    brief = input(f"  {t('ask_bug_brief')}").strip()
    if not brief:
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return

    try:
        cmd_edit_bug(name, brief)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_atomize() -> None:
    _clear()
    _draw_header(t("sub_atomize"))
    c = _con()
    c.print(
        f"\n  Slices a Figma design into a token-based component catalog.\n"
        f"    Web    → tokens-web.json  +  design/catalog/\n"
        f"    Mobile → tokens-mobile.json  +  design/mobile.md\n"
    )

    figma_url = input(f"\n  {t('ask_figma_url')}").strip()
    if not figma_url:
        c.print(f"\n  [dim]{t('info_cancelled')}[/]")
        _pause()
        return

    platform = user_select(t("ask_platform"), ["web", "mobile", t("menu_back")])
    if platform == t("menu_back"):
        return

    try:
        cmd_atomize(figma_url, platform)
        state = _load_state()
        if state.get("session_id"):
            run_embedded_chat(state["session_id"])
        else:
            _pause()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


# ── Token → CSS converter ──────────────────────────────────────────────────────


def _resolve_token_ref(ref: str, base: dict, mode: str) -> str:
    """Resolve a '{base.category.scale}' reference to its hex color value."""
    # Strip braces
    path = ref.strip("{}").split(".")
    node = base
    for key in path[1:]:  # skip 'base'
        if not isinstance(node, dict) or key not in node:
            return ref
        node = node[key]
    if isinstance(node, dict):
        return node.get(mode) or node.get("light") or node.get("dark", ref)
    return str(node)


def _px_to_rem(px_str: str) -> str:
    """Convert '16px' → '1rem', '4px' → '0.25rem'."""
    try:
        px = float(px_str.replace("px", "").strip())
        rem = px / 16
        # Format nicely: strip trailing zeros
        rem_str = f"{rem:.4f}".rstrip("0").rstrip(".")
        return f"{rem_str}rem"
    except ValueError:
        return px_str


def _font_weight_num(weight_name: str) -> str:
    mapping = {
        "Thin": "100", "ExtraLight": "200", "Light": "300",
        "Regular": "400", "Medium": "500", "SemiBold": "600",
        "Bold": "700", "ExtraBold": "800", "Black": "900",
    }
    return mapping.get(weight_name, "400")


def cmd_switch_theme() -> None:
    """Convert design-token.json → variables.css for a target app in apps/."""
    _ensure_deps()
    c = _con()

    # ── 1. Choose design system ────────────────────────────────────────────────
    ds_choices = ["tactical", "fusion", t("menu_back")]
    ds_type = user_select(t("ask_ds_type"), ds_choices)
    if ds_type == t("menu_back"):
        return

    token_path = AI_DIR / "design-systems" / "web" / ds_type / "design-token.json"
    if not token_path.exists():
        raise AiError(t("err_ds_not_found", ds=ds_type, path=str(token_path)))

    # ── 2. Choose target app ───────────────────────────────────────────────────
    if not APPS_DIR.exists():
        raise AiError(t("err_app_not_found", name="<any>"))

    apps = [d.name for d in APPS_DIR.iterdir() if d.is_dir() and not d.name.startswith(".")]
    if not apps:
        raise AiError(t("err_app_not_found", name="<any>"))

    app_name = user_select(t("ask_app_target"), apps + [t("menu_back")])
    if app_name == t("menu_back"):
        return

    app_dir = APPS_DIR / app_name
    if not app_dir.exists():
        raise AiError(t("err_app_not_found", name=app_name))

    # ── 3. Find variables.css in app ───────────────────────────────────────────
    vars_css_path: Path | None = None
    for candidate in app_dir.rglob("variables.css"):
        vars_css_path = candidate
        break
    if not vars_css_path:
        raise AiError(t("err_no_vars_css", app=app_name))

    # ── 4. Parse design-token.json ────────────────────────────────────────────
    tokens = json.loads(token_path.read_text(encoding="utf-8"))
    base = tokens.get("base", {})
    semantic = tokens.get("semantic", {})
    spacing = tokens.get("spacing", {})
    border_radius = tokens.get("borderRadius", {})
    shadow = tokens.get("shadow", {})
    text_styles = tokens.get("textStyle", [])

    # Detect primary font from textStyles
    font_family = "Inter"
    for ts in text_styles:
        ff = ts.get("fontFamily", "")
        if ff:
            font_family = ff
            break

    lines_root: list[str] = []
    lines_dark: list[str] = []

    # ── 4a. Base color palette (light values → :root, dark values → .dark) ────
    SKIP_META = {"$type", "$description"}

    def emit_palette(palette_name: str, node: dict, css_prefix: str) -> None:
        for shade, val in node.items():
            if shade in SKIP_META:
                continue
            if isinstance(val, dict) and "$type" in val:
                light_val = val.get("light", "")
                dark_val = val.get("dark", "")
                css_var = f"--{css_prefix}-{shade}"
                lines_root.append(f"  {css_var}: {light_val};")
                if dark_val and dark_val != light_val:
                    lines_dark.append(f"  {css_var}: {dark_val};")

    # Emit each base palette group
    palette_groups = {
        k: v for k, v in base.items()
        if k not in SKIP_META and isinstance(v, dict)
    }
    for group_name, group_node in palette_groups.items():
        if group_name == "state":
            # state has sub-groups: warning, success, error, info, orange, etc.
            for state_name, state_node in group_node.items():
                if state_name in SKIP_META:
                    continue
                lines_root.append(f"")
                lines_root.append(f"  /* State - {state_name.capitalize()} */")
                lines_dark.append(f"")
                lines_dark.append(f"  /* State - {state_name.capitalize()} */")
                emit_palette(state_name, state_node, f"base-{state_name}")
        else:
            lines_root.append(f"")
            lines_root.append(f"  /* {group_name.capitalize()} */")
            lines_dark.append(f"")
            lines_dark.append(f"  /* {group_name.capitalize()} */")
            emit_palette(group_name, group_node, f"base-{group_name}")

    # ── 4b. Semantic tokens ───────────────────────────────────────────────────
    lines_root.append("")
    lines_root.append("  /* ============================================")
    lines_root.append("    SEMANTIC TOKENS")
    lines_root.append("  ============================================ */")

    SEMANTIC_MAP = {
        ("background", "primary"):  "--bg-primary",
        ("background", "secondary"): "--bg-secondary",
        ("border", "primary"):      "--border-primary",
        ("border", "secondary"):    "--border-secondary",
        ("font", "primary"):        "--text-color-primary",
        ("font", "secondary"):      "--text-color-secondary",
        ("font", "placeholder"):    "--text-color-placeholder",
        ("font", "disabled"):       "--text-color-disabled",
        ("font", "onAccent"):       "--text-color-on-accent",
    }
    BRAND_GROUPS = ["primary", "secondary", "tertiary", "quaternary", "quinary"]
    BRAND_SCALE = {"light": "light", "soft": "soft", "base": "base", "bold": "bold", "deep": "deep"}
    STATE_GROUPS = ["success", "error", "info", "warning", "orange", "danger"]
    STATE_SCALE = {"base": "base", "light": "light", "bold": "bold"}

    def resolve_sem(val_obj: dict) -> str:
        ref = val_obj.get("$value", "")
        if ref.startswith("{"):
            return _resolve_token_ref(ref, base, "light")
        return ref

    def resolve_sem_dark(val_obj: dict) -> str:
        ref = val_obj.get("$value", "")
        if ref.startswith("{"):
            return _resolve_token_ref(ref, base, "dark")
        return ref

    # Fixed semantic mappings
    lines_root.append("")
    for (group, key), css_var in SEMANTIC_MAP.items():
        grp_node = semantic.get(group, {})
        key_node = grp_node.get(key, {})
        if key_node:
            lines_root.append(f"  {css_var}: {resolve_sem(key_node)};")

    # Brand semantic
    lines_root.append("")
    lines_root.append("  /* Brand semantic */")
    for brand in BRAND_GROUPS:
        brand_node = semantic.get(brand, {})
        if not brand_node:
            continue
        for scale_key, scale_label in BRAND_SCALE.items():
            scale_node = brand_node.get(scale_key, {})
            if scale_node:
                lines_root.append(f"  --{brand}-{scale_label}: {resolve_sem(scale_node)};")

    # State semantic
    lines_root.append("")
    lines_root.append("  /* State semantic */")
    state_node_sem = semantic.get("state", {})
    for st in STATE_GROUPS:
        st_node = state_node_sem.get(st, {})
        if not st_node:
            continue
        for scale_key in STATE_SCALE:
            s_node = st_node.get(scale_key, {})
            if s_node:
                lines_root.append(f"  --{st}-{scale_key}: {resolve_sem(s_node)};")

    # ── 4c. Dark mode semantic overrides ──────────────────────────────────────
    lines_dark.append("")
    lines_dark.append("  /* Semantic dark overrides */")
    for (group, key), css_var in SEMANTIC_MAP.items():
        grp_node = semantic.get(group, {})
        key_node = grp_node.get(key, {})
        if key_node:
            light_v = resolve_sem(key_node)
            dark_v = resolve_sem_dark(key_node)
            if dark_v != light_v:
                lines_dark.append(f"  {css_var}: {dark_v};")

    for brand in BRAND_GROUPS:
        brand_node = semantic.get(brand, {})
        for scale_key, scale_label in BRAND_SCALE.items():
            scale_node = brand_node.get(scale_key, {})
            if scale_node:
                lv = resolve_sem(scale_node)
                dv = resolve_sem_dark(scale_node)
                if dv != lv:
                    lines_dark.append(f"  --{brand}-{scale_label}: {dv};")

    for st in STATE_GROUPS:
        st_node = state_node_sem.get(st, {})
        if not st_node:
            continue
        for scale_key in STATE_SCALE:
            s_node = st_node.get(scale_key, {})
            if s_node:
                lv = resolve_sem(s_node)
                dv = resolve_sem_dark(s_node)
                if dv != lv:
                    lines_dark.append(f"  --{st}-{scale_key}: {dv};")

    # ── 4d. Spacing ───────────────────────────────────────────────────────────
    lines_root.append("")
    lines_root.append("  /* ============================================")
    lines_root.append("    SPACING  (rem, 1rem = 16px)")
    lines_root.append("  ============================================ */")
    for key, val in spacing.items():
        if key in SKIP_META:
            continue
        px_val = val.get("$value", "") if isinstance(val, dict) else str(val)
        rem_val = _px_to_rem(px_val)
        css_key = key.replace(".", "-")
        lines_root.append(f"  --space-{css_key}: {rem_val};")

    # ── 4e. Border radius ─────────────────────────────────────────────────────
    lines_root.append("")
    lines_root.append("  /* ============================================")
    lines_root.append("    BORDER RADIUS  (rem, 1rem = 16px)")
    lines_root.append("  ============================================ */")
    lines_root.append("  --radius: 0.375rem;  /* 6px - shadcn default */")
    for key, val in border_radius.items():
        if key in SKIP_META:
            continue
        px_val = val.get("$value", "") if isinstance(val, dict) else str(val)
        rem_val = _px_to_rem(px_val)
        lines_root.append(f"  --radius-{key}: {rem_val};")

    # ── 4f. Shadow ────────────────────────────────────────────────────────────
    lines_root.append("")
    lines_root.append("  /* ============================================")
    lines_root.append("    SHADOWS")
    lines_root.append("  ============================================ */")
    for size, sv in shadow.items():
        if not isinstance(sv, dict):
            continue
        x = sv.get("x", 0); y = sv.get("y", 0)
        blur = sv.get("blur", 0); spread = sv.get("spread", 0)
        color = sv.get("color", "rgba(0,0,0,0.1)")
        lines_root.append(f"  --shadow-{size}: {x}px {y}px {blur}px {spread}px {color};")

    # ── 4g. Typography ────────────────────────────────────────────────────────
    lines_root.append("")
    lines_root.append("  /* ============================================")
    lines_root.append(f"    TYPOGRAPHY  (font: {font_family}, rem, 1rem = 16px)")
    lines_root.append("  ============================================ */")
    SIZE_MAP = {
        60: "display", 44: "h1", 36: "h2", 28: "h3",
        24: "h4", 20: "h5", 18: "h6",
        16: "p16", 14: "p14", 12: "p12",
    }
    emitted_sizes: set[int] = set()
    for ts in text_styles:
        size = ts.get("fontSize", 0)
        if size in SIZE_MAP and size not in emitted_sizes:
            label = SIZE_MAP[size]
            rem_val = _px_to_rem(f"{size}px")
            lines_root.append(f"  --text-{label}: {rem_val};")
            emitted_sizes.add(size)
    lines_root.append("")
    lines_root.append("  /* Font weights */")
    lines_root.append("  --font-weight-regular:  400;")
    lines_root.append("  --font-weight-medium:   500;")
    lines_root.append("  --font-weight-semibold: 600;")
    lines_root.append("  --font-weight-bold:     700;")

    # ── 5. Assemble CSS ───────────────────────────────────────────────────────
    ds_label = ds_type.capitalize()
    header = f"""/* ============================================
  {ds_label} Design System - Design Tokens
  Source: design-token.json (Figma export)
  Font: {font_family}
  Base font-size: 16px  (1rem = 16px)
  Generated by: python .ai switch theme
   ============================================ */
"""
    root_block = ":root {\n" + "\n".join(lines_root) + "\n}\n"
    dark_block = ""
    if lines_dark:
        # Filter out comment-only lines at end
        trimmed = lines_dark
        dark_block = (
            "\n/* ============================================\n"
            "\tDARK MODE OVERRIDES\n"
            "\t============================================ */\n"
            ".dark {\n" + "\n".join(trimmed) + "\n}\n"
        )

    css_content = header + root_block + dark_block
    vars_css_path.write_text(css_content, encoding="utf-8")

    c.print(f"\n  [green]✓[/] {t('info_theme_done', app=app_name)}")
    c.print(f"  [dim]{vars_css_path}[/]\n")


def screen_switch() -> None:
    _clear()
    _draw_header(t("sub_switch_theme"))
    c = _con()
    try:
        cmd_switch_theme()
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
    _pause()


def screen_execute() -> None:
    _clear()
    _draw_header(t("sub_execute"))
    c = _con()

    state = _load_state()
    session_id = state.get("session_id")
    if not state.get("active_ai") or not session_id:
        c.print(f"\n  [dim]{t('err_no_session')}[/]")
        _pause()
        return

    try:
        run_embedded_chat(session_id)
    except AiError as e:
        c.print(f"\n[bold red]{t('err_generic')}:[/] {e}")
        _pause()


def screen_settings() -> None:
    global _lang
    _clear()
    _draw_header(t("settings_title"))
    c = _con()

    # Language picker — always show English/Indonesia regardless of current lang
    lang_choices = ["English", "Indonesia", t("menu_back")]
    picked = user_select(t("settings_language") + ":", lang_choices)
    if picked == t("menu_back"):
        return

    new_lang = "en" if picked == "English" else "id"
    _lang = new_lang
    _config["language"] = new_lang
    save_config()
    c.print(f"\n  [green]✓[/] {t('settings_saved')}\n")
    _pause()


def screen_scaffold() -> None:
    while True:
        _clear()
        _draw_header(t("sub_scaffold"))
        c = _con()

        items = [
            t("scaffold_list"),
            t("scaffold_init"),
            t("scaffold_init_skills"),
            t("scaffold_init_rules"),
            t("scaffold_init_design"),
            t("scaffold_setup"),
            t("scaffold_run"),
            t("menu_back"),
        ]
        choice = user_select("›", items)

        if choice == t("menu_back"):
            return

        _clear()
        _draw_header(t("sub_scaffold"))

        try:
            if choice == t("scaffold_list"):
                cmd_list_templates()
                _pause()

            elif choice == t("scaffold_init"):
                platform = user_select(t("ask_platform"), ["web", "backend", "mobile", t("menu_back")])
                if platform == t("menu_back"):
                    continue
                default_out = {"web": "web", "backend": "be-svc", "mobile": "mobile"}[platform]
                _download_platform_interactive(platform, default_out)
                _pause()

            elif choice == t("scaffold_init_skills"):
                cmd_install_skills()
                _pause()

            elif choice == t("scaffold_init_rules"):
                cmd_install_rules()
                _pause()

            elif choice == t("scaffold_init_design"):
                cmd_install_design()
                _pause()

            elif choice == t("scaffold_setup"):
                app_name = input(f"  {t('ask_app_name')}").strip()
                if app_name:
                    cmd_setup_app(app_name)
                _pause()

            elif choice == t("scaffold_run"):
                apps = [d.name for d in APPS_DIR.iterdir() if d.is_dir()] if APPS_DIR.exists() else []
                if not apps:
                    c.print("\n  [dim]No apps found in apps/.[/]")
                    _pause()
                    continue
                app_name = user_select(t("ask_app_name"), apps + [t("menu_back")])
                if app_name != t("menu_back"):
                    cmd_run_app(app_name)

        except AiError as e:
            c.print(f"\n  [bold red]{t('err_generic')}:[/] {e}")
            _pause()
        except KeyboardInterrupt:
            c.print(f"\n  [dim]{t('info_cancelled')}[/]")
            _pause()


def screen_plan_management() -> None:
    while True:
        _clear()
        _draw_header(t("sub_plan_mgmt"))

        plan_items = [
            t("plan_setup"),
            t("plan_create_blueprint"),
            t("plan_edit_blueprint"),
            t("plan_create_roadmap"),
            t("plan_edit_roadmap"),
            t("plan_create_feat"),
            t("plan_revise_feat"),
            t("plan_execute_feat"),
            t("plan_create_bug"),
            t("plan_edit_bug"),
            t("menu_back"),
        ]
        plan_map = {
            t("plan_setup"): screen_setup_plan,
            t("plan_create_blueprint"): screen_create_blueprint,
            t("plan_edit_blueprint"): screen_edit_blueprint,
            t("plan_create_roadmap"): screen_create_roadmap,
            t("plan_edit_roadmap"): screen_edit_roadmap,
            t("plan_create_feat"): screen_create_feat,
            t("plan_revise_feat"): screen_revise_feat,
            t("plan_execute_feat"): screen_execute_feat,
            t("plan_create_bug"): screen_create_bug,
            t("plan_edit_bug"): screen_edit_bug,
        }

        choice = user_select(t("ask_select_ai"), plan_items)
        if choice == t("menu_back"):
            return
        plan_map[choice]()


# ── Main wizard ────────────────────────────────────────────────────────────────


def wizard() -> None:
    while True:
        _clear()
        _draw_header()
        _con().print()

        menu_items = [
            t("menu_open"),
            t("menu_resume"),
            t("menu_close"),
            t("menu_hydrate"),
            t("menu_plan"),
            t("menu_scaffold"),
            t("menu_atomize"),
            t("menu_switch_theme"),
            t("menu_execute"),
            t("menu_settings"),
            t("menu_exit"),
        ]
        screen_map = {
            t("menu_open"): screen_open,
            t("menu_resume"): screen_resume,
            t("menu_close"): screen_close,
            t("menu_hydrate"): screen_hydrate,
            t("menu_plan"): screen_plan_management,
            t("menu_scaffold"): screen_scaffold,
            t("menu_atomize"): screen_atomize,
            t("menu_switch_theme"): screen_switch,
            t("menu_execute"): screen_execute,
            t("menu_settings"): screen_settings,
        }

        choice = user_select("›", menu_items)

        if choice == t("menu_exit"):
            _clear()
            _con().print("\n  Goodbye.\n")
            break

        screen_map[choice]()


# ── CLI ────────────────────────────────────────────────────────────────────────

HELP = """\
ai.py -- AI Agent CLI Wrapper

  python .ai                                              Interactive wizard (recommended)
  python .ai open <ai> [title]                            Open a session (starts embedded chat)
  python .ai close                                        Close the active session
  python .ai hydrate                                      Load project context into AI
  python .ai execute <prompt>                             Send a custom prompt

  Plan management:
  python .ai setup plan                                   Quick-start: blueprint + roadmap
  python .ai create blueprint                             Create plan/00-blueprint.md
  python .ai edit blueprint                               Update plan/00-blueprint.md
  python .ai create roadmap                               Create plan/01-roadmap.md
  python .ai edit roadmap                                 Update plan/01-roadmap.md
  python .ai create feat <name>                           Scaffold feat-<name>/ plan folder
  python .ai revise feat <name> <aspect>                  Revise one aspect (overview|web|backend|mobile)
  python .ai create bug <name>                            Scaffold plan/bugs/fix-<name>.md
  python .ai edit bug <name>                              Update plan/bugs/fix-<name>.md

  Design:
  python .ai atomize <figma_url> for <platform>           Figma → design catalog (web|mobile)
  python .ai switch design to <platform>                  Apply tokens to apps/ (web|mobile|both)

  Scaffold (app & AI brains):
  python .ai list                                         List available templates
  python .ai init [--template=X --stack=Y]                Scaffold app (remote wizard or local)
  python .ai init-skills [--template=X]                   Install skills → .claude/skills/<platform>/<type>/
  python .ai init-rules  [--template=X]                   Install rules  → .claude/rules/<platform>/<type>/
  python .ai init-design                                  Install design system → design/<platform>/<theme>/
  python .ai setup <app>                                  Install dependencies for apps/<app>
  python .ai run <app>                                    Start dev server for apps/<app>

  Supported AIs: claude  openclaude  codex  gemini  copilot
"""


def main() -> None:
    load_config()
    args = sys.argv[1:]

    if not args:
        wizard()
        return

    if args[0] in ("-h", "--help", "help"):
        from rich.markdown import Markdown

        _con().print(Markdown(HELP))
        return

    command = args[0].lower()

    try:
        if command == "_chat":
            if len(args) < 2:
                raise AiError("Usage: python .ai _chat <session_id>")
            run_embedded_chat(args[1])

        elif command == "open":
            if len(args) < 2:
                raise AiError("Usage: python .ai open <ai_name> [title]")
            title = " ".join(args[2:]) if len(args) > 2 else ""
            session = cmd_open(args[1], title)
            run_embedded_chat(session["id"])

        elif command == "close":
            cmd_close()
            _con().print(f"\n  Session closed.\n")

        elif command == "hydrate":
            cmd_hydrate()

        elif command == "setup":
            if len(args) < 2 or args[1].lower() != "plan":
                raise AiError("Usage: python .ai setup plan")
            cmd_setup_plan()

        elif command == "create":
            if len(args) < 2:
                raise AiError(
                    "Usage: python .ai create blueprint|roadmap|feat|bug <name>"
                )
            sub = args[1].lower()
            if sub == "blueprint":
                cmd_create_blueprint()
            elif sub == "roadmap":
                cmd_create_roadmap()
            elif sub == "feat":
                if len(args) < 3:
                    raise AiError("Usage: python .ai create feat <name>")
                cmd_create_feat(args[2])
            elif sub == "bug":
                if len(args) < 3:
                    raise AiError("Usage: python .ai create bug <name>")
                cmd_create_bug(args[2])
            else:
                raise AiError(
                    "Usage: python .ai create blueprint|roadmap|feat|bug <name>"
                )

        elif command == "edit":
            if len(args) < 2:
                raise AiError("Usage: python .ai edit blueprint|roadmap|bug <name>")
            sub = args[1].lower()
            if sub == "blueprint":
                cmd_edit_blueprint()
            elif sub == "roadmap":
                cmd_edit_roadmap()
            elif sub == "bug":
                if len(args) < 3:
                    raise AiError("Usage: python .ai edit bug <name>")
                cmd_edit_bug(args[2])
            else:
                raise AiError("Usage: python .ai edit blueprint|roadmap|bug <name>")

        elif command == "revise":
            if len(args) < 4 or args[1].lower() != "feat":
                raise AiError("Usage: python .ai revise feat <name> <aspect>")
            cmd_revise_feat(args[2], args[3])

        elif command == "atomize":
            if len(args) < 4 or args[2].lower() != "for":
                raise AiError("Usage: python .ai atomize <figma_url> for <platform>")
            cmd_atomize(args[1], args[3])

        elif command == "switch":
            if len(args) >= 2 and args[1].lower() == "theme":
                cmd_switch_theme()
            elif len(args) >= 4 and args[1].lower() == "design" and args[2].lower() == "to":
                # legacy: switch design to <platform> — kept for backward compat
                c = _con()
                c.print("[yellow]Tip:[/] Use 'switch theme' for the new interactive theme switcher.")
            else:
                raise AiError("Usage: python .ai switch theme")

        elif command == "execute":
            if len(args) < 2:
                raise AiError("Usage: python .ai execute <prompt>")
            cmd_execute(" ".join(args[1:]))

        # ── Scaffold commands ──────────────────────────────────────────────────
        elif command == "list":
            cmd_list_templates()

        elif command == "init":
            # Parse optional flags: --template=X --stack=Y --fullstack
            import argparse as _ap
            p = _ap.ArgumentParser(add_help=False)
            p.add_argument("--template", "-t", default=None)
            p.add_argument("--stack", default=None)
            p.add_argument("--fullstack", action="store_true")
            p.add_argument("--be", default=None); p.add_argument("--be-out", default="be-svc")
            p.add_argument("--fe", default=None); p.add_argument("--fe-out", default="web")
            p.add_argument("--mobile", default=None); p.add_argument("--mobile-out", default="mobile")
            opts, _ = p.parse_known_args(args[1:])
            if opts.fullstack:
                for plat, default in [("backend","be-svc"),("web","web"),("mobile","mobile")]:
                    _download_platform_interactive(plat, default)
            elif opts.template and opts.stack:
                cmd_scaffold_single(opts.template, opts.stack)
            elif opts.be or opts.fe or opts.mobile:
                cmd_scaffold_fullstack(opts.be, opts.fe, opts.mobile,
                                       be_out=opts.be_out, fe_out=opts.fe_out,
                                       mobile_out=opts.mobile_out)
            else:
                plat = user_select("Select platform:", ["web", "backend", "mobile"])
                _download_platform_interactive(plat, {"web":"web","backend":"be-svc","mobile":"mobile"}[plat])

        elif command == "init-skills":
            import argparse as _ap
            p = _ap.ArgumentParser(add_help=False)
            p.add_argument("--template", "-t", default=None)
            opts, _ = p.parse_known_args(args[1:])
            cmd_install_skills(opts.template)

        elif command == "init-rules":
            import argparse as _ap
            p = _ap.ArgumentParser(add_help=False)
            p.add_argument("--template", "-t", default=None)
            opts, _ = p.parse_known_args(args[1:])
            cmd_install_rules(opts.template)

        elif command == "init-design":
            cmd_install_design()

        elif command == "setup":
            if len(args) < 2:
                raise AiError("Usage: python .ai setup <app-name>")
            # disambiguate: "python .ai setup plan" is the plan command
            if args[1].lower() == "plan":
                cmd_setup_plan()
            else:
                cmd_setup_app(args[1])

        elif command == "run":
            if len(args) < 2:
                raise AiError("Usage: python .ai run <app-name>")
            cmd_run_app(args[1])

        else:
            from rich.markdown import Markdown

            _con().print(f"[bold red]Unknown command:[/] '{command}'\n")
            _con().print(Markdown(HELP))
            sys.exit(1)

    except AiError as e:
        _con().print(f"\n  [bold red]{t('err_generic')}:[/] {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
