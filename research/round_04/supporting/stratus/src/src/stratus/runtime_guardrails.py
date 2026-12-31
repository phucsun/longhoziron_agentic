"""Hard per-run budget accounting for STRATUS model requests.

Every model call is logged before returning control to the caller. The file is
created with owner-only permissions because prompts and completions can contain
incident data.
"""

from __future__ import annotations

import json
import math
from contextlib import contextmanager
import os
import threading
import time
import uuid
from pathlib import Path
from typing import Any


class BudgetExceeded(RuntimeError):
    pass


def _token_estimate(model: str, messages: list[dict[str, Any]]) -> int:
    # A local byte bound avoids tokenizer downloads and is conservative for
    # UTF-8 text: no tokenizer can emit more ordinary tokens than input bytes.
    size = sum(len(str(m.get("content", "")).encode("utf-8")) for m in messages)
    return max(1, size + 8 * len(messages))


def _rates(model: str) -> tuple[float, float] | None:
    if model == "openai/gpt-4.1-mini-2025-04-14":
        return 0.4e-6, 1.6e-6
    try:
        import litellm

        candidates = (model, model.split("/", 1)[-1])
        for key in candidates:
            info = litellm.model_cost.get(key)
            if info and info.get("input_cost_per_token") is not None and info.get("output_cost_per_token") is not None:
                return float(info["input_cost_per_token"]), float(info["output_cost_per_token"])
    except Exception:
        return None
    return None


class RequestLedger:
    def __init__(self, path: str, max_tokens: int, max_usd: float):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(mode=0o600, exist_ok=True)
        os.chmod(self.path, 0o600)
        self.max_tokens = max(1, int(max_tokens))
        self.max_usd = max(0.0, float(max_usd))
        self.tokens = 0
        self.usd = 0.0
        self._reserved_tokens = 0
        self._reserved_usd = 0.0
        self._lock = threading.Lock()
        if not math.isfinite(max_usd) or max_usd < 0:
            raise ValueError("invalid USD cap")
        with self._transaction():
            pass

    @contextmanager
    def _transaction(self):
        # Serialize admission across processes sharing this ledger on Linux/WSL.
        import fcntl
        with self._lock, self.path.open("r+", encoding="utf-8") as log:
            fcntl.flock(log, fcntl.LOCK_EX)
            self.tokens = 0
            self.usd = 0.0
            completed = set()
            for line in log:
                row = json.loads(line)
                usage = row["usage"]
                cost, count = float(usage["cost_usd"]), int(usage["total_tokens"])
                if count < 0 or not math.isfinite(cost) or cost < 0:
                    raise BudgetExceeded("invalid usage in ledger")
                self.tokens += count
                self.usd += cost
                completed.add(row["request_id"])
            self._reserved_tokens = 0
            self._reserved_usd = 0.0
            for pending in self.path.parent.glob(self.path.name + ".*.pending"):
                item = json.loads(pending.read_text())
                if item["id"] not in completed:
                    self._reserved_tokens += item["tokens"]
                    self._reserved_usd += item["usd"]
            yield completed

    def _pending(self, rid):
        return self.path.with_name(self.path.name + "." + rid + ".pending")

    def begin(
        self,
        model: str,
        messages: list[dict[str, Any]],
        output_cap: int | None = None,
        extra_input: Any = None,
    ) -> dict[str, Any]:
        count_messages = messages
        if extra_input is not None:
            count_messages = [*messages, {"role": "system", "content": json.dumps(extra_input, ensure_ascii=False, default=str)}]
        prompt_bound = _token_estimate(model, count_messages)
        rates = (0.0, 0.0) if model.startswith("mock/") else _rates(model)
        if rates is None:
            raise BudgetExceeded(f"No local price record for model {model}; refusing an unbounded-cost request")
        if any(not math.isfinite(rate) or rate < 0 for rate in rates):
            raise BudgetExceeded("invalid price")
        rid = str(uuid.uuid4())
        with self._transaction():
            remaining_tokens = self.max_tokens - self.tokens - self._reserved_tokens
            max_output = min(int(output_cap or remaining_tokens), remaining_tokens - prompt_bound)
            if max_output < 1:
                raise BudgetExceeded("max-tokens budget exhausted before request")
            estimated_cost = 0.0 if rates is None else prompt_bound * rates[0] + max_output * rates[1]
            if self.usd + self._reserved_usd + estimated_cost > self.max_usd:
                raise BudgetExceeded("max-usd budget would be exceeded by this request")
            with self._pending(rid).open("x") as f:
                json.dump(dict(id=rid,tokens=prompt_bound+max_output,usd=estimated_cost),f)
                f.flush()
                os.fsync(f.fileno())
            self._reserved_tokens += prompt_bound + max_output
            self._reserved_usd += estimated_cost
        return {
            "request_id": rid,
            "model": model,
            "input": {"messages": messages, "extra": extra_input},
            "prompt_bound": prompt_bound,
            "max_output_tokens": max_output,
            "reserved_cost_usd": estimated_cost,
            "rates": rates,
            "started_at": time.time(),
        }

    def finish(self, reservation: dict[str, Any], output: Any, usage: Any, error: str | None = None, mock: bool = False):
        def field(name: str) -> int | None:
            if usage is None:
                return None
            if isinstance(usage, dict):
                value = usage.get(name)
            else:
                value = getattr(usage, name, None)
            return None if value is None else int(value)

        prompt_tokens = field("prompt_tokens")
        completion_tokens = field("completion_tokens")
        total_tokens = field("total_tokens")
        if mock:
            prompt_tokens = completion_tokens = total_tokens = 0
        if total_tokens is None and prompt_tokens is not None and completion_tokens is not None:
            total_tokens = prompt_tokens + completion_tokens

        rates = reservation["rates"]
        actual_cost = 0.0
        if rates and prompt_tokens is not None and completion_tokens is not None:
            actual_cost = prompt_tokens * rates[0] + completion_tokens * rates[1]
        elif not mock:
            total_tokens = reservation["prompt_bound"] + reservation["max_output_tokens"]
            actual_cost = reservation["reserved_cost_usd"]
        rid = reservation["request_id"]
        with self._transaction() as completed:
            if rid in completed or not self._pending(rid).exists():
                raise BudgetExceeded("duplicate or unknown completion")
            self._reserved_tokens -= reservation["prompt_bound"] + reservation["max_output_tokens"]
            self._reserved_usd -= reservation["reserved_cost_usd"]
            if total_tokens is not None:
                self.tokens += total_tokens
            else:
                self.tokens += reservation["prompt_bound"]
            self.usd += actual_cost
            over = self.tokens > self.max_tokens or self.usd > self.max_usd + 1e-12
            row = {
                "request_id": reservation["request_id"],
                "timestamp": time.time(),
                "elapsed_sec": round(time.time() - reservation["started_at"], 6),
                "model": reservation["model"],
                "input": reservation["input"],
                "output": output,
                "usage": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": total_tokens,
                    "estimated_prompt_upper_bound": reservation["prompt_bound"],
                    "cost_usd": actual_cost,
                    "source": "mock" if mock else ("provider" if usage is not None else "estimated"),
                },
                "error": error,
                "budget_after": {"tokens": self.tokens, "usd": self.usd, "over_limit": over},
            }
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
                f.flush()
                os.fsync(f.fileno())
            self._pending(rid).unlink()
        if over:
            raise BudgetExceeded("provider usage exceeded a configured hard budget; run stopped")


class MockInferenceBackend:
    """No-network adapter used only by the explicit smoke path."""

    def __init__(self, ledger: RequestLedger | None, command: str):
        self.ledger = ledger
        self.command = command

    def inference(self, system_prompt: str, input: str, tools: list[Any] | None = None) -> str:
        messages = [{"role": "system", "content": system_prompt}, {"role": "user", "content": input}]
        reservation = self.ledger.begin("mock/no-network", messages, 256) if self.ledger else None
        command = self.command
        if os.getenv("STRATUS_MOCK_RETRY45") == "1" and "targetPort to 19090." in input:
            command = command.replace('"targetPort":9090', '"targetPort":19090')
        answer = f"```bash\n{command}\n```"
        if reservation:
            self.ledger.finish(reservation, answer, None, mock=True)
        return answer


def install_offline_mock_tokenizer():
    """Install a byte tokenizer before CrewAI imports tiktoken's remote ranks.

    This tokenizer is only for no-network smoke runs. Mock request accounting
    records zero provider tokens; real benchmark runs keep CrewAI's normal
    tokenizer and model usage accounting.
    """
    import tiktoken

    encoding = tiktoken.Encoding(
        name="stratus_mock_bytes",
        pat_str=r"(?s).",
        mergeable_ranks={bytes([value]): value for value in range(256)},
        special_tokens={"<|endoftext|>": 256},
    )
    tiktoken.get_encoding = lambda _name: encoding
    tiktoken.encoding_for_model = lambda _model: encoding
    return encoding


class PilotBatch:
    """Frozen Paper 1 pilot. Integer nano-USD, one local SQLite DB per batch.

    A reservation survives process death and is never released by time alone.
    One worker owns each episode. Resume by skipping started IDs, never replaying
    an uncertain transport. Administrative deletion/copying of the DB is unsafe.
    """
    model = "gpt-4.1-mini-2025-04-14"
    limit = 20_000_000_000
    context = 1_047_576
    output = 2048
    maximum = context * 400 + output * 1600

    @staticmethod
    def _path():
        p = Path(os.environ.get("STRATUS_BATCH_LEDGER", ""))
        if not p.is_absolute():
            raise BudgetExceeded("absolute STRATUS_BATCH_LEDGER required")
        return p

    @classmethod
    @contextmanager
    def _db(cls):
        import sqlite3
        db = sqlite3.connect(cls._path().as_uri() + "?mode=rw", uri=True)
        try:
            db.execute("PRAGMA synchronous=FULL")
            with db:
                db.execute("BEGIN IMMEDIATE")
                yield db
        finally:
            db.close()

    @classmethod
    def create(cls):
        cls._path().touch(mode=0o600, exist_ok=False)
        with cls._db() as db:
            db.execute("CREATE TABLE episodes(id TEXT PRIMARY KEY)")
            db.execute("CREATE TABLE calls(id TEXT PRIMARY KEY, episode TEXT, state TEXT, nano INTEGER NOT NULL CHECK(nano>=0))")

    @classmethod
    def status(cls):
        with cls._db() as db:
            return dict(episodes=[x[0] for x in db.execute("SELECT id FROM episodes")],
                        by_state_count_nano_usd=db.execute("SELECT state,count(*),sum(nano) FROM calls GROUP BY state").fetchall(),
                        remaining_nano_usd=cls.limit-db.execute("SELECT coalesce(sum(nano),0) FROM calls").fetchone()[0])

    def __init__(self, ledger):
        import sqlite3
        self.ledger = ledger
        self.episode = os.environ.get("STRATUS_EPISODE_ID", "").strip()
        if not self.episode or ledger.max_usd != 20:
            raise BudgetExceeded("pilot requires unique episode ID and --max-usd 20")
        with self._db() as db:
            try:
                db.execute("INSERT INTO episodes VALUES (?)", (self.episode,))
            except sqlite3.IntegrityError as exc:
                raise BudgetExceeded("episode already started") from exc

    def reserve(self, rid):
        import sqlite3
        from datetime import datetime, timezone
        with self._db() as db:
            if datetime.now(timezone.utc) >= datetime(2027, 1, 14, tzinfo=timezone.utc):
                raise BudgetExceeded("pilot pricing/model window expired")
            total = db.execute("SELECT coalesce(sum(nano),0) FROM calls").fetchone()[0]
            if total + self.maximum > self.limit:
                raise BudgetExceeded("insufficient remaining batch budget")
            try:
                db.execute("INSERT INTO calls VALUES (?,?,?,?)", (rid,self.episode,"pending",self.maximum))
            except sqlite3.IntegrityError as exc:
                raise BudgetExceeded("duplicate request") from exc

    def settle(self, rid, usage):
        # Cached input billed at the uncached rate in our conservative accounting.
        amount, state = self.maximum, "uncertain"
        if isinstance(usage, dict):
            p, c, t = (usage.get(k) for k in ("prompt_tokens","completion_tokens","total_tokens"))
            if (all(type(v) is int for v in (p,c,t)) and 0 < p <= self.context
                    and 0 <= c <= self.output and t == p+c):
                amount, state = p*400 + c*1600, "usage"
        with self._db() as db:
            changed = db.execute("UPDATE calls SET state=?, nano=? WHERE id=? AND episode=? AND state='pending'",
                                 (state,amount,rid,self.episode)).rowcount
            if changed != 1:
                raise BudgetExceeded("duplicate or unknown settlement")
        return state

    def chat(self, messages, key, stop=None, tools=None):
        import httpx
        body = dict(model=self.model, messages=messages, temperature=0, top_p=.95,
                    seed=10, max_completion_tokens=self.output, n=1, stream=False,
                    service_tier="default")
        if stop:
            body["stop"] = stop
        if tools:
            if any(x.get("type") != "function" for x in tools):
                raise BudgetExceeded("no hosted tools")
            body["tools"] = tools
        r = self.ledger.begin("openai/"+self.model, messages, self.output,
                              extra_input={"tools":tools} if tools else None)
        body["max_completion_tokens"] = r["max_output_tokens"]
        rid = r["request_id"]
        self.reserve(rid)
        try:
            with httpx.Client(transport=httpx.HTTPTransport(retries=0), timeout=120,
                              follow_redirects=False, trust_env=False) as client:
                response = client.post("https://api.openai.com/v1/chat/completions",
                                       headers={"Authorization":"Bearer "+key, "X-Client-Request-Id":rid},
                                       json=body)
                response.raise_for_status()
                data = response.json()
                msg = data["choices"][0]["message"]
                answer = msg.get("content")
                if msg.get("tool_calls"):
                    fn = msg["tool_calls"][0]["function"]
                    answer = (fn["name"], json.loads(fn["arguments"]))
        except Exception as exc:
            self.settle(rid, None)
            self.ledger.finish(r, None, None, error=type(exc).__name__)
            raise
        valid = self.settle(rid, data.get("usage")) == "usage"
        self.ledger.finish(r, answer, data["usage"] if valid else None)
        if not valid:
            raise BudgetExceeded("missing or invalid provider usage; full batch reservation charged")
        return answer
