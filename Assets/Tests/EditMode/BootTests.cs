using System.Collections.Generic;
using System.IO;
using Descender.EditorTools.Setup;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Descender.Tests.EditMode
{
    /// <summary>
    /// What a build needs to boot to the title: Main.unity first in the build
    /// settings, and the UI input map with the actions the EventSystem is wired to.
    /// </summary>
    public class BootTests
    {
        [Test]
        public void MainSceneIsFirstInTheBuildSettings()
        {
            var scenes = EditorBuildSettings.scenes;
            Assert.That(scenes.Length, Is.GreaterThan(0), "the build settings list no scene");
            Assert.That(scenes[0].path, Is.EqualTo(MainSceneSetup.ScenePath));
            Assert.That(scenes[0].enabled, Is.True);
        }

        [Test]
        public void PlayFromMainLeavesTheTestRunnerSceneAlone()
        {
            // The PlayMode test run boots from Assets/InitTestScene<guid>.unity; Play from Main
            // must not swap that for the game's entry scene, or the run hangs.
            Assert.That(PlayFromMain.IsTestRunnerScene("Assets/InitTestScene53412698-01fe.unity"), Is.True);
            Assert.That(PlayFromMain.IsTestRunnerScene(PlayFromMain.MainScenePath), Is.False);
            Assert.That(PlayFromMain.IsTestRunnerScene(PlayFromMain.ParadiseEntryPath), Is.False);
            Assert.That(PlayFromMain.IsTestRunnerScene(""), Is.False);
            Assert.That(PlayFromMain.IsTestRunnerScene(null), Is.False);
        }

        [Test]
        public void PlayStartsInTheOpenScene()
        {
            // A region or a Paradise zone plays in the entry scene with the hero dropped in it.
            Assert.That(
                PlayFromMain.StartFor("Assets/Scenes/Region_limbo.unity"),
                Is.EqualTo(PlayFromMain.Start.InOpenScene)
            );
            Assert.That(
                PlayFromMain.StartFor("Assets/Scenes/Paradise/Paradise_Z2_Orchard.unity"),
                Is.EqualTo(PlayFromMain.Start.InOpenScene)
            );
            Assert.That(
                PlayFromMain.EntryFor("Assets/Scenes/Region_limbo.unity"),
                Is.EqualTo(PlayFromMain.MainScenePath)
            );
            Assert.That(
                PlayFromMain.EntryFor("Assets/Scenes/Paradise/Paradise_Z2_Orchard.unity"),
                Is.EqualTo(PlayFromMain.ParadiseEntryPath)
            );
            // The entry scenes and an untitled scene show the title.
            Assert.That(PlayFromMain.StartFor(PlayFromMain.MainScenePath), Is.EqualTo(PlayFromMain.Start.Title));
            Assert.That(PlayFromMain.StartFor(PlayFromMain.ParadiseEntryPath), Is.EqualTo(PlayFromMain.Start.Title));
            Assert.That(PlayFromMain.StartFor(""), Is.EqualTo(PlayFromMain.Start.Title));
            Assert.That(PlayFromMain.StartFor(null), Is.EqualTo(PlayFromMain.Start.Title));
            // A scene that runs on its own plays as it is.
            Assert.That(
                PlayFromMain.StartFor("Assets/Scenes/Sandbox/CharacterAnimationLab.unity"),
                Is.EqualTo(PlayFromMain.Start.OpenScene)
            );
            Assert.That(
                PlayFromMain.StartFor("Assets/Scenes/Sandbox/TilesV2Playground.unity"),
                Is.EqualTo(PlayFromMain.Start.OpenScene)
            );
            // Every region and zone in the project is one the hero can be dropped in.
            foreach (var guid in AssetDatabase.FindAssets("t:Scene", new[] { "Assets/Scenes" }))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var name = Path.GetFileName(path);
                if (name.StartsWith("Region_") || name.StartsWith("Paradise_Z"))
                {
                    Assert.That(PlayFromMain.StartFor(path), Is.EqualTo(PlayFromMain.Start.InOpenScene), path);
                }
            }
        }

        [Test]
        public void PlayKeepsTheHeroInsideTheRegionsBand()
        {
            var band = new Rect(0f, -40f, 100f, 34f);
            Assert.That(PlayFromMain.ClampInto(new Vector2(50f, -20f), band), Is.EqualTo(new Vector2(50f, -20f)));
            Assert.That(PlayFromMain.ClampInto(new Vector2(-5f, 10f), band), Is.EqualTo(new Vector2(0f, -6f)));
            Assert.That(PlayFromMain.ClampInto(new Vector2(250f, -90f), band), Is.EqualTo(new Vector2(100f, -40f)));
        }

        [Test]
        public void MainSceneSetupKeepsTheParadiseScenesInTheBuild()
        {
            var before = EditorBuildSettings.scenes;
            try
            {
                MainSceneSetup.SetBuildScenes();
                var after = EditorBuildSettings.scenes;
                Assert.That(after[0].path, Is.EqualTo(MainSceneSetup.ScenePath), "Main must stay first");
                var listed = new List<string>();
                foreach (var scene in after)
                {
                    listed.Add(scene.path);
                }
                var paradise = Directory.GetFiles(MainSceneSetup.ParadiseSceneFolder, "*.unity");
                Assert.That(paradise.Length, Is.GreaterThan(0), "no scene under " + MainSceneSetup.ParadiseSceneFolder);
                foreach (var file in paradise)
                {
                    Assert.That(listed, Does.Contain(file.Replace('\\', '/')), "dropped from the build settings");
                }
                // The committed list is already what the setup makes: running it changes nothing.
                var was = new List<string>();
                foreach (var scene in before)
                {
                    was.Add(scene.path);
                }
                Assert.That(listed, Is.EqualTo(was), "the setup should leave EditorBuildSettings.asset as it is");
            }
            finally
            {
                EditorBuildSettings.scenes = before;
            }
        }

        [Test]
        public void UiMapHasTheActionsTheEventSystemBindsTo()
        {
            var actions = AssetDatabase.LoadAssetAtPath<InputActionAsset>(MainSceneSetup.ActionsPath);
            Assert.That(actions, Is.Not.Null, MainSceneSetup.ActionsPath + " is missing");
            var ui = actions.FindActionMap("UI", true);
            foreach (var name in new[] { "Navigate", "Submit", "Cancel", "Point", "Click" })
            {
                Assert.That(ui.FindAction(name), Is.Not.Null, $"the UI map has no '{name}' action");
            }
            Assert.That(actions.FindActionMap("Player", true).FindAction("Pause"), Is.Not.Null);
        }
    }
}
