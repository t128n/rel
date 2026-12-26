import concurrent.futures, json, os, shutil, subprocess, sys, tempfile, traceback

REL = os.path.abspath(sys.argv[1])
BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin")
cases = []
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OFFICIAL = tempfile.mkdtemp()
def official(*a): return subprocess.run(["git", "-C", OFFICIAL, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout.strip()
shutil.copytree(ROOT + "/recipes", OFFICIAL + "/recipes")
official("init", "-q", "-b", "main"); official("add", "-A"); official("commit", "-qm", "recipes"); official("tag", "v0.1.0"); official("tag", "rel@0.2.0")
def recipe(name, version="v0.1.0"): return f"pkg:git/github.com/t128n/rel@{version}#recipes/{name}.sh"
CONFIG = f"publish: [{recipe('github')}, {recipe('npm')}]\npr: {recipe('github-pr')}\n"
BUILD = "build: mkdir -p dist && echo $REL_VERSION > dist/$REL_PACKAGE.txt\nartifacts: dist/*\n"


class Repo:
    def __init__(s, config=CONFIG, extra=BUILD, version="1.0.0"):
        s.t = tempfile.mkdtemp()
        s.remote, s.w, s.tmp = s.t + "/remote.git", s.t + "/work", s.t + "/tmp"
        os.mkdir(s.tmp)
        s.env = {**os.environ, "PATH": BIN + ":" + os.environ["PATH"], "FAKE_DB": s.t + "/db.json", "TMPDIR": s.tmp,
                 "GIT_CONFIG_GLOBAL": "/dev/null",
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

    def rel(s, *a, ok=True, fail="", cwd="", env={}):
        r = subprocess.run([REL, *a], cwd=f"{s.w}/{cwd}", env={k: v for k, v in {**s.env, "FAIL": fail, **env}.items() if v is not None}, capture_output=True, text=True)
        assert (r.returncode == 0) == ok, (a, r.returncode, r.stdout, r.stderr)
        assert os.listdir(s.tmp) == [] and len(s.git("worktree", "list").splitlines()) == 1, "left a checkout behind"
        return r.stdout + r.stderr

    def outside(s): return json.load(open(s.env["FAKE_DB"])) if os.path.exists(s.env["FAKE_DB"]) else {"releases": [], "pulls": [], "npm": []}
    def releases(s): return {r["tag_name"]: r for r in s.outside()["releases"]}

    def refs(s):
        out = subprocess.run(["git", "-C", s.remote, "for-each-ref", "--format=%(refname:short) %(objectname)"], capture_output=True, text=True).stdout
        return dict(l.split() for l in out.splitlines())

    def state(s): return s.refs(), s.git("rev-parse", "HEAD"), s.git("status", "--porcelain"), s.outside()

    def merge_pr(s):
        s.git("fetch", "-q"); s.git("merge", "-q", "--squash", "origin/rel/release"); s.git("commit", "-qm", "Release (#1)"); s.git("push", "-q")
        d = s.outside()
        for p in d["pulls"]: p["open"] = False
        json.dump(d, open(s.env["FAKE_DB"], "w"))


def case(f):
    cases.append(f)


@case
def everything_pending_is_released_in_one_step():
    r = Repo()
    r.rel("add", "-f", "Add retries", cwd="api"); r.rel("add", "-p", "api", "-p", "web", "Fix login")
    shown = r.rel()
    assert "api  1.0.0 -> 1.1.0" in shown and "web  1.0.0 -> 1.0.1" in shown, shown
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
    before = r.state(); r.write("x", "x"); r.push(); r.rel("ci"); assert r.outside() == before[3]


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
    shallow = r.t + "/shallow"; subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + r.remote, shallow], check=True, env=r.env)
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
    for extra in (BUILD.replace("mkdir", "false && mkdir"), "artifacts: dist/none.zip\n"):
        r = Repo(extra=extra)
        r.rel("add", "-p", "api", "Fix login"); r.push(); before = r.state()
        r.rel("release", "--yes", ok=False); assert r.state() == before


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
def a_version_typed_by_hand_is_never_released():
    r = Repo(); r.write("api/CHANGELOG.md", "# api\n\n## 1.0.0\n\nFirst\n"); r.push(); before = r.state(); r.rel("ci"); assert r.state() == before


@case
def a_version_tagged_by_hand_is_never_released():
    r = Repo(); r.write("api/CHANGELOG.md", "# api\n\n## 1.0.0\n\nFirst\n"); r.push(); r.git("tag", "api@1.0.0"); r.git("push", "-q", "--tags")
    before = r.state(); r.rel("ci"); assert r.state() == before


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
                      (["release", "nope"], "nope"), (["release", "api@9.9.9"], "no tag"), (["what"], "unknown command"), (["ci", "x"], "no arguments"), (["pre"], "rel pre beta"), (["pre", "v1", "-p", "api"], "lowercase"), (["pre", "beta", "-p", "nope"], "nope"), (["pre", "beta"], "-p")):
        assert why in r.rel(*args, ok=False), args
    assert r.state() == before
    r.rel("add", "-p", "api", "Fix login"); assert "commit and push" in r.rel("release", "--yes", ok=False)
    r.git("commit", "-qm", "x"); assert "push or pull" in r.rel("release", "--yes", ok=False); r.git("push", "-q"); before = r.state()
    assert "--yes" in r.rel("release", ok=False); assert f"publish   {recipe('npm')}" in r.rel("release", "--dry-run"); assert r.state() == before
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
    for url, known, host in (("https://github.com/me/x", "github.com", "github.com"), ("git@acme.ghe.com:me/x.git", "github.com acme.ghe.com", "acme.ghe.com"),
                             ("ssh://git@git.acme.com:2222/me/x", "git.acme.com", "git.acme.com"), ("https://u:p@git.acme.com:8443/me/x", "git.acme.com", "git.acme.com"),
                             ("ssh://git@ssh.github.com:443/me/x", "github.com", "github.com"), ("git@work:me/x", "github.com", ""), ("/srv/x.git", "github.com", "")):
        r = Repo(); r.git("remote", "set-url", "origin", url); r.write("body", "x")
        env = {**r.env, "HOSTS": known, "HOST_LOG": r.t + "/hosts", "REL_TAG": "v1", "REL_BRANCH": "rel/release", "REL_BASE": "main", "REL_TITLE": "x", "REL_BODY": "body"}
        env.pop("GH_HOST", None)
        json.dump({"releases": [{"id": 1, "tag_name": "v1", "draft": False}], "pulls": [], "npm": []}, open(env["FAKE_DB"], "w"))
        for name in ("github", "github-pr"): subprocess.run(["sh", f"{ROOT}/recipes/{name}.sh"], cwd=r.w, env=env, check=True, capture_output=True)
        assert set(open(r.t + "/hosts").read().split("\n")[:-1]) == {host}, (url, open(r.t + "/hosts").read())


def attempt(f):
    try: f()
    except Exception: return traceback.format_exc()


with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool: results = list(pool.map(attempt, cases))
shutil.rmtree(OFFICIAL)
for f, error in zip(cases, results): print("FAIL" if error else "ok  ", f.__name__.replace("_", " ")); error and print(error)
print(results.count(None), "passed")
sys.exit(any(results))
