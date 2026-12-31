"""Builds the README's app with the package fetched from a Git repository at a tag, which the workspace doesn't test."""
import pathlib, re, shutil, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run(*cmd, cwd=ROOT):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{cmd} failed:\n{r.stdout}{r.stderr}")
    return r.stdout


with tempfile.TemporaryDirectory(prefix="blood-toast-test.") as top:
    top = pathlib.Path(top).resolve()
    repo, app = top / "repo", top / "app"
    # The files as they are now, committed or not.
    for f in run("git", "ls-files", "--cached", "--others", "--exclude-standard").splitlines():
        if (ROOT / f).is_file():
            (repo / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / f, repo / f)
    git = ["git", "-C", repo, "-c", "user.name=test", "-c", "user.email=test@localhost", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]
    run(*git, "init", "-q")
    run(*git, "add", "-A")
    run(*git, "commit", "-q", "-m", "test")
    run(*git, "tag", "v9.9.9")
    blocks = re.findall(r"```blood\n(.*?)```", (ROOT / "README.md").read_text(), re.S)
    dep = re.sub(r'tag: "[^"]*"', 'tag: "v9.9.9"', re.sub(r'url: "[^"]*"', f'url: "file://{repo}"', blocks[0]))
    (app / "src").mkdir(parents=True)
    (app / "src/main.blood").write_text(blocks[1])
    (app / "package.blood").write_text(f'''Package {{
    name: "app"
    src: "src"
    entry: "app.main"
    deps: [
        {dep.strip()}
        Dep {{ name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] }}
        Dep {{ name: "ui.app", source: .Blood, allow_ffi: true }}
    ]
}}
''')
    shutil.copy(ROOT / "mise.toml", app)
    blood = run("mise", "which", "blood").strip()
    run(blood, "pkg", "lock", cwd=app)
    run(blood, "build", "app.main", "-o", top / "out", cwd=app)
    print("ok: the README's app builds from a tag")
