using System;
using Descender.Game;
using Descender.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Descender.EditorTools.Setup
{
    /// <summary>
    /// Makes the Play button start in the scene that is open. A region or zone scene on its own
    /// has no GameFlow, no hero and no world streamer, and a fresh checkout opens an untitled
    /// scene that plays as an empty blue screen, so while Descender &gt; Play starts in the open
    /// scene is ticked (the default) Play picks by the active scene (<see cref="StartFor"/>):
    /// <list type="bullet">
    /// <item>a region or a Paradise zone: the game's entry scene (ParadiseMain for the new
    /// Paradise, Main for the rest) starts a throwaway game with the hero at the centre of the
    /// Scene view, every ability granted, as Descender &gt; Play from here does;</item>
    /// <item>Main, ParadiseMain or an untitled scene: the entry scene, which shows the title;</item>
    /// <item>any other scene (the sandbox labs and playgrounds, which run on their own): that scene,
    /// as it is.</item>
    /// </list>
    /// The scene you were editing comes back when play mode ends, as Unity always does. Untick it
    /// to play exactly the scene that is open, whatever it is. A build always boots to the title.
    /// A PlayMode test run is left alone: it enters play mode in the Test Framework's own
    /// bootstrap scene, and starting in Main instead leaves it waiting forever for tests that
    /// never begin.
    /// </summary>
    [InitializeOnLoad]
    public static class PlayFromMain
    {
        public const string MenuPath = "Descender/Play starts in the open scene";
        public const string MainScenePath = "Assets/Scenes/Main.unity";
        public const string ParadiseScenesFolder = "Assets/Scenes/Paradise/";
        public const string ParadiseEntryPath = "Assets/Scenes/Paradise/ParadiseMain.unity";

        /// <summary>The prototype's region scenes: Assets/Scenes/Region_&lt;key&gt;.unity.</summary>
        public const string RegionScenePrefix = "Assets/Scenes/Region_";

        /// <summary>Where Play starts for the scene that is open.</summary>
        public enum Start
        {
            /// <summary>The open scene itself, as it is.</summary>
            OpenScene,

            /// <summary>The game's entry scene, which shows the title.</summary>
            Title,

            /// <summary>The game's entry scene, with the hero dropped in the open scene's world.</summary>
            InOpenScene,
        }

        /// <summary>
        /// Where the Unity Test Framework saves the bootstrap scene of a PlayMode test run
        /// (<c>Assets/InitTestScene&lt;guid&gt;.unity</c>). It holds the test controller, so play
        /// mode must start in it or the tests never begin.
        /// </summary>
        public const string TestRunnerScenePrefix = "Assets/InitTestScene";
        private const string PrefKey = "Descender.PlayFromMain";

        static PlayFromMain()
        {
            EditorSceneManager.sceneOpened += (_, _) => Apply();
            EditorSceneManager.activeSceneChangedInEditMode += (_, _) => Apply();
            EditorSceneManager.newSceneCreated += (_, _, _) => Apply();
            // The test runner makes its bootstrap scene untitled and names it on save.
            EditorSceneManager.sceneSaved += _ => Apply();
            EditorApplication.playModeStateChanged += OnPlayModeStateChanged;
            EditorApplication.delayCall += Apply;
        }

        public static bool Enabled
        {
            get => EditorPrefs.GetBool(PrefKey, true);
            set
            {
                EditorPrefs.SetBool(PrefKey, value);
                Apply();
            }
        }

        [MenuItem(MenuPath, priority = 0)]
        public static void Toggle() => Enabled = !Enabled;

        [MenuItem(MenuPath, true)]
        public static bool ToggleValidate()
        {
            Menu.SetChecked(MenuPath, Enabled);
            return !EditorApplication.isPlayingOrWillChangePlaymode;
        }

        /// <summary>The scene Play should load for the scene that is active now.</summary>
        public static string EntryFor(string activeScenePath)
        {
            return activeScenePath != null && activeScenePath.StartsWith(ParadiseScenesFolder)
                ? ParadiseEntryPath
                : MainScenePath;
        }

        /// <summary>Where Play starts for the scene at this path (empty for an untitled scene).</summary>
        public static Start StartFor(string activeScenePath)
        {
            if (string.IsNullOrEmpty(activeScenePath))
            {
                return Start.Title;
            }
            if (activeScenePath == MainScenePath || activeScenePath == ParadiseEntryPath)
            {
                return Start.Title;
            }
            if (
                activeScenePath.StartsWith(RegionScenePrefix, StringComparison.Ordinal)
                || activeScenePath.StartsWith(ParadiseScenesFolder, StringComparison.Ordinal)
            )
            {
                return Start.InOpenScene;
            }
            return Start.OpenScene;
        }

        /// <summary>Whether a scene path is the Test Framework's PlayMode bootstrap scene.</summary>
        public static bool IsTestRunnerScene(string scenePath)
        {
            return scenePath != null && scenePath.StartsWith(TestRunnerScenePrefix, StringComparison.Ordinal);
        }

        private static bool TestRunnerSceneIsOpen()
        {
            for (var i = 0; i < SceneManager.sceneCount; i++)
            {
                if (IsTestRunnerScene(SceneManager.GetSceneAt(i).path))
                {
                    return true;
                }
            }
            return false;
        }

        // The last moment before play mode, while the scene being edited is still open: a PlayMode
        // test run must start in its own scene, whatever an earlier scene event set, and a region or
        // zone leaves the point the entry scene's GameFlow drops the hero at.
        private static void OnPlayModeStateChanged(PlayModeStateChange change)
        {
            if (change != PlayModeStateChange.ExitingEditMode)
            {
                return;
            }
            if (TestRunnerSceneIsOpen())
            {
                EditorSceneManager.playModeStartScene = null;
                return;
            }
            var active = SceneManager.GetActiveScene();
            if (!Enabled || StartFor(active.path) != Start.InOpenScene)
            {
                return;
            }
            if (TryFindStartPoint(active, out var point))
            {
                DevStart.Leave(point, true);
            }
        }

        /// <summary>
        /// Where the hero starts in the open region or zone: the centre of the Scene view, kept
        /// inside the region's band when the scene has a RegionRoot; the band's centre when no
        /// Scene view is open. False when neither is known, and the entry scene shows the title.
        /// </summary>
        private static bool TryFindStartPoint(Scene scene, out Vector2 point)
        {
            Rect? band = null;
            foreach (var root in scene.GetRootGameObjects())
            {
                var region = root.GetComponentInChildren<RegionRoot>(true);
                if (region != null)
                {
                    band = region.Bounds;
                    break;
                }
            }
            var view = SceneView.lastActiveSceneView;
            if (view != null)
            {
                point = band.HasValue ? ClampInto(view.pivot, band.Value) : (Vector2)view.pivot;
                return true;
            }
            point = band.HasValue ? band.Value.center : Vector2.zero;
            return band.HasValue;
        }

        /// <summary>A point moved the least way that puts it inside a rectangle.</summary>
        public static Vector2 ClampInto(Vector2 point, Rect area)
        {
            return new Vector2(Mathf.Clamp(point.x, area.xMin, area.xMax), Mathf.Clamp(point.y, area.yMin, area.yMax));
        }

        public static void Apply()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode)
            {
                return;
            }
            if (!Enabled || TestRunnerSceneIsOpen())
            {
                EditorSceneManager.playModeStartScene = null;
                return;
            }
            var path = SceneManager.GetActiveScene().path;
            if (StartFor(path) == Start.OpenScene)
            {
                EditorSceneManager.playModeStartScene = null;
                return;
            }
            EditorSceneManager.playModeStartScene = AssetDatabase.LoadAssetAtPath<SceneAsset>(EntryFor(path));
        }
    }
}
