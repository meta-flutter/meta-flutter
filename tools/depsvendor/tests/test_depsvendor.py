# SPDX-FileCopyrightText: (C) 2026 Joel Winarske
# SPDX-License-Identifier: MIT
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import depsvendor as dv  # noqa: E402

A, B, C = "a" * 40, "b" * 40, "c" * 40
TOP = f"""
use_relative_paths = True
gclient_gn_args_file = Var('build') + '/args.gni'
gclient_gn_args = ['checkout_x', 'mode']
vars = {{
  'build': 'build',
  'mode': 'default',
  'checkout_x': 'checkout_linux and mode != "small"',
  'host': 'https://example.googlesource.com',
  'rev': '{B}',
}}
deps = {{
  'sub': Var('host') + '/sub.git@' + Var('rev'),
  'x': {{'url': '{{host}}/x.git@{C}', 'condition': 'checkout_x'}},
  'win': {{'url': '{{host}}/w.git@{C}', 'condition': 'checkout_win'}},
  'tool': {{'dep_type': 'cipd',
           'packages': [{{'package': 'a/b/${{{{platform}}}}', 'version': 'v:1'}}]}},
}}
hooks = [
  {{'name': 'gen', 'action': ['python3', 'gen.py', Var('mode')]}},
  {{'name': 'mac', 'action': ['x'], 'condition': 'host_os == "mac"'}},
]
recursedeps = ['sub', 'win']
"""
SUB = """
use_relative_paths = True
vars = {'checkout_x': True}
deps = {
  'blob': {'dep_type': 'gcs', 'bucket': 'bk', 'condition': 'checkout_x',
           'objects': [{'object_name': 'o', 'sha256sum': 'd' * 1}]},
  'fmt': {'dep_type': 'gcs', 'bucket': 'bk', 'objects': [
           {'object_name': 'f', 'sha256sum': 'ee', 'output_file': 'fmt'}]},
}
""".replace("'d' * 1", "'dd'")


def fetch(url, rev):
    return {A: TOP, B: SUB}[rev]


def config(tmp_path, **kw):
    raw = {"url": "https://example.googlesource.com/top.git",
           "hooks": {"gen": "run"}, **kw}
    p = tmp_path / "top-deps.json"
    p.write_text(json.dumps(raw))
    return dv.Config.load(p)


def test_selects_what_gclient_would(tmp_path):
    res = dv.resolve(config(tmp_path), A, "x64", fetch)
    assert set(res.deps) == {"sub", "x", "tool:a/b/${platform}",
                             "sub/blob:o", "sub/fmt:f"}
    assert res.deps["sub"].rev == B
    assert res.hooks == {"gen": [["python3", "gen.py", "default"]]}
    assert res.gn_args == {"build/args.gni": [("checkout_x", True),
                                              ("mode", "default")]}


def test_custom_vars_reach_recursed_deps(tmp_path):
    # The child's own checkout_x is True; the parent's, which custom_vars
    # turns off, wins.
    cfg = config(tmp_path, custom_vars={"mode": "small"})
    res = dv.resolve(cfg, A, "x64", fetch)
    assert "x" not in res.deps
    assert "sub/blob:o" not in res.deps


def test_unknown_custom_var(tmp_path):
    cfg = config(tmp_path, custom_vars={"moed": "small"})
    with pytest.raises(dv.DepsError, match="moed"):
        dv.resolve(cfg, A, "x64", fetch)


@pytest.mark.parametrize("kw,msg", [
    ({"exclude": {"gone": "why"}}, "'gone' matches nothing"),
    ({"hooks": {}}, "'gen' is not in the config"),
    ({"hooks": {"gen": "run", "old": "run"}}, "'old' matches no hook"),
])
def test_config_must_match_deps(tmp_path, kw, msg):
    cfg = config(tmp_path, **kw)
    with pytest.raises(dv.DepsError, match=msg):
        dv.merge_hosts(cfg, A, fetch)


@pytest.mark.parametrize("kw", [
    {"exclude": {"x": ""}}, {"hooks": {"gen": "skip"}}, {"excludes": {}},
    {"hosts": ["vax"]},
])
def test_bad_config(tmp_path, kw):
    with pytest.raises(dv.DepsError):
        config(tmp_path, **kw)


def test_excluded_dep_is_not_recursed_into(tmp_path):
    cfg = config(tmp_path, exclude={"sub": "not read"})
    assert set(dv.merge_hosts(cfg, A, fetch).deps) == {
        "x", "tool:a/b/${platform}"}


def test_unpinned_git_dep():
    with pytest.raises(dv.DepsError, match="not pinned"):
        dv.split_git("https://example.com/a.git@main")


@pytest.mark.parametrize("text", [
    "import os", "deps = {'a': open('x')}", "deps = f()",
])
def test_rejects_other_python(text):
    with pytest.raises(dv.DepsError):
        dv.parse_deps(text, "DEPS")


@pytest.mark.parametrize("name,ok", [("win", True), ("unix", False)])
def test_os_sections_only_for_other_oses(name, ok):
    doc = dv.parse_deps(f"deps_os = {{'{name}': {{'a': 'b'}}}}", "DEPS")
    cfg = dv.Config("u", ["linux"], ["x64"], ["x64"], {}, {}, {})
    if ok:
        dv.check_os_sections(doc, cfg, "DEPS")
    else:
        with pytest.raises(dv.DepsError):
            dv.check_os_sections(doc, cfg, "DEPS")


@pytest.mark.parametrize("cond,want", [
    ("a and not b", True), ("b or s == 'small'", True),
    ("s in ('small', 'big')", True), ("s != \"small\"", False),
    ("nested", True), ("unknown", "unknown"),
])
def test_conditions(cond, want):
    v = {"a": True, "b": False, "s": "small", "nested": "a and not b"}
    assert dv.evaluate(cond, v) == want


def test_cyclic_condition():
    with pytest.raises(dv.DepsError, match="cyclic"):
        dv.evaluate("a", {"a": "b", "b": "a"})


@pytest.mark.parametrize("style,op", [("new", ":append"), ("old", "_append")])
def test_render(tmp_path, style, op):
    cfg = config(tmp_path)
    res = dv.merge_hosts(cfg, A, fetch)
    tool = res.deps["tool:a/b/${platform}"]
    tool.sha256 = {"x64": "1" * 64, "arm64": "2" * 64}
    res.deps["sub/blob:o"].ext = ".tar.xz"
    text = dv.render(cfg, A, res, style)
    assert f"SRC_URI{op} = " in text
    assert f'SRCREV_sub = "{B}"' in text
    # A parent unpacks before anything nested in it.
    assert text.index("/sub\"") < text.index("/sub/blob;")
    assert "DEPS_VENDOR_HOST_x86_64" in text
    assert "DEPS_VENDOR_HOST_aarch64" in text
    assert "a/b/linux-arm64" in text
    assert 'DEPS_VENDOR_EXECUTABLES = "sub/fmt/fmt"' in text
    assert "downloadfilename=deps/dd.tar.xz" in text
    assert "python3 gen.py default" in text
    assert "checkout_x = true" in text


def test_cipd_url():
    # Instance and digest of gn/gn/linux-amd64 as CIPD reports them.
    assert dv.cipd_url("gn/gn/linux-amd64",
                       "7cbc77526fe167e0f516c13e29a33a5b"
                       "a1c18d642965cc6fc15212f42c93f2d4") == (
        "https://chrome-infra-packages.appspot.com/dl/gn/gn/linux-amd64/+/"
        "fLx3Um_hZ-D1FsE-KaM6W6HBjWQpZcxvwVIS9CyT8tQC")


def host_fetch(kind):
    dep = {"cipd": "{'dep_type': 'cipd', 'condition': 'host_cpu == \"arm64\"',"
                   " 'packages': [{'package': 'c/arm', 'version': 'v:1'}]}",
           "git": f"{{'url': 'https://h/a.git@{C}',"
                  " 'condition': 'host_cpu == \"arm64\"'}"}[kind]
    return lambda url, rev: f"deps = {{'clang': {dep}}}"


def test_host_only_cipd(tmp_path):
    cfg = config(tmp_path, hooks={})
    res = dv.merge_hosts(cfg, A, host_fetch("cipd"))
    dep = res.deps["clang:c/arm"]
    assert dep.only == ("arm64",)
    dep.sha256 = {"arm64": "3" * 64}
    text = dv.render(cfg, A, res, "new")
    x64 = text.index("DEPS_VENDOR_HOST_x86_64")
    assert text.index("c/arm/+/") > text.index("DEPS_VENDOR_HOST_aarch64") > x64


def test_host_only_git(tmp_path):
    with pytest.raises(dv.DepsError, match="selected on arm64 hosts only"):
        dv.merge_hosts(config(tmp_path, hooks={}), A, host_fetch("git"))


def test_optional_group_is_behind_its_switch(tmp_path, monkeypatch):
    cfg = config(tmp_path, optional={"big-tool": ["tool"]})
    res = dv.merge_hosts(cfg, A, fetch)
    for dep in res.deps.values():
        if isinstance(dep, dv.Cipd):
            dep.sha256 = {"x64": "11" * 32, "arm64": "22" * 32}
    text = dv.render(cfg, A, res, "new")
    assert "DEPS_VENDOR_HOST_" not in text
    for arch, digest in (("x86_64", "11" * 32), ("aarch64", "22" * 32)):
        block = text.split(f"DEPS_VENDOR_OPTIONAL_big_tool_{arch} = ")[1]
        assert digest in block.split('"\n')[0]
    assert ("${@bb.utils.contains('DEPS_VENDOR_OPTIONAL', 'big-tool', "
            "'${DEPS_VENDOR_OPTIONAL_big_tool_${BUILD_ARCH}}', '', d)}") in text


@pytest.mark.parametrize("path, why", [("nope", "matches nothing"),
                                       ("sub", "git dependency")])
def test_optional_path_must_be_a_selected_blob(tmp_path, path, why):
    cfg = config(tmp_path, optional={"big-tool": [path]})
    with pytest.raises(dv.DepsError, match=why):
        dv.merge_hosts(cfg, A, fetch)
