#!/usr/bin/env python3
import glob
import json
import os
import re
import subprocess
import sys
from collections import Counter, OrderedDict
from datetime import datetime, timezone

# Restrained, low-glare dark terminal palette (strict 2-accent hierarchy)
RESET = "\033[0m"
LABEL = "\033[38;2;108;118;148m"   # Left column labels & secondary metadata
DIM = "\033[38;2;78;86;112m"       # Separators, counts, timestamps
TEXT = "\033[38;2;208;216;236m"    # Primary readable text
SKY = "\033[38;2;125;207;255m"     # Primary accent: Model & Skills
MINT = "\033[38;2;96;206;176m"     # Healthy / positive status
AMBER = "\033[38;2;224;175;104m"   # Warning / modified state
ROSE = "\033[38;2;240;118;140m"    # Critical / error state

DOT = f" {DIM}·{RESET} "
GAP = "   "

TOOL_LABELS = {
    "run_command": "Bash",
    "read_file": "Read",
    "edit_file": "Edit",
    "write_file": "Write",
    "search_web": "Web",
    "invoke_subagent": "Agent",
    "call_mcp_tool": "MCP",
}

TOOL_ICONS = {
    "Bash": "❯",
    "Read": "◎",
    "Edit": "✎",
    "Write": "✎",
    "Web": "⊕",
    "Agent": "◈",
    "MCP": "⌘",
}


def fmt_tokens(n):
    if not n:
        return "0"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}k"
    return str(int(n))


def fmt_duration(sec):
    if not sec or sec <= 0:
        return ""
    sec = int(sec)
    d, rem = divmod(sec, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    if d > 0:
        return f"{d}d{h}h"
    if h > 0:
        return f"{h}h{m}m"
    if m > 0:
        return f"{m}m"
    return f"{s}s"


def solid_bar(pct, width=12, invert=False):
    pct = max(0.0, min(100.0, float(pct)))
    filled = int(round(pct / 100.0 * width))
    if pct > 0 and filled == 0:
        filled = 1
    empty = width - filled

    good = (pct >= 50) if invert else (pct < 60)
    warn = (20 <= pct < 50) if invert else (60 <= pct < 80)

    if good:
        fg_bg = "\033[48;2;86;196;166m"
        em_bg = "\033[48;2;35;39;54m"
        txt_col = MINT
    elif warn:
        fg_bg = "\033[48;2;224;175;104m"
        em_bg = "\033[48;2;48;42;30m"
        txt_col = AMBER
    else:
        fg_bg = "\033[48;2;240;118;140m"
        em_bg = "\033[48;2;54;32;40m"
        txt_col = ROSE
    return f"{fg_bg}{' ' * filled}{em_bg}{' ' * empty}{RESET} {txt_col}{pct:>2.0f}%{RESET}"


def pct_color(pct, invert=True):
    good = (pct >= 50) if invert else (pct < 60)
    warn = (20 <= pct < 50) if invert else (60 <= pct < 80)
    if good:
        return MINT
    if warn:
        return AMBER
    return ROSE


ROW_ICONS = {
    "Model": "◆",
    "Context": "▤",
    "Quota": "◔",
    "Tools": "⚙",
    "Skills": "✦",
}


def row(label, content):
    icon = ROW_ICONS.get(label, "•")
    return f"{LABEL}{icon} {label:<8}{RESET} {content}"


def get_git_info(cwd):
    if not cwd or not os.path.isdir(cwd):
        return "", ""
    try:
        branch = subprocess.check_output(
            ["git", "-C", cwd, "rev-parse", "--abbrev-ref", "HEAD"],
            stderr=subprocess.DEVNULL,
            timeout=0.2,
            text=True,
        ).strip()
        if not branch:
            return "", ""
    except Exception:
        return "", ""

    dirty = 0
    try:
        status = subprocess.check_output(
            ["git", "-C", cwd, "status", "--porcelain"],
            stderr=subprocess.DEVNULL,
            timeout=0.2,
            text=True,
        ).splitlines()
        dirty = len(status)
    except Exception:
        pass

    sync = ""
    try:
        lr = subprocess.check_output(
            ["git", "-C", cwd, "rev-list", "--left-right", "--count", "@{u}...HEAD"],
            stderr=subprocess.DEVNULL,
            timeout=0.2,
            text=True,
        ).strip().split()
        if len(lr) == 2:
            behind, ahead = int(lr[0]), int(lr[1])
            s_parts = []
            if ahead > 0:
                s_parts.append(f"↑{ahead}")
            if behind > 0:
                s_parts.append(f"↓{behind}")
            if s_parts:
                sync = " " + "".join(s_parts)
    except Exception:
        pass

    if dirty > 0:
        branch_tag = f" {AMBER}({branch}{sync} *{dirty}){RESET}"
    else:
        branch_tag = f" {MINT}({branch}{sync}){RESET}"

    diff_str = ""
    try:
        stat = subprocess.check_output(
            ["git", "-C", cwd, "diff", "--shortstat"],
            stderr=subprocess.DEVNULL,
            timeout=0.2,
            text=True,
        ).strip()
        if stat:
            f_m = re.search(r"(\d+)\s+file", stat)
            i_m = re.search(r"(\d+)\s+insertion", stat)
            d_m = re.search(r"(\d+)\s+deletion", stat)
            files = int(f_m.group(1)) if f_m else 0
            ins = int(i_m.group(1)) if i_m else 0
            dels = int(d_m.group(1)) if d_m else 0
            if files or ins or dels:
                parts = [f"{LABEL}Δ {files}f{RESET}"]
                if ins:
                    parts.append(f"{MINT}+{ins}{RESET}")
                if dels:
                    parts.append(f"{ROSE}-{dels}{RESET}")
                diff_str = " ".join(parts)
    except Exception:
        pass

    return branch_tag, diff_str


def parse_iso_ts(ts):
    if not ts or not isinstance(ts, str):
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None


def find_transcript_path(data):
    path = data.get("transcript_path")
    if path and os.path.isfile(path):
        return path
    sid = data.get("session_id") or data.get("conversation_id")
    if sid:
        candidate = os.path.expanduser(
            f"~/.gemini/antigravity-cli/brain/{sid}/.system_generated/logs/transcript.jsonl"
        )
        if os.path.isfile(candidate):
            return candidate
    pattern = os.path.expanduser(
        "~/.gemini/antigravity-cli/brain/*/.system_generated/logs/transcript.jsonl"
    )
    candidates = glob.glob(pattern)
    if candidates:
        try:
            return max(candidates, key=os.path.getmtime)
        except Exception:
            return None
    return None


def parse_transcript(data):
    info = {
        "tools": Counter(),
        "tool_status": {},
        "skills": [],
        "edited_files": set(),
        "turns": 0,
        "duration_sec": 0,
        "cache_hit_pct": None,
        "errors": 0,
        "subagents": 0,
    }
    path = find_transcript_path(data)
    if not path:
        return info

    seen_skills = set()
    first_ts = None
    last_in = 0
    last_cache = 0
    last_tool_label = None

    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except Exception:
                    continue

                if first_ts is None:
                    first_ts = parse_iso_ts(obj.get("created_at"))

                t = obj.get("type")
                if t == "USER_INPUT":
                    info["turns"] += 1
                elif t == "PLANNER_RESPONSE":
                    if obj.get("status") == "ERROR":
                        info["errors"] += 1
                    in_t = obj.get("input_tokens") or 0
                    ca_t = obj.get("cache_read_tokens") or 0
                    if in_t > 0:
                        last_in = in_t
                        last_cache = ca_t

                step_status = (obj.get("status") or "").upper()
                for tc in obj.get("tool_calls") or []:
                    if not isinstance(tc, dict):
                        continue
                    name = tc.get("name") or tc.get("tool_name") or ""
                    if not name:
                        continue
                    if name == "invoke_subagent":
                        info["subagents"] += 1
                    label = TOOL_LABELS.get(name, name)
                    info["tools"][label] += 1
                    info["tool_status"][label] = step_status or "DONE"
                    last_tool_label = label
                    args = tc.get("args") or tc.get("arguments") or {}
                    if isinstance(args, dict):
                        p = args.get("Path") or args.get("path") or ""
                        if isinstance(p, str):
                            p = p.strip("\"'")
                            if p.endswith("/SKILL.md"):
                                sk = os.path.basename(os.path.dirname(p))
                                if sk and sk not in seen_skills:
                                    seen_skills.add(sk)
                                    info["skills"].append(sk)
                            elif name in ("edit_file", "write_file") and p:
                                info["edited_files"].add(p)
                if not obj.get("tool_calls") and step_status == "ERROR" and last_tool_label:
                    info["tool_status"][last_tool_label] = "ERROR"
    except Exception:
        pass

    if first_ts is not None:
        now = datetime.now(timezone.utc)
        info["duration_sec"] = max(0, int((now - first_ts).total_seconds()))

    if last_in > 0 and last_cache > 0:
        info["cache_hit_pct"] = min(100.0, (last_cache / last_in) * 100.0)

    return info


def parse_bucket_name(bucket):
    b_low = bucket.lower()
    if "5h" in b_low or "five" in b_low:
        window = "5h"
    elif "week" in b_low or "7d" in b_low:
        window = "7d"
    else:
        window = "cap"

    group = re.sub(r"[-_]?(5h|five[-_]?hour|weekly|week|7d)[- _]?", "", b_low).strip("-_ ")
    if not group:
        group = "Quota"
    elif group == "3p" or "3p" in group or "claude" in group:
        group = "Claude"
    elif "gemini" in group:
        group = "Gemini"
    elif "argon" in group:
        group = "Argon"
    else:
        group = group.upper() if len(group) <= 3 else group.capitalize()
    return group, window


def build_quota_content(data, active_model_name):
    groups = OrderedDict()

    quota = data.get("quota")
    if isinstance(quota, dict) and quota:
        for bucket, info in quota.items():
            if not isinstance(info, dict) or info.get("disabled"):
                continue
            rem_frac = info.get("remaining_fraction")
            if rem_frac is None:
                continue
            rem_pct = max(0.0, min(100.0, float(rem_frac) * 100.0))
            group, window = parse_bucket_name(bucket)
            dur = fmt_duration(info.get("reset_in_seconds"))
            groups.setdefault(group, []).append((window, rem_pct, dur))

    if not groups and isinstance(data.get("rate_limits"), dict):
        rl = data["rate_limits"]
        for key, window in (("five_hour", "5h"), ("seven_day", "7d")):
            info = rl.get(key)
            if not isinstance(info, dict):
                continue
            used_pct = info.get("used_percentage")
            if used_pct is None:
                continue
            rem_pct = max(0.0, min(100.0, 100.0 - float(used_pct)))
            groups.setdefault("Quota", []).append((window, rem_pct, ""))

    if not groups:
        return ""

    # Sort active model's quota group first
    m_low = active_model_name.lower()

    def group_sort_key(item):
        g = item[0].lower()
        if g in m_low:
            return (0, g)
        if g == "gemini":
            return (1, g)
        return (2, g)

    sorted_groups = sorted(groups.items(), key=group_sort_key)

    group_strs = []
    for gname, entries in sorted_groups:
        entries.sort(key=lambda x: (0 if x[0] == "5h" else 1 if x[0] == "7d" else 2))
        e_strs = []
        for win, rem_pct, dur in entries:
            col = pct_color(rem_pct, invert=True)
            s = f"{LABEL}{win}{RESET} {col}{rem_pct:.0f}%{RESET}"
            if dur and rem_pct < 99.95:
                s += f" {DIM}({dur}){RESET}"
            e_strs.append(s)
        group_strs.append(f"{TEXT}{gname}{RESET} " + DOT.join(e_strs))

    return GAP.join(group_strs)


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        print(f"{SKY}[Antigravity]{RESET}")
        return

    tr = parse_transcript(data)
    lines = []

    # --- Line 1: Header (Model, Workspace, Session meta, Clock) ---
    model = data.get("model") or {}
    model_name = (
        model.get("display_name")
        or model.get("name")
        or model.get("id")
        or "Antigravity"
    )
    effort = data.get("effort") or data.get("reasoning_effort") or model.get("effort")
    if isinstance(effort, dict):
        effort = effort.get("level")
    if effort and effort.lower() not in model_name.lower():
        model_tag = f"{SKY}[{model_name} ◔ {effort}]{RESET}"
    else:
        model_tag = f"{SKY}[{model_name}]{RESET}"

    ws = data.get("workspace") or {}
    cwd = ws.get("current_dir") or data.get("cwd") or ""
    folder = os.path.basename(cwd.rstrip("/")) if cwd else ""
    git_tag, git_diff = get_git_info(cwd)

    header_left = [model_tag]
    if folder:
        header_left.append(f"{TEXT}{folder}{RESET}{git_tag}")

    header_right = []
    if tr["duration_sec"] > 0:
        header_right.append(f"⏱ {fmt_duration(tr['duration_sec'])}")
    if tr["turns"] > 0:
        header_right.append(f"{tr['turns']}T")
    header_right.append(datetime.now().strftime("%H:%M"))

    line1 = row("Model", DOT.join(header_left) + GAP + f"{LABEL}{DOT.join(header_right)}{RESET}")
    lines.append(line1)

    # --- Line 2: Context & Token Flow ---
    ctx = data.get("context_window") or {}
    used_pct = ctx.get("used_percentage")
    if used_pct is None:
        used_pct = ctx.get("used_percent", 0)
    win_size = ctx.get("context_window_size") or ctx.get("total_tokens")
    in_tok = ctx.get("total_input_tokens")
    out_tok = ctx.get("total_output_tokens")
    cost = data.get("cost") or {}
    est_cost = cost.get("total_cost_usd") or cost.get("estimated")

    ctx_parts = [solid_bar(used_pct or 0, width=12, invert=False)]
    if win_size:
        used_tok = ctx.get("used_tokens")
        if used_tok is None:
            used_tok = int(win_size * float(used_pct or 0) / 100.0)
        ctx_parts.append(f"{LABEL}{fmt_tokens(used_tok)}/{fmt_tokens(win_size)}{RESET}")

    flow_parts = []
    if in_tok is not None or out_tok is not None:
        flow_parts.append(f"{LABEL}↑{fmt_tokens(in_tok)} ↓{fmt_tokens(out_tok)}{RESET}")
    if tr["cache_hit_pct"] is not None:
        flow_parts.append(f"{MINT}⚡{tr['cache_hit_pct']:.0f}%{RESET}")
    if est_cost is not None:
        flow_parts.append(f"{LABEL}${float(est_cost):.2f}{RESET}")
    if flow_parts:
        ctx_parts.append(DOT.join(flow_parts))

    lines.append(row("Context", GAP.join(ctx_parts)))

    # --- Line 3: Quota Pools (active model first) ---
    quota_content = build_quota_content(data, model_name)
    if quota_content:
        lines.append(row("Quota", quota_content))

    # --- Line 4: Tools & Workspace Changes ---
    tool_items = []
    for name, cnt in tr["tools"].most_common(5):
        st = tr["tool_status"].get(name, "DONE")
        if st == "ERROR":
            icon = f"{ROSE}✗{RESET}"
        elif st in ("RUNNING", "IN_PROGRESS", "PENDING"):
            icon = f"{AMBER}◐{RESET}"
        else:
            icon = f"{MINT}{TOOL_ICONS.get(name, '•')}{RESET}"
        tool_items.append(f"{icon} {TEXT}{name}{RESET} {DIM}×{cnt}{RESET}")

    extra_items = []
    if git_diff:
        extra_items.append(git_diff)
    elif tr["edited_files"]:
        extra_items.append(f"{AMBER}Δ {len(tr['edited_files'])}f edited{RESET}")
    if tr["subagents"] > 0:
        extra_items.append(f"{LABEL}◈ Agents ×{tr['subagents']}{RESET}")
    if tr["errors"] > 0:
        extra_items.append(f"{ROSE}✗ Err ×{tr['errors']}{RESET}")

    act_sections = []
    if tool_items:
        act_sections.append(DOT.join(tool_items))
    if extra_items:
        act_sections.append(DOT.join(extra_items))
    if act_sections:
        lines.append(row("Tools", GAP.join(act_sections)))

    # --- Line 5: Skills ---
    skills = tr["skills"]
    if skills:
        sk_str = DOT.join(f"{SKY}{sk}{RESET}" for sk in skills[:4])
        lines.append(row("Skills", sk_str))

    print("\n".join(lines))


if __name__ == "__main__":
    main()
