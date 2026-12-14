"""Keep one project's development stage and current design question across chats."""

import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile
from uuid import uuid4


STAGES = ("要件定義", "基本設計", "詳細設計", "テスト計画", "実装 Issue の整理", "実装", "検証とレビューへの引き渡し")


def nonblank(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("空の値は指定できません")
    return value.strip()


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="案件のルート（既定は現在のディレクトリ）")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    init = commands.add_parser("init")
    init.add_argument("--stage", choices=STAGES, required=True)
    init.add_argument("--next", type=nonblank, required=True)
    focus = commands.add_parser("focus")
    focus.add_argument("--next", type=nonblank, required=True)
    probe = commands.add_parser("probe").add_subparsers(dest="operation", required=True)
    start = probe.add_parser("start")
    for flag in ("--question", "--done-when", "--return-to"):
        start.add_argument(flag, type=nonblank, required=True)
    finish = probe.add_parser("finish")
    finish.add_argument("--id", dest="probe_id", type=nonblank, required=True)
    finish.add_argument("--result", type=nonblank, required=True)
    advance = commands.add_parser("stage").add_subparsers(dest="operation", required=True).add_parser("advance")
    advance.add_argument("--from", dest="previous", choices=STAGES, required=True)
    advance.add_argument("--to", choices=STAGES, required=True)
    for flag in ("--evidence", "--agreement", "--next"):
        advance.add_argument(flag, type=nonblank, required=True)
    return parser.parse_args()


@contextmanager
def writer_lock(directory):
    # OS releases the lock if a chat or process exits mid-update.
    with (directory / "state.lock").open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def has_text(record, *keys):
    return all(isinstance(record.get(key), str) and record[key].strip() for key in keys)


def valid_probe(probe):
    return (isinstance(probe, dict) and has_text(probe, "question", "done_when", "return_to")
            and ("id" not in probe or has_text(probe, "id")))


def valid_history_entry(event):
    if not isinstance(event, dict):
        return False
    if event.get("kind") == "probe":
        return valid_probe(event) and event.get("stage") in STAGES and has_text(event, "result")
    if event.get("kind") == "stage":
        return event.get("from") in STAGES and event.get("to") in STAGES and has_text(event, "evidence", "agreement")
    return False


def read(path):
    try:
        with path.open(encoding="utf-8") as handle:
            state = json.load(handle)
    except FileNotFoundError:
        return None
    except (ValueError, RecursionError) as error:
        raise ValueError("既存の state.json の形式を確認してください") from error
    if (not isinstance(state, dict) or type(state.get("version")) is not int or state["version"] != 1
            or state.get("stage") not in STAGES or not has_text(state, "next")
            or "probe" not in state or (state["probe"] is not None and not valid_probe(state["probe"]))
            or not isinstance(state.get("history"), list) or not all(map(valid_history_entry, state["history"]))):
        raise ValueError("既存の state.json の形式を確認してください")
    return state


def probe_id(state):
    probe = state["probe"]
    if "id" in probe:
        return probe["id"]
    # Legacy v1 probes had no identifier. Bind the token to the unchanged state,
    # including history, so status remains read-only and old projects can resume.
    encoded = json.dumps(state, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "legacy-" + sha256(encoded).hexdigest()


def update(args, state):
    if args.command == "init":
        if state is not None:
            raise ValueError("初期化済みです。status で再開してください")
        return {"version": 1, "stage": args.stage, "next": args.next, "probe": None, "history": []}
    if state is None:
        raise ValueError("案件のルートを確認し、init で現在の工程を記録してください")
    if args.command == "probe" and args.operation == "finish":
        probe = state["probe"]
        if probe is None:
            raise ValueError("進行中の試作はありません")
        current_id = probe_id(state)
        if args.probe_id != current_id:
            raise ValueError("試作 ID が一致しません。別の試作の結果は記録せず、status で対象を確認してください")
        state["history"].append({"kind": "probe", "stage": state["stage"], "id": current_id,
                                 **{key: probe[key] for key in ("question", "done_when", "return_to")},
                                 "result": args.result})
        state["next"] = probe["return_to"]
        state["probe"] = None
    elif state["probe"] is not None:
        raise ValueError("進行中の試作があります。所見または中断理由を probe finish で記録してください")
    elif args.command == "probe":
        state["probe"] = {"id": uuid4().hex, "question": args.question,
                          "done_when": args.done_when, "return_to": args.return_to}
    elif args.command == "stage":
        if args.previous != state["stage"] or args.to == args.previous:
            raise ValueError("移行元・移行先と現在の工程を確認してください")
        state["history"].append({"kind": "stage", "from": args.previous, "to": args.to,
                                 "evidence": args.evidence, "agreement": args.agreement})
        state["stage"] = args.to
        state["next"] = args.next
    else:
        state["next"] = args.next
    return state


def save(path, state):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as handle:
        temporary = Path(handle.name)
    try:
        temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    args = arguments()
    if not args.project.is_dir():
        raise ValueError("案件のルートが見つかりません")
    path = args.project / ".ai-workflow" / "state.json"
    if args.command == "status":
        state = read(path)
    else:
        path.parent.mkdir(exist_ok=True)
        with writer_lock(path.parent):
            state = update(args, read(path))
            save(path, state)
    if state is None:
        print("未初期化")
        return
    print("現在の工程:", state["stage"])
    if state["probe"]:
        print("試作 ID:", probe_id(state))
        for key, label in (("question", "試作の問い"), ("done_when", "終了条件"), ("return_to", "戻る論点")):
            print(label + ":", state["probe"][key])
    else:
        last = next((e for e in reversed(state["history"]) if e["kind"] == "probe" and e["stage"] == state["stage"]), None)
        if last:
            print("直近の試作結果:", last["result"])
        print("次の論点:", state["next"])


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
