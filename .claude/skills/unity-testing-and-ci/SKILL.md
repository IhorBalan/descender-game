---
name: unity-testing-and-ci
description: Tests and CI for the Unity project: the Unity Test Framework EditMode tests (data, logic, importers) and PlayMode tests (scene smoke), what to test where, running them in the editor and from the command line, the GitHub Actions workflows (CSharpier check, GameCI test runner, release builds), the Unity licence secrets, and the Claude review bot. Use when adding or fixing tests, when CI is red, or when touching .github/workflows or REVIEW.md.
---

# Testing and CI

## Where a test goes

- `Assets/Tests/EditMode/` (`Descender.Tests.EditMode`, Editor only):
  anything with no scene: the static state and data classes, `DialogueData`
  against the real JSON (`DialogueFileTests`), profiles loaded through
  `AssetDatabase`, the editor importers, save round trips.
  Fast; most tests live here. They may reference `Descender.Editor`.
- `Assets/Tests/PlayMode/` (`Descender.Tests.PlayMode`): tests that need a
  running scene: load `Main` + a region, spawn the hero, step physics,
  check it stands, jumps, takes damage, saves. These are the smoke tests
  the Godot prototype's smoke test did. Slow; keep them few and broad.

Both asmdefs set `UNITY_INCLUDE_TESTS`, reference `nunit.framework.dll`,
`UnityEngine.TestRunner`, `UnityEditor.TestRunner` and the runtime
assembly. Test classes are `public`, methods `[Test]` (EditMode) or
`[UnityTest]` returning `IEnumerator` (PlayMode), named
`Method_Scenario_Expectation` or a sentence (`LoadsGodotSave`). Use
`Assert.That(x, Is.EqualTo(y))`; `Is.EqualTo(1f).Within(0.001f)` for
floats.

```csharp
[UnityTest]
public IEnumerator HeroStandsOnTerrain()
{
    yield return SceneManager.LoadSceneAsync("Main");
    yield return SceneManager.LoadSceneAsync("Region_Hollow", LoadSceneMode.Additive);
    var hero = Object.FindFirstObjectByType<PlayerController>();
    yield return new WaitForFixedUpdate();
    for (var i = 0; i < 30; i++) yield return new WaitForFixedUpdate();
    Assert.That(hero.IsGrounded, Is.True);
}
```

PlayMode tests reset statics in `[SetUp]`, use a temp directory for
saves, and never depend on test order. `[Timeout(60000)]` on long ones.
`LogAssert.Expect(LogType.Warning, ...)` when a warning is the expected
outcome; an unexpected error log fails the test.

Every run is silent: `MuteDuringTests` in the PlayMode assembly (a
`[assembly: TestRunCallback]`) sets `SettingsApplier.Muted` for the whole
run, which holds the `AudioListener` at zero even when `Main.unity` boots
and applies the saved settings. Do not set `AudioListener.volume` in a test.

## Running

Editor: `Window > General > Test Runner`, EditMode or PlayMode tab, Run
All. Command line (what `tools/tests/run-unity-tests.sh` does):

```
Unity -batchmode -projectPath . -runTests -testPlatform EditMode -testResults results.xml -logFile -
```

Format: `csharpier check Assets` (`.csharpierrc.yaml`), fix with
`csharpier format Assets`.

### The Unity test script and the pre-push hook

The Unity tests are opt-in: they gate neither pushes nor merges. They take
about ten minutes and need the editor closed, so the owner runs them from
time to time, before a release, or when something breaks. A pull request
merges on green CI and the Claude review. `tools/hooks/pre-push` runs only
`csharpier check Assets` (skipped with a note when CSharpier is not
installed), and the Unity tests too when `RUN_UNITY_TESTS=1` is set.

`sh tools/tests/run-unity-tests.sh` runs the EditMode then the PlayMode tests with the
editor named in `ProjectSettings/ProjectVersion.txt` (found under the
Unity Hub install folder, or `UNITY_EDITOR`), prints the compile errors or
the failing tests with the error lines of their log, and exits non-zero
when any run fails. The tests run headless in batch mode with `-runTests`,
never in a visible editor, in three launches that each write
`Logs/unity-tests-<run>.xml` and `Logs/unity-tests-<run>.log`:

| Run | Arguments |
| --- | --- |
| `EditMode` | `-testPlatform EditMode -nographics` |
| `PlayMode` | `-testPlatform PlayMode -testCategory "!Rendering" -nographics` |
| `PlayModeRendering` | `-testPlatform PlayMode -testCategory Rendering` (offscreen, no window) |

Tag a PlayMode fixture or test `[Category("Rendering")]` when it needs a
graphics device: cameras rendering, RenderTextures, screenshots, shaders.
Logic, physics, coroutines and scene loading run without one. The third run
is skipped while nothing is tagged. A run has `UNITY_TESTS_TIMEOUT_SECONDS`
(600) in all and `UNITY_TESTS_STALL_SECONDS` (600) without progress; past
either the editor is killed and the end of its log printed. Before the
first run the script kills a batch-mode editor left on the project by an
earlier run; an editor someone opened on it is never closed: the script says
so and stops. The editor is started with `--burst-disable-compilation`: the
tests do not need Burst, the game has no Burst code, and on Windows with
Smart App Control every blocked DLL under `Library/BurstCache` raised a
notification with a sound.
On Windows the script starts the editor through
`tools/tests/unity-background.ps1`, which asks for hidden windows
(`SW_HIDE`): even with `-batchmode` the editor opens a console window, which took
the keyboard and mouse from whatever was in use (a game, for one) until it was
clicked again. Stopping the test script stops that one and, through a job object,
the editor. `UNITY_TESTS_FOREGROUND=1` starts the editor directly, as on macOS
and Linux. Never start `Unity.exe` directly on the Windows PC.

Test runs are silent: in any batch-mode run `SettingsApplier` holds the
listener at zero from the first frame (`Application.isBatchMode`), the
PlayMode assembly's `MuteDuringTests` and `PlayModeAudioOff` (a
`[SetUpFixture]` with a `[OneTimeSetUp]`) put it at zero as backups, and
`Feedback` never rumbles a gamepad in batch mode.

PlayMode tests stay headless-safe: drive the hero through a
`ScriptedInput` (or the Input System's `InputTestFixture`), never a real
device; set `Time.captureDeltaTime = Time.fixedDeltaTime` so each frame is
one physics step whatever the machine's frame rate; wait on a condition
with a step limit, not on a bare frame count; do not depend on the screen
resolution.
Install the hook once per clone:

```
git config core.hooksPath tools/hooks
```

The project must not be open in the editor while the script runs (the
editor holds `Temp/UnityLockfile`); then run both Test Runner tabs by hand
instead. A pull request's description says whether the Unity tests were run
for it; when they were not, it says so, and that does not block the merge.

## Workflows

`.github/workflows/tests.yml` on pull requests and pushes to `main`:
`format`, `dotnet tool install csharpier` then `csharpier check Assets`.
No Unity runs in CI: the test jobs that used GameCI were removed because
they need a Unity licence and the account's email and password as
repository secrets, which this project does not keep. The Unity tests
run on demand through the script above.

`.github/workflows/release.yml` on a `v*` tag: `game-ci/unity-builder@v4`
for StandaloneLinux64 and StandaloneWindows64, zipped and attached to a
GitHub release (see `build-and-release`). This one still needs the Unity
licence secrets below; until they exist, build releases locally.

`.github/workflows/claude-code-review.yml`: the Claude review of every
non-draft PR, governed by `REVIEW.md` at the root (focus areas, severity,
the skip list). Changes to how the bot reviews go in `REVIEW.md`, not the
workflow prompt.

## Secrets

Only the release workflow activates Unity, with repository secrets
`UNITY_LICENSE` (the contents of the `.ulf` file: `Unity -batchmode
-createManualActivationFile` then activate at license.unity3d.com/manual),
`UNITY_EMAIL` and `UNITY_PASSWORD` for the Unity account that owns it. A
Personal licence works. A Unity service account cannot activate a licence
(Unity's licensing backend rejects its tokens), so there is no
password-free route short of a Pro serial. The Claude review needs
`CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY`.

## When CI or the Unity tests are red

- Format: run `csharpier format Assets` and commit.
- The script cannot find Unity: install the version in
  `ProjectSettings/ProjectVersion.txt` through Unity Hub, or point
  `UNITY_EDITOR` at it.
- The script says the project is open: close the editor, or run the Test
  Runner by hand.
- A PlayMode run that never starts its tests, with the log ending at
  `Loaded scene 'Assets/Scenes/Main.unity'`: something set
  `EditorSceneManager.playModeStartScene` over the Test Framework's
  `Assets/InitTestScene<guid>.unity` (`PlayFromMain` guards against this).
  A stopped run leaves that scene, its `.meta` and `Temp/UnityLockfile`
  behind; delete them.
- Compile error: the log is `Logs/unity-tests-EditMode.log`; a `UnityEditor`
  reference outside the Editor asmdef or a missing asmdef reference are
  the usual causes.
- Release activation error: the secrets above.
