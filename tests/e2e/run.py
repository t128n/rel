import concurrent.futures, io, json, os, shutil, subprocess, sys, tempfile, threading, time, traceback

WINDOWS = os.name == "nt"
if WINDOWS: import winpty  # pip install pywinpty
else: import fcntl, pty, termios
def forward(path): return path.replace("\\", "/") if WINDOWS else path
def folder(**a): return forward(tempfile.mkdtemp(**a))
def open(path, mode="r"): return io.open(path, mode, **({} if "b" in mode else {"newline": "", "encoding": "utf-8"}))
REL = forward(os.path.abspath(sys.argv[1]))
BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin")
FILE = "file:///" if WINDOWS else "file://"
cases = []
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TMP = folder()
OFFICIAL = folder(dir=TMP)
def official(*a): return subprocess.run(["git", "-C", OFFICIAL, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout.strip()
shutil.copytree(ROOT + "/recipes", OFFICIAL + "/recipes")
official("init", "-q", "-b", "main"); official("add", "-A"); official("commit", "-qm", "recipes"); official("tag", "v0.1.0"); official("tag", "rel@0.2.0")
def recipe(name, version="v0.1.0"): return f"pkg:git/github.com/t128n/rel@{version}#recipes/{name}.sh"
CONFIG = f"publish: [{recipe('github')}, {recipe('npm')}]\npr: {recipe('github-pr')}\n"
BUILD = "build: mkdir -p dist && echo $REL_VERSION > dist/$REL_PACKAGE.txt\nartifacts: dist/*\n"


class Repo:
    def __init__(s, config=CONFIG, extra=BUILD, version="1.0.0"):
        s.t = folder(dir=TMP)
        s.remote, s.w, s.tmp = s.t + "/remote.git", s.t + "/work", s.t + "/tmp"
        os.mkdir(s.tmp)
        s.env = {**os.environ, "PATH": BIN + os.pathsep + os.environ["PATH"], "FAKE_DB": s.t + "/db.json", "TMPDIR": s.tmp, "TEMP": s.tmp, "TMP": s.tmp,
                 "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
                 "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.{OFFICIAL}.insteadOf", "GIT_CONFIG_VALUE_0": "https://github.com/t128n/rel", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", s.remote], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", s.w], check=True)
        s.git("remote", "add", "origin", s.remote)
        s.write(".gitignore", "dist\n")
        if config: s.write(".rel/config.yml", config)
        for p in ("api", "web"):
            s.write(f"{p}/.rel.yml", f"version: {version}\nversion-files: package.json\n{extra}")
            s.write(f"{p}/package.json", json.dumps({"name": f"@me/{p}", "version": version}, indent=2) + "\n")
        s.push()

    def write(s, path, text):
        full = f"{s.w}/{path}"
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w").write(text)

    def read(s, path): return open(f"{s.w}/{path}").read()
    def git(s, *a): return subprocess.run(["git", "-C", s.w, *a], check=True, capture_output=True, text=True, env=s.env).stdout.strip()

    def push(s):
        s.git("add", "-A"); s.git("commit", "-qm", "work"); s.git("push", "-qu", "origin", "main")

    def rel(s, *a, ok=True, fail="", cwd="", env={}, text=""):
        r = subprocess.run([REL, *a], input=text, cwd=f"{s.w}/{cwd}", env={k: v for k, v in {**s.env, "FAIL": fail, **env}.items() if v is not None}, capture_output=True, text=True)
        assert (r.returncode == 0) == ok, (a, r.returncode, r.stdout, r.stderr)
        assert os.listdir(s.tmp) == [] and len(s.git("worktree", "list").splitlines()) == 1, "left a checkout behind"
        return r.stdout + r.stderr

    def outside(s): return json.load(open(s.env["FAKE_DB"])) if os.path.exists(s.env["FAKE_DB"]) else {"releases": [], "pulls": [], "npm": []}
    def releases(s): return {r["tag_name"]: r for r in s.outside()["releases"]}

    def refs(s):
        out = subprocess.run(["git", "-C", s.remote, "for-each-ref", "--format=%(refname:short) %(objectname)"], capture_output=True, text=True).stdout
        return dict(l.split() for l in out.splitlines())

    def state(s): return s.refs(), s.git("rev-parse", "HEAD"), s.git("status", "--porcelain"), s.outside()

    def merge_pr(s, branch="rel/release"):
        s.git("fetch", "-q"); s.git("merge", "-q", "--squash", f"origin/{branch}"); s.git("commit", "-qm", "Release (#1)"); s.git("push", "-q")
        d = s.outside()
        for p in d["pulls"]: p["open"] = p["open"] and p["head"] != branch
        json.dump(d, open(s.env["FAKE_DB"], "w"))


class Terminal:
    """Runs rel in a terminal, where Ctrl+C and the answers to questions are key presses."""
    def __init__(s, r, *a, env={}):
        s.shown, env = "", {**r.env, **env}
        if WINDOWS: s.p = winpty.PtyProcess.spawn([REL, *a], cwd=r.w, env=env); s.more = lambda: s.p.read()
        else:
            s.fd, theirs = pty.openpty(); s.p = subprocess.Popen([REL, *a], cwd=r.w, env=env, stdin=theirs, stdout=theirs, stderr=theirs, preexec_fn=lambda: (os.setsid(), fcntl.ioctl(0, termios.TIOCSCTTY, 0))); os.close(theirs)
            s.more = s.read

    def read(s):
        data = os.read(s.fd, 4096)
        if not data: raise EOFError
        return data.decode()

    def press(s, keys): s.p.write(keys) if WINDOWS else os.write(s.fd, keys.encode())

    def until(s, text):
        while text not in s.shown: s.shown += s.more()

    def close(s):
        if not WINDOWS: os.close(s.fd)

    def finish(s):
        """The exit code and everything that rel printed."""
        try:
            while True: s.shown += s.more()
        except (EOFError, OSError): pass
        code = s.p.wait(); return code, s.shown.replace("\r\n", "\n")


def interrupted(r, started, env):
    """Presses Ctrl+C in a release as soon as the file `started` exists."""
    t = Terminal(r, "release", "--yes", env=env)
    while not os.path.exists(started): time.sleep(0.02)
    # `sh` misses a Ctrl+C that comes between two commands, so press again until rel ends.
    ended = threading.Event()
    def presses():
        while True:
            try: t.press("\x03")
            except (EOFError, OSError): return
            if ended.wait(3): return
    fingers = threading.Thread(target=presses); fingers.start()
    try: return t.finish()
    finally: ended.set(); fingers.join(); t.close()


def case(f):
    cases.append(f)


@case
def everything_pending_is_released_in_one_step():
    r = Repo()
    r.rel("add", "-f", "Add retries", cwd="api"); r.rel("add", "-p", "api", "-p", "web", "Fix login")
    shown = r.rel()
    assert "api  1.0.0 -> 1.1.0" in shown and "web  1.0.0 -> 1.0.1" in shown and "\n  feature   Add retries\n" in shown and "release with `rel release`" in shown, shown
    r.push(); r.rel("release", "--yes")
    refs = r.refs()
    assert refs["main"] == refs["api@1.1.0"] == refs["web@1.0.1"] == r.git("rev-parse", "HEAD")
    assert set(r.releases()) == {"api@1.1.0", "web@1.0.1"} and r.outside()["npm"] == ["@me/api@1.1.0", "@me/web@1.0.1"]
    api = r.releases()["api@1.1.0"]
    assert api["name"] == "api 1.1.0" and api["assets"] == {"api.txt": "1.1.0\n"} and "- Add retries" in api["body"] and "- Fix login" in api["body"]
    assert "- Add retries" in r.read("api/CHANGELOG.md") and '"version": "1.1.0"' in r.read("api/package.json")
    assert os.listdir(r.w + "/.rel") == ["config.yml"] and r.git("status", "--porcelain") == ""
    assert "nothing to release" in r.rel("release", "--yes", ok=False)


@case
def the_pull_request_workflow_ends_in_the_same_release():
    r = Repo()
    r.rel("add", "-p", "api", "Fix login"); r.push()
    r.rel("ci")
    pr = r.outside()["pulls"][0]
    assert pr["title"] == "Release api 1.0.1" and pr["head"] == "rel/release" and pr["base"] == "main" and "- Fix login" in pr["body"]
    assert not r.releases() and "api@1.0.1" not in r.refs(), "released before the merge"
    r.rel("add", "-p", "web", "-b", "New layout"); r.push(); r.rel("ci")
    assert len(r.outside()["pulls"]) == 1 and r.outside()["pulls"][0]["title"] == "Release api 1.0.1, web 2.0.0"
    r.merge_pr(); r.rel("ci")
    refs = r.refs()
    assert refs["api@1.0.1"] == refs["web@2.0.0"] == refs["main"] and set(r.releases()) == {"api@1.0.1", "web@2.0.0"}
    assert len(r.outside()["pulls"]) == 1
    before = r.state(); r.write("x", "x"); r.push(); assert "released" not in r.rel("ci") and r.outside() == before[3]


@case
def notes_link_to_their_pull_request_and_the_last_release():
    r = Repo(); url = "https://github.com/me/shop"
    r.env.update(GIT_CONFIG_COUNT="2", GIT_CONFIG_KEY_1=f"url.{r.remote}.insteadOf", GIT_CONFIG_VALUE_1=url)
    r.git("remote", "set-url", "origin", url); r.git("tag", "api@1.0.0"); r.git("push", "-q", "origin", "api@1.0.0")
    r.rel("add", "-p", "api", "Fix login"); r.git("add", "-A"); r.git("commit", "-qm", "Fix login (#3)")
    r.git("switch", "-qc", "topic"); r.rel("add", "-p", "api", "Fix logout"); r.git("commit", "-qm", "wip"); r.git("switch", "-q", "main")
    r.git("merge", "-q", "--no-ff", "-m", "Merge pull request #4 from me/topic", "topic")
    note = ".rel/api-fix-login.md"; r.write(note, r.read(note).replace("Fix login", "Fix the login")); r.git("commit", "-qam", "Reword (#5)")
    r.rel("add", "-p", "web", "Fix menu"); r.push(); sha = r.git("rev-parse", "HEAD")
    r.rel("ci"); body = r.outside()["pulls"][0]["body"]
    assert f"- Fix the login ([#3]({url}/pull/3))\n- Fix logout ([#4]({url}/pull/4))\n" in body and f"- Fix menu ([{sha[:7]}]({url}/commit/{sha}))" in body, body
    assert f"| api | 1.0.0 | [1.0.1]({url}/compare/api@1.0.0...{sha}) |\n| web | 1.0.0 | 1.0.1 |" in body, body
    shallow = r.t + "/shallow"; subprocess.run(["git", "clone", "-q", "--depth", "1", FILE + r.remote, shallow], check=True, env=r.env)
    subprocess.run(["git", "-C", shallow, "remote", "set-url", "origin", url], check=True, env=r.env)
    said = subprocess.run([REL, "ci"], cwd=shallow, env=r.env, capture_output=True, text=True); assert said.returncode == 0 and "fetch-depth: 0" in said.stderr, said
    assert "/pull/" not in r.outside()["pulls"][0]["body"]
    r.rel("release", "--yes"); end = f"[Compare with 1.0.0]({url}/compare/api@1.0.0...api@1.0.1)"
    assert r.releases()["api@1.0.1"]["body"].strip().endswith(end) and end in r.read("api/CHANGELOG.md") and "/pull/3" in r.releases()["api@1.0.1"]["body"]


@case
def one_package_goes_through_beta_and_rc_while_the_other_stays_stable():
    r = Repo(version="0.0.3"); r.git("tag", "api@0.0.3"); r.git("push", "-q", "origin", "api@0.0.3")
    def step(tag, *note):
        if note: r.rel("add", "-p", "api", *note)
        r.push(); r.rel("release", "--yes"); assert tag in r.refs(), (tag, r.refs()); return r.releases()[tag]
    assert "api makes beta releases now" in r.rel("pre", "beta", "-p", "api") and r.read("api/.rel.yml").startswith("version: 0.0.3\nprerelease: beta\n")
    assert "api  0.0.3 (beta)\n" in r.rel()
    r.rel("add", "-p", "web", "Fix menu")
    first = step("api@0.0.4-beta.0", "Fix login"); assert first["prerelease"] and "web@0.0.4" in r.refs() and not r.releases()["web@0.0.4"]["prerelease"]
    step("api@0.0.4-beta.1", "Fix logout")
    r.rel("pre", "rc", "-p", "api"); assert "No changes since 0.0.4-beta.1." in step("api@0.0.4-rc.0")["body"]
    r.rel("pre", "exit", cwd="api"); assert "prerelease" not in r.read("api/.rel.yml")
    last = step("api@0.0.4"); assert not last["prerelease"] and last["body"] == "### Fixes\n\n- Fix logout\n- Fix login\n", last
    assert r.outside()["dist"] == {"@me/api@0.0.4-beta.0": "beta", "@me/web@0.0.4": "latest", "@me/api@0.0.4-beta.1": "beta", "@me/api@0.0.4-rc.0": "rc", "@me/api@0.0.4": "latest"}
    assert "nothing to release" in r.rel("release", "--yes", ok=False)


@case
def a_prerelease_and_its_end_go_through_the_pull_request():
    r = Repo(); r.rel("pre", "beta", "-p", "api"); r.rel("add", "-f", "-p", "api", "Add search"); r.push(); r.rel("ci")
    assert r.outside()["pulls"][0]["title"] == "Release api 1.1.0-beta.0"; r.merge_pr(); r.rel("ci"); assert r.releases()["api@1.1.0-beta.0"]["prerelease"]
    r.rel("pre", "exit", "-p", "api"); r.push(); r.rel("ci"); pr = r.outside()["pulls"][1]
    assert pr["title"] == "Release api 1.1.0" and "- Add search" in pr["body"] and "| api | 1.1.0-beta.0 | 1.1.0 |" in pr["body"], pr
    r.merge_pr(); r.rel("ci"); assert not r.releases()["api@1.1.0"]["prerelease"]


@case
def a_release_with_an_old_v_tag_is_not_released_again():
    r = Repo(config=None); r.git("rm", "-rq", "api", "web"); r.write(".rel.yml", "name: test\nversion: 0.1.0\n"); r.write("CHANGELOG.md", "# test\n\n<!-- rel 0.1.0 -->\n## 0.1.0\n\n- x\n")
    r.push(); r.git("tag", "v0.1.0"); r.git("push", "-q", "--tags"); before = r.state(); r.rel("ci"); assert r.state() == before
    r.write("later", "x"); r.push(); r.rel("ci"); assert "test@0.1.0" not in r.refs() and "nothing to release" in r.rel("release", "--yes", ok=False)
    r.rel("release", "v0.1.0", "--yes"); r.rel("add", "Fix login"); r.push(); r.rel("release", "--yes"); assert {"v0.1.0", "test@0.1.1"} < set(r.refs()) and "test@0.1.0" not in r.refs()


@case
def one_package_can_go_alone_and_a_shared_note_waits_for_the_other():
    r = Repo()
    r.rel("add", "-p", "api", "-p", "web", "Fix login"); r.push(); r.rel("release", "api", "--yes")
    assert set(r.releases()) == {"api@1.0.1"} and "web  1.0.0 -> 1.0.1" in r.rel()
    r.rel("release", "--yes"); assert set(r.releases()) == {"api@1.0.1", "web@1.0.1"}


@case
def a_failed_build_changes_nothing():
    for extra, why in ((BUILD.replace("mkdir", "false && mkdir"), "the build of api failed"), ("artifacts: dist/none.zip\n", "no file, or an empty one"),
                       ("build: mkdir -p dist && touch dist/a.txt\nartifacts: dist/a.txt\n", "no file, or an empty one"), ("build: mkdir -p dist x && echo a | tee dist/a > x/a\nartifacts: [dist/a, x/a]\n", "two artifacts are named a")):
        r = Repo(extra=extra)
        r.rel("add", "-p", "api", "Fix login"); r.push(); before = r.state()
        said = r.rel("release", "--yes", ok=False); assert why in said and "nothing was tagged or published" in said and r.state() == before, said


@case
def someone_else_pushing_during_the_build_stops_the_release():
    r = Repo(extra="build: 't=$(git --git-dir=$REMOTE commit-tree main^{tree} -p main -m other) && git --git-dir=$REMOTE update-ref refs/heads/main $t'\n")
    r.rel("add", "-p", "api", "Fix login"); r.push()
    assert "nothing was tagged" in r.rel("release", "--yes", ok=False, env={"REMOTE": r.remote})
    assert set(r.refs()) == {"main"} and not r.releases()


@case
def a_failed_recipe_is_finished_by_naming_the_release():
    r = Repo()
    r.rel("add", "-p", "api", "-p", "web", "Fix login"); r.push()
    said = r.rel("release", "--yes", ok=False, fail="npm")
    assert "rel release api@1.0.1 web@1.0.1" in said, said
    tagged = r.refs()["api@1.0.1"]
    r.git("pull", "-q"); r.write("later", "x"); r.push()
    said = r.rel("release", "api@1.0.1", "web@1.0.1", "--yes", ok=False, fail="npm"); assert "`rel release web@1.0.1`" in said, said
    r.rel("release", "api@1.0.1", "web@1.0.1", "--yes")
    assert r.refs()["api@1.0.1"] == tagged and r.outside()["npm"] == ["@me/api@1.0.1", "@me/web@1.0.1"] and len(r.outside()["releases"]) == 2


@case
def a_broken_recipe_can_be_fixed_after_the_tag():
    r = Repo(config="publish: deploy\n"); r.write(".rel/recipes/deploy.sh", "exit 1\n"); r.rel("add", "-p", "api", "Fix login"); r.push()
    r.rel("release", "--yes", ok=False); r.git("pull", "-q")
    r.write(".rel/recipes/deploy.sh", 'set -eu\necho "$REL_PACKAGE $REL_VERSION $REL_TAG $(cat "$REL_ARTIFACTS/api.txt") $(basename "$PWD")" > "$OUT"\ngrep -q login "$REL_NOTES"\n')
    r.rel("release", "api@1.0.1", "--yes", env={"OUT": r.t + "/out"})
    assert open(r.t + "/out").read() == "api 1.0.1 api@1.0.1 1.0.1 api\n"


@case
def running_the_ci_job_again_finishes_a_failed_recipe():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("ci"); r.merge_pr()
    r.rel("ci", ok=False, fail="npm"); assert r.outside()["npm"] == [] and "api@1.0.1" in r.refs()
    r.rel("ci"); assert r.outside()["npm"] == ["@me/api@1.0.1"] and len(r.outside()["releases"]) == 1
    assert "already on npm" in r.rel("release", "api@1.0.1", "--yes")


@case
def a_build_that_breaks_after_the_merge_is_retried_on_the_next_push():
    r = Repo(extra="build: test ! -e ../broken\n"); r.write("broken", ""); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("ci"); r.merge_pr()
    r.rel("ci", ok=False); assert "api@1.0.1" not in r.refs() and not r.releases()
    os.remove(r.w + "/broken"); r.push(); r.rel("ci"); assert r.refs()["api@1.0.1"] == r.refs()["main"] and "api@1.0.1" in r.releases()


@case
def ci_leaves_a_local_release_to_the_machine_that_started_it():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes", ok=False, fail="npm"); r.git("pull", "-q")
    r.rel("ci"); assert r.outside()["npm"] == []


@case
def a_version_typed_or_tagged_by_hand_is_never_released():
    r = Repo(); r.write("api/CHANGELOG.md", "# api\n\n## 1.0.0\n\nFirst\n"); r.push(); before = r.state(); r.rel("ci"); assert r.state() == before
    r.git("tag", "api@1.0.0"); r.git("push", "-q", "--tags"); before = r.state(); r.rel("ci"); assert r.state() == before


@case
def unfinished_work_is_neither_released_nor_touched():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.write("web/package.json", "half done"); r.write("api/new.txt", "x")
    r.rel("release", "--yes"); assert r.read("web/package.json") == "half done" and r.read("api/new.txt") == "x" and "api/new.txt" not in r.git("ls-tree", "-r", "--name-only", "main")


@case
def a_branch_that_cannot_be_updated_is_explained():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.write("api/CHANGELOG.md", "mine")
    said = r.rel("release", "--yes"); assert "run `git pull`" in said and "api/CHANGELOG.md" in said, said
    assert r.read("api/CHANGELOG.md") == "mine" and "api@1.0.1" in r.refs()


@case
def the_first_note_makes_the_package():
    r = Repo(config=None); shutil.rmtree(r.w + "/api"); shutil.rmtree(r.w + "/web"); r.push(); r.git("tag", "v0.4.1")
    r.rel("add", "-f", "Start"); assert r.read(".rel.yml") == "name: work\nversion: 0.4.1\n" and "0.4.1 -> 0.5.0" in r.rel()
    r.push(); assert "only makes the tag" in r.rel("release", "--dry-run"); r.rel("release", "--yes"); assert "work@0.5.0" in r.refs()


@case
def ci_works_without_a_git_identity():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push()
    none = dict.fromkeys(("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"))
    r.git("config", "user.useConfigOnly", "true"); r.rel("ci", env=none); assert len(r.outside()["pulls"]) == 1


@case
def unclear_input_is_refused_and_changes_nothing():
    r = Repo(); before = r.state()
    for args, why in ((["add", "Fix", "login"], "quotes"), (["add"], "say what changed"), (["add", "x"], "-p"), (["add", "-p", "nope", "x"], "nope"), (["-f"], "rel add"),
                      (["release", "nope"], "nope"), (["release", "api@9.9.9"], "no tag"), (["what"], "unknown command"), (["ci", "x"], "no arguments"), (["pre"], "rel pre beta"), (["pre", "v1", "-p", "api"], "lowercase"), (["pre", "beta", "-p", "nope"], "nope"), (["pre", "beta"], "-p"), (["release", "api", "api@1.0.0"], "not both")):
        assert why in r.rel(*args, ok=False), args
    assert r.state() == before
    r.rel("add", "-p", "api", "Fix login"); assert "commit and push" in r.rel("release", "--yes", ok=False)
    r.git("commit", "-qm", "x"); assert "push or pull" in r.rel("release", "--yes", ok=False); r.git("push", "-q"); before = r.state()
    assert "--yes" in r.rel("release", ok=False); r.rel("release", "--dry-run", "--yes"); assert f"publish   {recipe('npm')}" in r.rel("release", "--dry-run"); assert r.state() == before
    r.write(".rel/config.yml", "publish: nope\n"); r.push(); before = r.state(); assert "no recipe called `nope`" in r.rel("release", "--yes", ok=False); assert r.state() == before


@case
def a_recipe_can_be_pinned_to_a_commit():
    r = Repo(config=f"publish: {recipe('github', official('rev-parse', 'HEAD'))}\n"); r.rel("add", "-p", "api", "Fix login"); r.push()
    r.rel("release", "--yes"); assert set(r.releases()) == {"api@1.0.1"}


@case
def a_recipe_version_finds_the_tag_with_the_repository_name():
    r = Repo(config=f"publish: {recipe('github', '0.2.0')}\n"); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes"); assert set(r.releases()) == {"api@1.0.1"}


@case
def a_recipe_that_cannot_be_fetched_stops_the_release_before_the_build():
    for ref, why in ((recipe("github", "v9.9.9"), "couldn't fetch"), (recipe("github", "main"), "couldn't fetch"), (recipe("nope"), "no recipe at recipes/nope.sh"),
                     ("pkg:git/github.com/t128n/rel@v0.1.0#recipes", "no recipe at recipes"), ("pkg:git/github.com/t128n/rel#recipes/github.sh", "should look like"), ("github", ".rel/recipes/github.sh")):
        r = Repo(config=f"publish: {ref}\npr: {ref}\n"); r.rel("add", "-p", "api", "Fix login"); r.push(); before = r.state()
        said = r.rel("release", "--yes", ok=False); assert why in said and "[api]" not in said, said
        assert why in r.rel("ci", ok=False); assert r.state() == before


@case
def the_github_recipes_talk_to_the_host_of_origin():
    for url, known, host in (("https://github.com/me/x", "github.com", "github.com"), ("git@acme.ghe.com:me/x.git", "github.com acme.ghe.com", "acme.ghe.com"), ("git@github.com:/me/x.git", "github.com", "github.com"),
                             ("ssh://git@git.acme.com:2222/me/x", "git.acme.com", "git.acme.com"), ("https://u:p@git.acme.com:8443/me/x", "git.acme.com", "git.acme.com"),
                             ("ssh://git@ssh.github.com:443/me/x", "github.com", "github.com"), ("git@work:me/x", "github.com", ""), ("/srv/x.git", "github.com", "")):
        r = Repo(); r.git("remote", "set-url", "origin", url); r.write("body", "x")
        env = {**r.env, "HOSTS": known, "HOST_LOG": r.t + "/hosts", "REL_ARTIFACTS": r.t, "REL_TAG": "v1", "REL_BRANCH": "rel/release", "REL_BASE": "main", "REL_TITLE": "x", "REL_BODY": "body"}
        env.pop("GH_HOST", None); env.pop("GH_REPO", None)
        json.dump({"releases": [{"id": 1, "tag_name": "v1", "draft": False}], "pulls": [], "npm": []}, open(env["FAKE_DB"], "w"))
        for name in ("github", "github-pr"): subprocess.run(["sh", f"{ROOT}/recipes/{name}.sh"], cwd=r.w, env=env, check=True, capture_output=True)
        chosen = {**env, "GH_HOST": "ghe.test", "HOST_LOG": r.t + "/chosen"}
        for name in ("github", "github-pr"): subprocess.run(["sh", f"{ROOT}/recipes/{name}.sh"], cwd=r.w, env=chosen, check=True, capture_output=True)
        assert set(open(r.t + "/chosen").read().split("\n")[:-1]) == {"ghe.test "}
        assert set(open(r.t + "/hosts").read().split("\n")[:-1]) == {f"{host} {host}/me/x" if host else " "}, (url, open(r.t + "/hosts").read())


@case
def the_github_recipe_ignores_drafts_and_attaches_every_file():
    r = Repo(extra="build: mkdir -p dist && echo x > dist/.env.sample\nartifacts: dist/.env.sample\n"); json.dump({"releases": [{"id": 1, "tag_name": "api@1.0.1", "draft": True}], "pulls": [], "npm": []}, open(r.env["FAKE_DB"], "w"))
    r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes"); assert r.releases()["api@1.0.1"]["assets"] == {".env.sample": "x\n"}


@case
def a_withdrawn_note_takes_the_pull_request_with_it():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("ci"); assert "rel/release" in r.refs()
    r.git("switch", "-q", "--orphan", "old"); r.write("x", "x"); r.git("add", "-A"); r.git("commit", "-qm", "x"); r.git("push", "-qu", "origin", "old"); r.rel("ci"); assert "rel/release" in r.refs(), "removed the pull request of another branch"
    r.git("switch", "-q", "main"); r.git("rm", "-q", ".rel/api-fix-login.md"); r.push(); r.rel("ci"); assert "rel/release" not in r.refs()
    before = r.state(); assert "nothing pending" in r.rel("ci") and r.state() == before


@case
def ci_stops_when_it_cannot_make_the_release():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.git("tag", "api@1.0.1"); r.git("push", "-q", "--tags"); before = r.state()
    for args in (["ci"], ["release", "--yes"]): assert "tag api@1.0.1 already exists" in r.rel(*args, ok=False)
    assert r.state() == before
    r = Repo(extra="tag: 'my api '\n"); r.git("rm", "-qr", "web"); r.rel("add", "-p", "api", "Fix login"); r.push(); before = r.state()
    for args in (["ci"], ["release", "--dry-run"]): assert "git doesn't allow a tag" in r.rel(*args, ok=False)
    assert r.state() == before
    r = Repo(config=None); r.rel("add", "-p", "api", "Fix login"); r.push(); assert "set `pr`" in r.rel("ci", ok=False)
    r = Repo(config="pr: open\n"); r.write(".rel/recipes/open.sh", "exit 1\n"); r.rel("add", "-p", "api", "Fix login"); r.push(); assert "couldn't open" in r.rel("ci", ok=False)
    old = r.git("rev-parse", "HEAD"); r.write("x", "x"); r.push(); r.git("reset", "-q", "--hard", old); assert "has moved on" in r.rel("ci")
    r.git("switch", "-q", "--detach"); assert "check out a branch" in r.rel("ci", ok=False) and "check out a branch" in r.rel("release", "--yes", ok=False)


@case
def a_branch_and_a_tag_can_share_a_name():
    r = Repo(config="pr: open\n"); r.write(".rel/recipes/open.sh", 'echo "$REL_BASE" > "$OUT"\n'); r.rel("add", "-p", "api", "Fix login"); r.git("switch", "-qc", "trunk"); r.git("add", "-A"); r.git("commit", "-qm", "x"); r.git("push", "-qu", "origin", "trunk"); r.git("tag", "trunk")
    r.rel("ci", env={"OUT": r.t + "/out"}); assert open(r.t + "/out").read() == "trunk\n"; r.rel("release", "--yes"); assert "api@1.0.1" in r.refs()


@case
def a_merged_release_can_be_finished_by_hand():
    r = Repo(); r.rel("add", "-p", "api", "-p", "web", "Fix login"); r.push(); r.rel("ci"); r.merge_pr(); r.rel("add", "-p", "api", "Fix logout"); r.push()
    assert "newer notes" in r.rel("release", "api", "--yes"); assert set(r.releases()) == {"api@1.0.1"}
    r.rel("ci"); assert set(r.releases()) == {"api@1.0.1", "web@1.0.1"} and r.outside()["pulls"][1]["title"] == "Release api 1.0.2"


@case
def the_pull_request_compares_with_the_tag_made_in_the_same_run():
    r = Repo(); url = "https://github.com/me/shop"; r.env.update(GIT_CONFIG_COUNT="2", GIT_CONFIG_KEY_1=f"url.{r.remote}.insteadOf", GIT_CONFIG_VALUE_1=url); r.git("remote", "set-url", "origin", url)
    r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("ci"); r.merge_pr(); r.rel("add", "-p", "api", "Fix logout"); r.push(); r.rel("ci")
    assert f"[1.0.2]({url}/compare/api@1.0.1..." in r.outside()["pulls"][1]["body"]


@case
def a_retry_builds_the_tagged_commit_wherever_the_package_was():
    r = Repo(extra="build: mkdir -p dist && cp src.txt dist/\nartifacts: dist/*\n"); r.write("api/src.txt", "tagged"); r.git("rm", "-qr", "web"); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes", ok=False, fail="npm"); r.git("pull", "-q")
    d = r.outside(); d["releases"] = []; json.dump(d, open(r.env["FAKE_DB"], "w"))
    r.write("api/.rel.yml", "name: api\n" + r.read("api/.rel.yml")); r.write("api/src.txt", "later"); r.git("mv", "api", "service"); r.push()
    r.rel("release", "api@1.0.1", "--yes"); assert r.releases()["api@1.0.1"]["assets"] == {"src.txt": "tagged"}


@case
def a_failed_build_on_a_retry_says_that_the_tag_exists():
    r = Repo(extra='build: test -z "$BROKEN"\n'); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes", ok=False, fail="npm"); r.git("pull", "-q")
    said = r.rel("release", "api@1.0.1", "--yes", ok=False, env={"BROKEN": "1"}); assert "api@1.0.1 is tagged but not fully published" in said and "nothing was tagged" not in said, said


@case
def a_release_commit_holds_only_what_rel_wrote():
    r = Repo(config=None, extra="build: echo built >> tracked.txt\n"); r.write("api/tracked.txt", "x\n"); r.rel("add", "-p", "api", "-p", "web", "Fix login"); r.rel("add", "-p", "api", "Fix logout"); r.push(); r.rel("release", "api", "--yes")
    assert r.git("show", "--format=", "--name-only", "origin/main").split("\n") == [".rel/api-fix-login.md", ".rel/api-fix-logout.md", "api/.rel.yml", "api/CHANGELOG.md", "api/package.json"]


@case
def packages_can_share_a_version_file():
    def shared(text, web="1.0.0"):
        r = Repo(config=None); r.write("versions", text)
        for p, v in (("api", "1.0.0"), ("web", web)): r.write(f"{p}/.rel.yml", f"version: {v}\nversion-files: ../versions\n")
        r.rel("add", "-p", "api", "-p", "web", "Fix login"); r.push(); return r
    r = shared("api=1.0.0 # rel-version\nweb=2.0.0 # rel-version\n", "2.0.0"); r.rel("release", "--yes"); assert r.read("versions") == "api=1.0.1 # rel-version\nweb=2.0.1 # rel-version\n"
    r = shared("both=1.0.0 # rel-version\n"); r.rel("release", "--yes"); assert r.read("versions") == "both=1.0.1 # rel-version\n"
    r = shared("api=1.0.0 # rel-version\nweb=1.0.1 # rel-version\n", "1.0.1"); before = r.state(); assert "one after the other" in r.rel("release", "--yes", ok=False) and r.state() == before
    r = Repo(config=None); r.write("api/.rel.yml", "version: 1.0.0\nversion-files: [package.json, ./package.json]\n"); r.rel("add", "-p", "api", "x"); r.push(); assert "more than once" in r.rel("release", "--yes", ok=False)


@case
def a_recipe_that_is_not_committed_stops_the_release_before_the_tag():
    r = Repo(config="publish: deploy\n"); r.write(".gitignore", "dist\n.rel/recipes\n"); r.write(".rel/recipes/deploy.sh", "exit 0\n"); r.rel("add", "-p", "api", "Fix login"); r.push(); before = r.state()
    assert "no recipe called `deploy`" in r.rel("release", "--yes", ok=False) and r.state() == before


@case
def an_interrupted_build_leaves_nothing_behind():
    for build in ("touch $STARTED; while :; do sleep 0.1; done", 'trap "exit 0" INT; touch $STARTED; while :; do sleep 0.1; done'):
        r = Repo(extra=f"build: '{build}'\n"); r.rel("add", "-p", "api", "Fix login"); r.push(); before = r.state(); started = r.t + "/started"
        code, said = interrupted(r, started, {"STARTED": started})
        assert code == 1 and "nothing was tagged or published" in said and r.state() == before, said
        assert os.listdir(r.tmp) == [] and len(r.git("worktree", "list").splitlines()) == 1


@case
def a_failed_checkout_is_cleaned_up():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.write("../hooks/post-checkout", "#!/bin/sh\nexit 1\n"); os.chmod(r.t + "/hooks/post-checkout", 0o755); r.git("config", "core.hooksPath", r.t + "/hooks")
    r.rel("release", "--yes", ok=False)


@case
def a_moved_tag_does_not_stop_the_branch_update():
    r = Repo(); r.git("tag", "v1"); r.git("push", "-q", "origin", "v1"); r.rel("add", "-p", "api", "Fix login"); r.push(); r.git("push", "-qf", "origin", "main:refs/tags/v1")
    assert "couldn't update" not in r.rel("release", "--yes") and r.git("rev-parse", "HEAD") == r.refs()["main"] and "api@1.0.1" in r.git("tag")


@case
def only_the_committed_changelog_ends_a_prerelease():
    r = Repo(); r.rel("pre", "beta", "-p", "api"); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes"); r.rel("pre", "exit", "-p", "api"); r.push()
    r.write("api/CHANGELOG.md", r.read("api/CHANGELOG.md").replace("- Fix login", "- Fix login\n- Draft")); r.rel("release", "--yes"); assert "Draft" not in r.releases()["api@1.0.1"]["body"] and "Fix login" in r.releases()["api@1.0.1"]["body"]


@case
def an_npm_package_without_version_files_is_refused():
    r = Repo(); r.write("api/.rel.yml", "version: 1.0.0\n"); r.rel("add", "-p", "api", "Fix login"); r.push(); assert "add it to version-files" in r.rel("release", "--yes", ok=False) and r.outside()["npm"] == []


@case
def a_note_never_replaces_another_or_lands_on_the_wrong_package():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.rel("add", "Fix login", cwd="api"); assert {"api-fix-login.md", "api-fix-login-2.md"} < set(os.listdir(r.w + "/.rel"))
    os.makedirs(r.w + "/libs/api"); before = r.state(); assert "another package called `api`" in r.rel("add", "-p", "libs/api", "x", ok=False) and r.state() == before
    os.makedirs(r.w + "/a/new"); os.makedirs(r.w + "/b/new"); assert "another package called `new`" in r.rel("add", "-p", "a/new", "-p", "b/new", "x", ok=False) and not os.path.exists(r.w + "/a/new/.rel.yml")
    r.git("tag", "deep@0.9.0"); r.git("tag", "deep@0.10.0"); r.git("tag", "deep@1.0.0-rc.0"); os.makedirs(r.w + "/libs/deep/src"); r.rel("add", "-p", "libs/deep", "x"); assert r.read("libs/deep/.rel.yml") == "version: 0.10.0\n"
    r.rel("add", "y", cwd="libs/deep/src"); assert "deep-y.md" in os.listdir(r.w + "/.rel")
    r = Repo(config=None); r.git("rm", "-qr", "api", "web"); r.push(); assert "no packages yet" in r.rel(ok=False); odd = r.t + "/@me #1"; os.rename(r.w, odd); r.w = odd; r.rel("add", "x"); assert '@me #1  0.0.0 -> 0.0.1' in r.rel()


@case
def packages_that_contradict_each_other_are_refused():
    r = Repo(); assert "nope" in r.rel("add", "-p", "nope", "x", ok=False)
    r.write(".rel/n.md", "---\ngone: fix\n---\n\nx\n"); assert "no package with that name" in r.rel(ok=False); os.remove(r.w + "/.rel/n.md")
    r.write("web/.rel.yml", "name: api\nversion: 1.0.0\n"); assert "two packages are called" in r.rel(ok=False)
    r.write("web/.rel.yml", "tag: api@\nversion: 1.0.0\n"); assert "two packages use the tag prefix" in r.rel(ok=False)
    os.remove(r.w + "/web/.rel.yml"); assert r.rel() == "api  1.0.0\n"
    r.write("zoë/.rel.yml", "version: 1.0.0\n"); r.git("add", "-A"); r.git("update-index", "--split-index"); assert r.rel() == "api  1.0.0\nzoë  1.0.0\n"
    r = Repo(config="publish: []\n"); r.write(".rel.yml", "name: top\nversion: 1.0.0\n"); r.write("api/.rel.yml", "version: 1.0.0\ntag: v\n"); r.write("CHANGELOG.md", "<!-- rel 1.0.0 -->\n## 1.0.0\n\nx\n"); r.push(); r.git("tag", "v1.0.0"); r.git("push", "-q", "--tags"); assert "set `tag: top@`" in r.rel("ci", ok=False)


@case
def rel_pre_repairs_a_name_and_stages_the_file():
    r = Repo(); r.write("api/.rel.yml", "version: 1.0.0\r\nprerelease: v1\r\n"); r.push(); r.rel("pre", "beta", cwd="api"); assert open(r.w + "/api/.rel.yml", "rb").read() == b"version: 1.0.0\r\nprerelease: beta\r\n" and r.git("diff", "--cached", "--name-only") == "api/.rel.yml"
    r.write("api/.rel.yml", "version : 1.0.0\n"); assert "by hand" in r.rel("pre", "beta", cwd="api", ok=False)
    os.mkdir(r.w + "/new"); assert "no package here yet" in r.rel("pre", "beta", "-p", "new", ok=False)


@case
def the_macos_build_runs_only_for_an_untagged_version():
    r = Repo(); r.write(".rel.yml", "name: rel\nversion: 1.0.0\n"); r.push(); due = lambda: subprocess.run(["sh", ROOT + "/tools/release-due.sh"], cwd=r.w, env=r.env, check=True, capture_output=True, text=True).stdout
    assert due() == "true\n"; r.git("tag", "rel@1.0.0"); r.git("push", "-q", "--tags"); assert due() == "true\n"; r.write("x", "x"); r.push(); assert due() == "false\n"


@case
def the_version_and_the_help_go_to_standard_output():
    for a, b in (("--version", "rel "), ("--help", "rel: notes in")): said = subprocess.run([REL, a], capture_output=True, text=True); assert said.returncode == 0 and said.stdout.startswith(b) and said.stderr == "", said


@case
def an_interrupted_push_runs_no_recipe():
    r = Repo(config="publish: go\n"); r.write(".rel/recipes/go.sh", 'touch "$OUT"\n'); r.rel("add", "-p", "api", "Fix login"); r.push(); started, out = r.t + "/started", r.t + "/out"
    hook = r.remote + "/hooks/post-receive"; open(hook, "w").write(f"#!/bin/sh\ntouch {started}; sleep 1\n"); os.chmod(hook, 0o755)
    code, said = interrupted(r, started, {"OUT": out})
    assert code == 1 and "`rel release api@1.0.1`" in said and "api@1.0.1" in r.refs() and not os.path.exists(out), said


@case
def a_retry_ignores_other_packages_and_explains_a_commit_it_cannot_use():
    def tagged(broken):
        r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes", ok=False, fail="npm"); r.git("pull", "-q")
        good = r.read(broken); r.write(broken, good + "build:\n  - echo a: b\n" if "build:" not in good else good.replace("build: ", "build:\n  - echo a: b\n  - ")); r.push(); r.git("tag", "-f", "api@1.0.1"); r.git("push", "-qf", "origin", "api@1.0.1"); r.write(broken, good); r.push(); return r
    r = tagged("web/.rel.yml"); assert "released api@1.0.1" in r.rel("release", "api@1.0.1", "--yes")
    said = tagged("api/.rel.yml").rel("release", "api@1.0.1", "--yes", ok=False); assert "the commit of api@1.0.1 can't be released again" in said and "put quotes" in said, said


@case
def three_packages_can_share_a_version_file():
    r = Repo(config=None); r.write("versions", "api=1.0.0 # rel-version\nmid=2.0.0 # rel-version\nweb=1.0.0 # rel-version\n")
    for p, v in (("api", "1.0.0"), ("mid", "2.0.0"), ("web", "1.0.0")): r.write(f"{p}/.rel.yml", f"version: {v}\nversion-files: ../versions\n")
    r.rel("add", "-p", "api", "-p", "mid", "-p", "web", "Fix login"); r.push()
    r.rel("add", "-f", "-p", "web", "Add retries"); r.push(); before = r.state(); assert "would move to 1.0.1 and 1.1.0" in r.rel("release", "--yes", ok=False) and r.state() == before
    r.git("rm", "-q", ".rel/web-add-retries.md"); r.push(); r.rel("release", "--yes"); assert r.read("versions") == "api=1.0.1 # rel-version\nmid=2.0.1 # rel-version\nweb=1.0.1 # rel-version\n"


@case
def a_release_branch_that_cannot_be_removed_does_not_fail_ci():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("ci"); r.merge_pr(); subprocess.run(["git", "-C", r.remote, "config", "receive.denyDeletes", "true"], check=True)
    assert "couldn't remove rel/release" in r.rel("ci") and "api@1.0.1" in r.releases() and "couldn't remove rel/release" in r.rel("ci")


@case
def a_shallow_clone_removes_the_release_branch_too():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("ci"); r.git("rm", "-q", ".rel/api-fix-login.md"); r.push()
    r.w = r.t + "/shallow"; subprocess.run(["git", "clone", "-q", "--depth", "1", FILE + r.remote, r.w], check=True, env=r.env)
    assert r.git("rev-parse", "--is-shallow-repository") == "true"; r.rel("ci"); assert "rel/release" not in r.refs()


@case
def rel_add_finds_the_repository_from_hooks_and_odd_folders():
    said = subprocess.run([REL], cwd=TMP, capture_output=True, text=True); assert said.returncode == 1 and "isn't inside a git repository" in said.stderr, said
    r = Repo(); tree = r.t + "/tree"; r.git("worktree", "add", "-q", tree, "-b", "topic"); hook = r.w + "/.git/hooks/pre-commit"
    open(hook, "w").write(f"#!/bin/sh\ncd api && {REL} add hooked\n"); os.chmod(hook, 0o755); open(tree + "/y", "w").write("y")
    git = lambda *a: subprocess.run(["git", "-C", tree, *a], check=True, capture_output=True, text=True, env=r.env).stdout
    git("add", "y"); git("commit", "-qm", "y"); assert git("show", "--format=", "--name-only").split() == [".rel/api-hooked.md", "y"] and git("status", "--porcelain") == ""
    if WINDOWS: return  # A folder name can't end with a space there.
    r = Repo(); odd = r.t + "/trail "; os.rename(r.w, odd); r.w = odd; r.rel("add", "-p", "api", "x"); assert "api-x.md" in os.listdir(odd + "/.rel")


@case
def check_finds_what_would_stop_a_release_and_changes_nothing():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); before = r.state(); assert "no problems in 2 packages and 1 note" in r.rel("check") and r.state() == before
    r.git("remote", "set-url", "origin", "/nowhere"); r.rel("check")
    r.write("api/package.json", '{"version": "0.9.0"}\n'); r.write(".rel/bad.md", "---\napi: patch\n---\n\nx\n"); r.write(".rel/worse.md", "x")
    said = r.rel("check", ok=False); assert ".rel/bad.md" in said and ".rel/worse.md" in said and "found 2 problems" in said, said
    os.remove(r.w + "/.rel/bad.md"); os.remove(r.w + "/.rel/worse.md"); said = r.rel("check", ok=False); assert "api: api/package.json has no version 1.0.0" in said and "found 1 problem\n" in said, said
    r = Repo(config="publish: nope\nlatest: shop\n"); assert "`latest` in .rel/config.yml" in r.rel("check", ok=False); r.write(".rel/config.yml", "publish: nope\n"); assert "no recipe called `nope`" in r.rel("check", ok=False)


@case
def a_team_can_add_types_of_changes():
    types = "types:\n  performance: {bump: fix, section: Performance}\n  chore: {bump: none}\n  docs:\n    section: Documentation\n"
    r = Repo(config=CONFIG + types); r.rel("add", "-p", "api", "-t", "chore", "Tidy up"); r.rel("add", "-p", "api", "-t", "docs", "Explain retries")
    shown = r.rel(); assert "api  1.0.0\n  docs      Explain retries\n  chore     Tidy up\n" in shown and "release with" not in shown, shown
    r.push(); assert "nothing to release" in r.rel("release", "--yes", ok=False)
    r.rel("add", "-p", "api", "-t", "performance", "Start faster"); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes")
    assert r.releases()["api@1.0.1"]["body"] == "### Fixes\n\n- Fix login\n\n### Documentation\n\n- Explain retries\n\n### Performance\n\n- Start faster\n", r.releases()
    assert os.listdir(r.w + "/.rel") == ["config.yml"]
    said = r.rel("add", "-p", "api", "-t", "nope", "x", ok=False); assert "fix, feature, breaking, performance, chore, docs" in said, said
    r.rel("pre", "beta", "-p", "api"); r.rel("add", "-p", "api", "-t", "performance", "Stop faster"); r.push(); r.rel("release", "--yes"); r.rel("pre", "exit", "-p", "api"); r.push(); r.rel("release", "--yes")
    assert "### Performance\n\n- Stop faster" in r.releases()["api@1.0.2"]["body"]
    for bad, why in (("fix: {bump: none}", "built in"), ("a: {bump: huge}", "should be breaking"), ("a: {bmp: fix}", "unknown setting"), ("A: {bump: fix}", "lowercase"), ("a: fix", "needs a `bump`")):
        r.write(".rel/config.yml", f"types:\n  {bad}\n"); assert why in r.rel(ok=False), bad


@case
def every_package_can_have_its_own_pull_request():
    r = Repo(config=CONFIG + "pr-mode: separate\n"); r.rel("add", "-p", "api", "-p", "web", "Fix login"); r.rel("add", "-p", "web", "-f", "Add search"); r.push(); r.rel("ci")
    pulls = {p["head"]: p["title"] for p in r.outside()["pulls"]}; assert pulls == {"rel/release-api": "Release api 1.0.1", "rel/release-web": "Release web 1.1.0"}, pulls
    r.merge_pr("rel/release-api"); r.rel("ci"); assert set(r.releases()) == {"api@1.0.1"} and "rel/release-api" not in r.refs() and "rel/release-web" in r.refs()
    r.merge_pr("rel/release-web"); r.rel("ci"); assert set(r.releases()) == {"api@1.0.1", "web@1.1.0"} and "rel/release-web" not in r.refs()


@case
def changing_the_pull_request_mode_removes_the_old_branches():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("ci"); r.git("push", "-q", "origin", "main:refs/heads/rel/release-notes"); assert "rel/release" in r.refs()
    r.write(".rel/config.yml", CONFIG + "pr-mode: separate\n"); r.push(); r.rel("ci"); assert "rel/release" not in r.refs() and "rel/release-api" in r.refs()
    r.write(".rel/config.yml", CONFIG); r.push(); r.rel("ci"); assert "rel/release" in r.refs() and "rel/release-api" not in r.refs() and "rel/release-notes" in r.refs()


@case
def a_prepare_command_joins_the_release_commit():
    extra = "prepare: 'cp package.json lock.json && echo $REL_VERSION > made.txt'\nbuild: echo built >> made.txt\n"
    r = Repo(extra=extra); r.write("api/lock.json", "old\n"); r.rel("add", "-p", "api", "Fix login"); r.push(); assert "prepare   cp package.json" in r.rel("release", "--dry-run")
    r.rel("ci"); r.merge_pr(); r.rel("ci"); assert '"version": "1.0.1"' in r.read("api/lock.json") and r.read("api/made.txt") == "1.0.1\n" and not os.path.exists(r.w + "/web/made.txt")
    r.rel("add", "-p", "api", "Fix logout"); r.push(); r.rel("release", "--yes"); assert '"version": "1.0.2"' in r.read("api/lock.json") and r.read("api/made.txt") == "1.0.2\n" and "api@1.0.2" in r.refs()
    r = Repo(extra="prepare: exit 3\n"); r.rel("add", "-p", "api", "Fix login"); r.push(); before = r.state(); said = r.rel("release", "--yes", ok=False); assert "preparing api failed" in said and "nothing was tagged" in said and r.state() == before, said


@case
def only_the_main_package_becomes_the_latest_release():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes"); assert r.releases()["api@1.0.1"]["latest"] is False
    r.write(".rel/config.yml", CONFIG + "latest: web\n"); r.rel("add", "-p", "api", "-p", "web", "Fix logout"); r.push(); r.rel("release", "--yes"); made = r.releases(); assert made["web@1.0.1"]["latest"] is True and made["api@1.0.2"]["latest"] is False
    r = Repo(); r.git("rm", "-qr", "web"); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes", ok=False, fail="npm"); r.git("pull", "-q"); assert r.releases()["api@1.0.1"]["latest"] is True
    r.git("tag", "api@1.10.0"); r.git("push", "-q", "origin", "api@1.10.0"); d = r.outside(); d["releases"] = []; json.dump(d, open(r.env["FAKE_DB"], "w")); r.rel("release", "api@1.0.1", "--yes"); assert r.releases()["api@1.0.1"]["latest"] is False
    r.rel("pre", "beta", "-p", "api"); r.rel("add", "-p", "api", "Fix menu"); r.push(); r.rel("release", "--yes"); assert r.releases()["api@1.0.2-beta.0"]["latest"] is False


@case
def scripts_can_read_the_plan_of_any_commit():
    r = Repo(); r.rel("add", "-p", "api", "-f", 'Add "search"'); r.push(); old = r.git("rev-parse", "HEAD"); r.rel("add", "-p", "web", "Fix menu"); before = r.state()
    api, web = json.loads(r.rel("--json"))["packages"]
    assert api == {"name": "api", "path": "api", "version": "1.0.0", "prerelease": None, "next": {"version": "1.1.0", "tag": "api@1.1.0"}, "notes": [{"type": "feature", "text": 'Add "search"'}]} and web["next"]["version"] == "1.0.1"
    for rev in (old, "main", "HEAD"): assert json.loads(r.rel("--json", "--rev", rev))["packages"][1]["next"] is None
    assert "web  1.0.0\n" in r.rel("--rev", "main") and "no commit, branch or tag called nope" in r.rel("--rev", "nope", ok=False) and r.state() == before


@case
def a_changelog_entry_can_be_printed():
    r = Repo(); r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("release", "--yes"); r.rel("add", "-p", "api", "Fix logout"); r.push(); r.rel("release", "--yes")
    assert r.rel("changelog", "api") == r.rel("changelog", cwd="api") == "### Fixes\n\n- Fix logout\n" and r.rel("changelog", "api@1.0.1") == "### Fixes\n\n- Fix login\n"
    assert "no entry for 1.0.0" in r.rel("changelog", "web", ok=False) and "nope" in r.rel("changelog", "nope", ok=False)


@case
def a_release_can_be_prepared_here_and_finished_later():
    r = Repo(); r.rel("add", "-p", "api", "-p", "web", "Fix login"); r.push(); refs = r.refs(); r.rel("prepare", "api"); assert r.refs() == refs and '"version": "1.0.1"' in r.read("api/package.json") and "- Fix login" in r.read("api/CHANGELOG.md") and "web: fix" in r.read(".rel/api-fix-login.md")
    assert "commit and push" in r.rel("release", "--yes", ok=False); r.push(); r.rel("release", "api", "--yes"); assert set(r.releases()) == {"api@1.0.1"} and r.refs()["api@1.0.1"] == r.refs()["main"]
    assert "no package called nope" in r.rel("prepare", "nope", ok=False) and "nothing to release" in r.rel("prepare", "api", ok=False)


@case
def version_files_can_name_a_key():
    r = Repo(config=None); r.write("api/.rel.yml", "version: 1.0.0\nversion-files: ['app.json#a.version', 'app.json#b.version', 'chart.yaml#appVersion', 'p.toml#project.version']\n")
    r.write("api/app.json", '{"a": {"version": "1.0.0"}, "b": {"version": "1.0.0"}, "c": {"version": "1.0.0"}}\n'); r.write("api/chart.yaml", "version: 1.0.0\nappVersion: 1.0.0 # x\n"); r.write("api/p.toml", '[project]\nversion = "1.0.0"\n[tool]\nversion = "1.0.0"\n')
    r.rel("add", "-p", "api", "Fix login"); r.push(); r.rel("check"); r.rel("release", "--yes")
    assert json.loads(r.read("api/app.json")) == {"a": {"version": "1.0.1"}, "b": {"version": "1.0.1"}, "c": {"version": "1.0.0"}} and r.read("api/chart.yaml") == "version: 1.0.0\nappVersion: 1.0.1 # x\n" and r.read("api/p.toml") == '[project]\nversion = "1.0.1"\n[tool]\nversion = "1.0.0"\n'


@case
def a_note_can_come_from_standard_input_or_from_questions():
    r = Repo(); r.rel("add", "-p", "api", "-b", "-", text="Rename timeout\n\nUse `timeoutMs`.\n"); assert r.read(".rel/api-rename-timeout-use-timeoutms.md") == "---\napi: breaking\n---\n\nRename timeout\n\nUse `timeoutMs`.\n", os.listdir(r.w + "/.rel")
    assert "say what changed" in r.rel("add", "-p", "api", "-", ok=False)
    t = Terminal(r, "add")
    for question, answer in (("which packages", "api, web"), ("what type", "feature"), ("what changed", "Add search")): t.until(question); t.press(answer + "\r")
    code, said = t.finish(); t.close(); assert code == 0 and r.read(".rel/api-add-search.md") == "---\napi: feature\nweb: feature\n---\n\nAdd search\n", said



@case
def line_ends_from_git_reach_neither_a_build_nor_a_recipe():
    r = Repo(config="publish: [show, stop]\n", extra="build: mkdir -p dist && cp package.json dist/\nartifacts: dist/*\n")
    r.write(".rel/recipes/show.sh", 'set -eu\ncat "$REL_ARTIFACTS"/* "$REL_NOTES" > "$OUT"\n'); r.write(".rel/recipes/stop.sh", 'set -eu\nif [ "$FAIL" = stop ]; then exit 1; fi\n')
    r.rel("add", "-p", "api", "Fix login"); r.push(); r.git("config", "core.autocrlf", "true"); r.git("rm", "-rq", "--cached", "."); r.git("reset", "-q", "--hard"); assert "\r\n" in r.read(".rel/recipes/show.sh")
    out = {"OUT": r.t + "/out"}; r.rel("check"); r.rel("release", "--yes", ok=False, fail="stop", env=out); assert '"version": "1.0.1"' in open(out["OUT"]).read() and "\r" not in open(out["OUT"]).read()
    r.git("pull", "-q"); os.remove(out["OUT"]); assert "released api@1.0.1" in r.rel("release", "api@1.0.1", "--yes", env=out) and "\r" not in open(out["OUT"]).read() and "\r\n" in r.read(".rel/recipes/show.sh")
    r.rel("add", "-p", "api", "Fix logout"); r.push(); r.rel("prepare"); log = r.read("api/CHANGELOG.md"); assert "- Fix logout\r\n" in log and log.count("\n") == log.count("\r\n"), log


@case
def git_for_windows_brings_the_shell():
    if not WINDOWS: return
    r = Repo(config="publish: go\n"); r.write(".rel/recipes/go.sh", 'cat "$REL_ARTIFACTS"/* > "$OUT"\n'); r.rel("add", "-p", "api", "Fix login"); r.push(); git = subprocess.run(["git", "--exec-path"], check=True, capture_output=True, text=True).stdout.strip()
    r.rel("release", "--yes", env={"PATH": git.rsplit("/", 3)[0] + "/cmd", "OUT": r.t + "/out"}); assert r.refs()["api@1.0.1"] and open(r.t + "/out").read() == "1.0.1\n"
    r.rel("add", "-p", "web\\", "Fix menu"); assert "web-fix-menu.md" in os.listdir(r.w + "/.rel")


def attempt(f):
    try: f()
    except Exception: return traceback.format_exc()


with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
    results = []
    for f, error in zip(cases, pool.map(attempt, cases)): print("FAIL" if error else "ok  ", f.__name__.replace("_", " "), error or "", flush=True); results.append(error)
shutil.rmtree(TMP, ignore_errors=WINDOWS)  # git makes read-only files
print(results.count(None), "passed")
sys.exit(any(results))
