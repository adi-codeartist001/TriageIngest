"""Answer generation: the "G" in RAG, plus the end-task metrics from the synopsis evaluation plan
(Exact Match, token F1, faithfulness / groundedness).

The generator is held FIXED across every ingestion configuration (same model, same prompt, temperature 0, same k),
so any difference in answer quality comes from the ingestion path alone (synopsis, Ch. 3).

Backend: Groq's OpenAI-compatible chat API. The key is read from the environment or from a `.env` file in the repo
root (`GROQ_API_KEY=...`; `.env` is git-ignored). Never hard-code the key.
Every request/response is cached in a JSONL file keyed by a hash of (model, messages), so re-runs are free and an
interrupted run resumes where it stopped."""
import os, re, json, time, hashlib, pathlib, string, urllib.request, urllib.error

URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "qwen/qwen3.8-27b"   # available on the team's Groq key (Dec 2026), non-reasoning mode; override with GROQ_MODEL
NOT_FOUND = "NOT FOUND"

SYSTEM = ("You answer questions about ingested documents using ONLY the numbered context passages and the table lookup "
          "result given to you. Reply with the answer value only (for example a number such as 412.7), with no units, "
          f"words or explanation. If the context does not contain the answer, reply exactly: {NOT_FOUND}")

JUDGE_SYSTEM = ("You check whether an answer is supported by the given context. Reply with exactly one word: "
                "YES if the context states this answer for this question, otherwise NO.")


class QuotaExhausted(RuntimeError):
    """daily token/request quota used up: stop the run (cached answers are kept; re-run later to resume)"""


class _RateLimited(Exception):
    """per-minute limit or transient error on one key: try another key or wait `wait` seconds"""
    def __init__(self, wait): super().__init__(wait); self.wait = wait


def _secs(s):
    """Groq reset headers look like '2.78s', '1m26.4s' or '310ms'"""
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m(?!s))?(?:([\d.]+)s)?(?:([\d.]+)ms)?", s.strip() or "0s")
    if not m: return 5.0
    h, mi, se, ms = (float(x) if x else 0.0 for x in m.groups()); return h * 3600 + mi * 60 + se + ms / 1000


def load_env(path=None):
    """minimal .env reader (KEY=VALUE lines); existing environment variables win"""
    for p in ([pathlib.Path(path)] if path else [pathlib.Path(".env"), pathlib.Path(__file__).resolve().parent.parent / ".env"]):
        if p.exists():
            for line in p.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            return


def api_keys():
    """all Groq keys from the environment / .env: GROQ_API_KEY, GROQ_API_KEY_2 ... GROQ_API_KEY_9, or GROQ_API_KEYS=k1,k2.
    Used in order; when one key's daily quota is used up the client falls back to the next. Groq quotas are per
    ORGANISATION, so extra keys only help if they come from different Groq accounts (e.g. each teammate's own key)."""
    load_env(); keys = [os.environ.get("GROQ_API_KEY")] + [os.environ.get(f"GROQ_API_KEY_{i}") for i in range(2, 10)]
    keys += (os.environ.get("GROQ_API_KEYS") or "").split(","); out = []
    for k in keys:
        k = (k or "").strip()
        if k and k not in out: out.append(k)
    return out


class GroqLLM:
    def __init__(self, model=None, key=None, cache_path="results/llm/cache.jsonl", max_tokens=32, timeout=60, verbose=True):
        self.keys = [key] if key else api_keys(); self.ki = 0; self.key = self.keys[0] if self.keys else None
        self.dead, self.wait_until, self.used, self.limits, self.verbose = set(), {}, {}, {}, verbose
        self.model = model or os.environ.get("GROQ_MODEL", DEFAULT_MODEL); self.max_tokens = max_tokens; self.timeout = timeout
        self.cache_path = pathlib.Path(cache_path); self.cache = {}; self.calls = self.hits = self.tokens = 0
        if self.cache_path.exists():
            for line in self.cache_path.read_text().splitlines():
                if line.strip():
                    r = json.loads(line); self.cache[r["key"]] = r["out"]

    def _model_params(self):
        """reasoning models spend completion tokens on hidden reasoning: switch it off (Qwen3) or keep it low (gpt-oss)"""
        if self.model.startswith("qwen/qwen3"): return dict(max_tokens=self.max_tokens, reasoning_effort="none")
        if self.model.startswith("openai/gpt-oss"): return dict(max_tokens=max(self.max_tokens, 300), reasoning_effort="low", include_reasoning=False)
        return dict(max_tokens=self.max_tokens)

    def _key(self, messages): return hashlib.sha256(json.dumps([self.model, self.max_tokens, messages], sort_keys=True).encode()).hexdigest()

    def chat(self, messages, retries=8):
        """cached answer, else one API call. Keys are used round-robin (each key = one Groq account with its own
        per-minute and per-day limits); a key whose daily quota is used up is dropped for the rest of the run."""
        k = self._key(messages)
        if k in self.cache: self.hits += 1; return self.cache[k]
        if not self.keys: raise RuntimeError("GROQ_API_KEY not set: put GROQ_API_KEY=... in a .env file in the repo root")
        body = json.dumps(dict(model=self.model, messages=messages, temperature=0, **self._model_params())).encode()
        est = len(body) / 3 + 64; last = None; fails = 0   # rough token estimate for the per-minute window
        while fails < retries * max(1, len(self.keys)):
            alive = [i for i in range(len(self.keys)) if i not in self.dead]
            if not alive: raise QuotaExhausted(f"all {len(self.keys)} Groq key(s) have used their daily quota for {self.model}. Last error: {last}")
            ready = [i for i in alive if self.wait_until.get(i, 0) <= time.time()]
            if not ready: time.sleep(max(0.2, min(self.wait_until[i] for i in alive) - time.time())); continue
            i = min(ready, key=lambda j: self.used.get(j, 0)); self.ki = i; self.key = self.keys[i]
            try:
                out = self._call(body, i, est); break
            except QuotaExhausted as e:
                last = e; self.dead.add(i)
                if self.verbose: print(f"  [groq] key #{i + 1} out of daily quota ({len(alive) - 1} left)", flush=True)
            except _RateLimited as e:
                self.wait_until[i] = time.time() + e.wait; fails += 1; last = f"rate limited, retry in {e.wait:.0f}s"
        else: raise RuntimeError(f"Groq: gave up after repeated rate limits/errors ({last})")
        self.cache[k] = out; self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.cache_path, "a") as f: f.write(json.dumps(dict(key=k, model=self.model, out=out)) + "\n")
        return out

    def _call(self, body, i, est):
        headers = {"Authorization": f"Bearer {self.keys[i]}", "Content-Type": "application/json", "User-Agent": "triageingest/1.0"}
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, data=body, headers=headers), timeout=self.timeout) as r:
                data = json.loads(r.read()); lim = {h: r.headers.get(h) for h in r.headers if h.startswith("x-ratelimit")}
        except urllib.error.HTTPError as e:
            msg = e.read()[:400].decode("utf-8", "replace")
            if e.code == 429 and ("per day" in msg or e.headers.get("x-should-retry") == "false"):   # daily quota: waiting will not help
                raise QuotaExhausted(f"Groq daily limit reached for {self.model}: {msg}") from None
            if e.code in (429, 500, 502, 503, 504):
                w = e.headers.get("retry-after"); raise _RateLimited(float(w) + 0.5 if w else 5.0) from None
            raise RuntimeError(f"Groq API error {e.code}: {msg}") from None
        except (urllib.error.URLError, TimeoutError):
            raise _RateLimited(5.0) from None
        self.calls += 1; self.used[i] = self.used.get(i, 0) + 1; self.tokens += data.get("usage", {}).get("total_tokens", 0); self.limits = lim
        rem = lim.get("x-ratelimit-remaining-tokens")
        if rem is not None and float(rem) < est: self.wait_until[i] = time.time() + _secs(lim.get("x-ratelimit-reset-tokens") or "5s") + 0.3
        return (data["choices"][0]["message"]["content"] or "").strip()

    def models(self):
        load_env(); req = urllib.request.Request("https://api.groq.com/openai/v1/models", headers={"Authorization": f"Bearer {self.key}", "User-Agent": "triageingest/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r: return sorted(m["id"] for m in json.loads(r.read())["data"])


def build_messages(question, chunks, sql_value=None):
    ctx = "\n".join(f"[{i + 1}] {c}" for i, c in enumerate(chunks))
    sql = f"\n[table lookup] {sql_value}" if sql_value is not None else "\n[table lookup] no match"
    return [dict(role="system", content=SYSTEM), dict(role="user", content=f"Context:\n{ctx}{sql}\n\nQuestion: {question}\nAnswer:")]


def answer(llm, question, chunks, sql_value=None): return llm.chat(build_messages(question, chunks, sql_value))


def judge(llm, question, chunks, sql_value, pred):
    """optional LLM-as-judge faithfulness check (one extra call per answer)"""
    ctx = "\n".join(f"[{i + 1}] {c}" for i, c in enumerate(chunks)) + (f"\n[table lookup] {sql_value}" if sql_value is not None else "")
    out = llm.chat([dict(role="system", content=JUDGE_SYSTEM), dict(role="user", content=f"Context:\n{ctx}\n\nQuestion: {question}\nAnswer: {pred}\nSupported?")])
    return out.strip().upper().startswith("YES")


# ------------------------------------------------------------------ metrics (SQuAD-style normalisation)
_NUM = re.compile(r"-?\d+(?:,\d{3})*(?:\.\d+)?")


def normalize(s):
    s = s.lower().replace(",", ""); s = "".join(ch for ch in s if ch not in set(string.punctuation) - {"."})
    s = re.sub(r"\b(a|an|the|rs|crore|thousand|inr)\b", " ", s); s = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", s)
    return " ".join(s.split())


def exact_match(pred, gold): return float(normalize(pred) == normalize(gold))


def token_f1(pred, gold):
    p, g = normalize(pred).split(), normalize(gold).split()
    if not p or not g: return float(p == g)
    common = sum(min(p.count(t), g.count(t)) for t in set(p))
    if common == 0: return 0.0
    pr, rc = common / len(p), common / len(g); return 2 * pr * rc / (pr + rc)


def first_number(s):
    m = _NUM.search(s); return float(m.group().replace(",", "")) if m else None


def numeric_match(pred, gold):
    a, b = first_number(pred), first_number(gold)
    return float(a is not None and b is not None and abs(a - b) <= 1e-6 * max(1.0, abs(b)))


def abstained(pred): return NOT_FOUND.lower() in pred.lower() or not pred.strip()


def grounded(pred, chunks, sql_value=None):
    """deterministic faithfulness: the answer value literally occurs in the context the model was given
    (number with digit boundaries, otherwise the normalised string)"""
    ctx = " ".join(chunks) + (f" {sql_value}" if sql_value is not None else ""); x = first_number(pred)
    if x is not None:
        nums = {float(m.replace(",", "")) for m in _NUM.findall(ctx)}; return any(abs(x - n) <= 1e-6 * max(1.0, abs(n)) for n in nums)
    p = normalize(pred); return bool(p) and p in normalize(ctx)


def score(pred, gold, chunks, sql_value=None):
    ab = abstained(pred); gr = (not ab) and grounded(pred, chunks, sql_value)
    em = exact_match(pred, gold); nm = numeric_match(pred, gold)
    return dict(em=em, f1=token_f1(pred, gold), correct=max(em, nm), abstain=float(ab), grounded=float(gr),
                faithful=float(ab or gr), hallucinated=float((not ab) and not gr))


# ------------------------------------------------------------------ "llmsql": LLM text-to-SQL over the extracted tables (pipeline.SqlStore)
SQL_SYSTEM = ("You write one SQLite SELECT statement that answers the question from the tables described. Use only the table and column names given "
              "(c0, c1, ...). Cell values are TEXT; compare with lower(...) and use CAST(... AS REAL) for numbers. Return only the SQL, no explanation. "
              "If no table can answer the question, reply exactly: NONE")
_SAFE = re.compile(r"^\s*select\b", re.I)
_BAD = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|detach|pragma|replace|vacuum)\b|;\s*\S", re.I)


def pick_tables(store, question, top=3):
    """tables whose context / column names / row labels overlap the question most (a cheap pre-filter so the prompt stays small)"""
    import pipeline as P
    qw = set(P.tok_ret(question)); sc = []
    for m in store.meta:
        words = set(P.tok_ret(m["ctx"] + " " + " ".join(m["cols"]))) | {w for e in m["ents"] for w in P.tok_ret(e)}
        n = len(qw & words)
        if n: sc.append((n, m["i"]))
    return [i for _, i in sorted(sc, reverse=True)[:top]]


def table_prompt(store, i, rows=4):
    m = store.meta[i]; r = store.con.execute(f"SELECT * FROM t{i} LIMIT {rows}").fetchall()
    return f"table t{i} (about: {m['ctx'][:80]}) columns: " + ", ".join(f"c{j}={c[:30]}" for j, c in enumerate(m["cols"])) + "\n  rows: " + " / ".join("|".join(str(x)[:20] for x in row) for row in r)


def run_sql(store, sql):
    """execute one read-only SELECT; returns the first cell of the first row or None"""
    sql = sql.strip().strip("`").strip()
    if sql.lower().startswith("sql"): sql = sql[3:].strip()
    if not _SAFE.match(sql) or _BAD.search(sql): return None
    try:
        store.con.execute("PRAGMA query_only = ON"); r = store.con.execute(sql).fetchone()
    except Exception: return None
    finally: store.con.execute("PRAGMA query_only = OFF")
    return None if not r or r[0] is None else str(r[0])


def make_sql_hook(llm, max_tokens_total=150_000):
    """returns a function (question, SqlStore) -> value or None. Fails fast: on a quota/rate error the hook switches itself off for the rest of the run
    and a token budget caps the spend. Prompts and answers are cached by the llm object."""
    st = dict(off=False, calls=0)

    def hook(question, store):
        if st["off"]: return None
        ids = pick_tables(store, question)
        if not ids: return None
        if llm.tokens >= max_tokens_total: st["off"] = True; print(f"  [llmsql] token cap {max_tokens_total} reached; LLM SQL switched off", flush=True); return None
        msgs = [dict(role="system", content=SQL_SYSTEM), dict(role="user", content="Tables:\n" + "\n".join(table_prompt(store, i) for i in ids) + f"\n\nQuestion: {question}\nSQL:")]
        out = None
        for attempt in range(3):   # a per-minute rate limit clears in seconds: wait and retry; a daily quota (QuotaExhausted) or 3 failures switches the hook off
            try: out = llm.chat(msgs, retries=1); st["fails"] = 0; break
            except QuotaExhausted as e: st["off"] = True; print(f"  [llmsql] daily quota used up ({str(e)[:60]}); LLM SQL switched off", flush=True); return None
            except RuntimeError: time.sleep(25)
        if out is None:
            st["fails"] = st.get("fails", 0) + 1
            if st["fails"] >= 3: st["off"] = True; print("  [llmsql] repeated rate-limit failures; LLM SQL switched off", flush=True)
            return None
        st["calls"] += 1
        return None if out.strip().upper().startswith("NONE") else run_sql(store, out)
    hook.state = st; return hook
